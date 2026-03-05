"""
LangGraph workflow definition
Orchestrates the test case generation workflow using LangGraph
"""
from langgraph.graph import StateGraph, END
from langgraph.graph.graph import CompiledGraph
from .state import GenerationState
from .nodes import WorkflowNodes
from ..agents.llm_agent import LLMAgent
from ..memory.context_manager import ContextManager
from ..memory.vector_store import VectorStore
from ..utils.logger import setup_logger
from ..utils.config import Config

logger = setup_logger(__name__)

class TestCaseGenerationGraph:
    """
    LangGraph-based workflow for test case generation
    Orchestrates multi-step reasoning and test case generation
    """
    
    def __init__(self):
        """Initialize the test case generation graph"""
        # Initialize components
        self.llm_agent = LLMAgent()
        self.context_manager = ContextManager()
        self.vector_store = VectorStore()
        self.nodes = WorkflowNodes(
            llm_agent=self.llm_agent,
            context=self.context_manager,
            vector_store=self.vector_store
        )
        
        # Build graph
        self.graph = self._build_graph()
        
        logger.info("Initialized TestCaseGenerationGraph")
    
    def _build_graph(self) -> CompiledGraph:
        """
        Build the LangGraph workflow
        
        Returns:
            Compiled graph ready for execution
        """
        # Create state graph
        workflow = StateGraph(GenerationState)
        
        # Add nodes
        workflow.add_node("analyze", self.nodes.analyze_requirement_node)
        workflow.add_node("identify_edges", self.nodes.identify_edge_cases_node)
        workflow.add_node("strategy", self.nodes.generate_test_strategy_node)
        workflow.add_node("generate", self.nodes.generate_test_cases_node)
        workflow.add_node("validate", self.nodes.validate_test_cases_node)
        
        # Add edges (workflow progression)
        workflow.add_edge("analyze", "identify_edges")
        workflow.add_edge("identify_edges", "strategy")
        workflow.add_edge("strategy", "generate")
        workflow.add_edge("generate", "validate")
        workflow.add_edge("validate", END)
        
        # Set entry point
        workflow.set_entry_point("analyze")
        
        # Compile the graph
        compiled_graph = workflow.compile()
        
        logger.info("Graph compiled successfully")
        return compiled_graph
    
    def execute(self, requirement: str, code_snippet: str = None, context: str = "") -> GenerationState:
        """
        Execute the workflow
        
        Args:
            requirement: Test requirement description
            code_snippet: Optional code snippet to test
            context: Optional additional context
            
        Returns:
            Final state with generated test cases
        """
        try:
            # Create initial state
            initial_state = GenerationState(
                requirement=requirement,
                code_snippet=code_snippet,
                context=context
            )
            
            logger.info(f"Starting workflow execution for requirement: {requirement[:50]}...")
            
            # Execute graph
            final_state = self.graph.invoke(initial_state)
            
            logger.info(f"Workflow execution completed. Generated {len(final_state.test_cases)} test cases")
            
            return final_state
            
        except Exception as e:
            logger.error(f"Error executing workflow: {e}")
            raise
    
    def stream_execute(self, requirement: str, code_snippet: str = None, context: str = ""):
        """
        Stream workflow execution for real-time feedback
        
        Args:
            requirement: Test requirement description
            code_snippet: Optional code snippet to test
            context: Optional additional context
            
        Yields:
            Workflow state updates
        """
        try:
            # Create initial state
            initial_state = GenerationState(
                requirement=requirement,
                code_snippet=code_snippet,
                context=context
            )
            
            logger.info(f"Starting streaming execution for requirement: {requirement[:50]}...")
            
            # Stream execution
            for step in self.graph.stream(initial_state):
                yield step
            
            logger.info("Streaming execution completed")
            
        except Exception as e:
            logger.error(f"Error in stream execution: {e}")
            raise
