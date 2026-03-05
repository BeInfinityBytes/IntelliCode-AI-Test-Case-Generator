"""
LangGraph workflow nodes
Individual processing steps in the test case generation workflow
"""
from typing import Optional, Dict, Any
import json
from .state import GenerationState, TestCase
from ..agents.llm_agent import LLMAgent
from ..memory.context_manager import ContextManager, MemoryContext
from ..memory.vector_store import VectorStore
from ..utils.logger import setup_logger
from datetime import datetime

logger = setup_logger(__name__)

class WorkflowNodes:
    """Collection of workflow nodes for test case generation"""
    
    def __init__(self, llm_agent: LLMAgent, context: ContextManager, vector_store: VectorStore):
        """
        Initialize workflow nodes
        
        Args:
            llm_agent: LLM agent instance
            context: Context manager instance
            vector_store: Vector store instance
        """
        self.llm = llm_agent
        self.context = context
        self.vector_store = vector_store
    
    def analyze_requirement_node(self, state: GenerationState) -> GenerationState:
        """
        Analyze the test requirement
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with analysis
        """
        logger.info("Executing: analyze_requirement_node")
        
        try:
            system_prompt = """You are an expert software testing specialist.
Analyze the given requirement and provide:
1. Key functionality to test
2. Input types and constraints
3. Expected behaviors
4. Potential edge cases

Be comprehensive and thorough in your analysis."""
            
            state.add_message("user", f"Analyze this requirement:\n{state.requirement}")
            
            response = self.llm.invoke(
                messages=state.messages,
                system_prompt=system_prompt
            )
            
            state.add_message("assistant", response)
            state.analysis = {
                "analysis_text": response,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add to memory
            memory = MemoryContext(
                id=f"analysis_{state.iteration}",
                test_case=response,
                metadata={"type": "analysis", "requirement": state.requirement[:100]}
            )
            self.context.add_memory(memory)
            
            logger.info("Requirement analysis completed")
            return state
            
        except Exception as e:
            logger.error(f"Error in analyze_requirement_node: {e}")
            state.add_error(str(e))
            return state
    
    def identify_edge_cases_node(self, state: GenerationState) -> GenerationState:
        """
        Identify edge cases for the requirement
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with edge cases
        """
        logger.info("Executing: identify_edge_cases_node")
        
        try:
            system_prompt = """You are an expert at identifying edge cases and boundary conditions.
Based on the analysis provided, identify:
1. Boundary conditions
2. Error scenarios
3. Performance edge cases
4. Security considerations

Return as a JSON list with clear descriptions."""
            
            state.add_message("user", "Identify edge cases based on the analysis.")
            
            response = self.llm.invoke(
                messages=state.messages,
                system_prompt=system_prompt
            )
            
            state.add_message("assistant", response)
            
            # Parse edge cases
            try:
                # Try to extract JSON from response
                if "[" in response and "]" in response:
                    edge_cases_list = json.loads(response[response.find("["):response.rfind("]")+1])
                    state.edge_cases = [str(ec) for ec in edge_cases_list]
                else:
                    state.edge_cases = [line.strip() for line in response.split("\n") if line.strip()]
            except json.JSONDecodeError:
                state.edge_cases = [line.strip() for line in response.split("\n") if line.strip()]
            
            logger.info(f"Identified {len(state.edge_cases)} edge cases")
            return state
            
        except Exception as e:
            logger.error(f"Error in identify_edge_cases_node: {e}")
            state.add_error(str(e))
            return state
    
    def generate_test_strategy_node(self, state: GenerationState) -> GenerationState:
        """
        Generate test strategy
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with test strategy
        """
        logger.info("Executing: generate_test_strategy_node")
        
        try:
            system_prompt = """You are an expert test strategist.
Generate a comprehensive testing strategy that includes:
1. Test types to use (unit, integration, etc.)
2. Testing approach for each edge case
3. Assertion strategies
4. Test organization

Be specific and actionable."""
            
            state.add_message("user", f"""Create a test strategy considering:
- Edge cases: {', '.join(state.edge_cases[:3])}
- Requirement: {state.requirement}""")
            
            response = self.llm.invoke(
                messages=state.messages,
                system_prompt=system_prompt
            )
            
            state.add_message("assistant", response)
            state.test_strategy = response
            
            logger.info("Test strategy generated")
            return state
            
        except Exception as e:
            logger.error(f"Error in generate_test_strategy_node: {e}")
            state.add_error(str(e))
            return state
    
    def generate_test_cases_node(self, state: GenerationState) -> GenerationState:
        """
        Generate actual test cases
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with generated test cases
        """
        logger.info("Executing: generate_test_cases_node")
        
        try:
            system_prompt = """You are an expert software test developer.
Generate detailed test cases in JSON format.
Each test case should have:
- id: unique identifier
- name: descriptive test name
- description: what is being tested
- inputs: input parameters as object
- expected_output: expected result
- assertion: Python assertion statement
- edge_cases: related edge cases
- priority: low/medium/high/critical

Return as valid JSON array."""
            
            state.add_message("user", f"""Generate comprehensive test cases for:
Requirement: {state.requirement}
Strategy: {state.test_strategy[:200]}...""")
            
            response = self.llm.invoke(
                messages=state.messages,
                system_prompt=system_prompt
            )
            
            state.add_message("assistant", response)
            
            # Parse test cases
            try:
                if "[" in response and "]" in response:
                    test_cases_json = json.loads(response[response.find("["):response.rfind("]")+1])
                    for i, tc in enumerate(test_cases_json[:5]):  # Limit to 5 test cases
                        test_case = TestCase(
                            id=tc.get("id", f"tc_{i}"),
                            name=tc.get("name", f"Test Case {i}"),
                            description=tc.get("description", ""),
                            inputs=tc.get("inputs", {}),
                            expected_output=tc.get("expected_output", ""),
                            assertion=tc.get("assertion", ""),
                            edge_cases=tc.get("edge_cases", []),
                            priority=tc.get("priority", "medium"),
                            tags=tc.get("tags", [])
                        )
                        state.add_test_case(test_case)
                        
                        # Add to vector store
                        test_case_str = f"{test_case.name}: {test_case.description}"
                        self.vector_store.add_memory(
                            documents=[test_case_str],
                            ids=[test_case.id],
                            metadata=[{
                                "type": "test_case",
                                "priority": test_case.priority,
                                "requirement": state.requirement[:100]
                            }]
                        )
            except json.JSONDecodeError as je:
                logger.warning(f"Failed to parse test cases JSON: {je}")
                state.add_error(f"Failed to parse test cases: {je}")
            
            logger.info(f"Generated {len(state.test_cases)} test cases")
            return state
            
        except Exception as e:
            logger.error(f"Error in generate_test_cases_node: {e}")
            state.add_error(str(e))
            return state
    
    def validate_test_cases_node(self, state: GenerationState) -> GenerationState:
        """
        Validate generated test cases
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with validation results
        """
        logger.info("Executing: validate_test_cases_node")
        
        try:
            system_prompt = """You are an expert test case reviewer.
Validate the test cases and provide feedback on:
1. Coverage completeness
2. Assertion clarity
3. Edge case coverage
4. Test isolation

Return assessment as JSON."""
            
            test_cases_summary = "\n".join([
                f"- {tc.name}: {tc.description}"
                for tc in state.test_cases[:3]
            ])
            
            state.add_message("user", f"""Validate these test cases:
{test_cases_summary}

Are they comprehensive and well-structured?""")
            
            response = self.llm.invoke(
                messages=state.messages,
                system_prompt=system_prompt
            )
            
            state.add_message("assistant", response)
            
            state.validation_results = {
                "feedback": response,
                "timestamp": datetime.now().isoformat(),
                "test_cases_count": len(state.test_cases)
            }
            
            logger.info("Test case validation completed")
            return state
            
        except Exception as e:
            logger.error(f"Error in validate_test_cases_node: {e}")
            state.add_error(str(e))
            return state
