"""
Context Manager for maintaining workflow state and memory
Manages conversation context and historical information
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class MemoryContext(BaseModel):
    """Pydantic model for memory context"""
    id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    test_case: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    relevance_score: float = 0.0

class WorkflowState(BaseModel):
    """Pydantic model for workflow state"""
    iteration: int = 0
    messages: List[Dict[str, str]] = Field(default_factory=list)
    generated_test_cases: List[str] = Field(default_factory=list)
    analysis_history: List[Dict[str, Any]] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)

class ContextManager:
    """
    Manages conversation context and memory for the workflow
    Maintains state across multiple iterations
    """
    
    def __init__(self, max_history: int = 20):
        """
        Initialize context manager
        
        Args:
            max_history: Maximum number of historical items to keep
        """
        self.max_history = max_history
        self.state = WorkflowState()
        self.memory: List[MemoryContext] = []
        
        logger.info("Initialized ContextManager")
    
    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to conversation history
        
        Args:
            role: Message role (user, assistant, system)
            content: Message content
        """
        self.state.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only max_history messages
        if len(self.state.messages) > self.max_history:
            self.state.messages = self.state.messages[-self.max_history:]
        
        logger.debug(f"Added message from {role}")
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.state.messages
    
    def add_test_case(self, test_case: str) -> None:
        """Add generated test case to history"""
        self.state.generated_test_cases.append(test_case)
        logger.debug("Added test case to history")
    
    def get_test_cases(self) -> List[str]:
        """Get all generated test cases"""
        return self.state.generated_test_cases
    
    def add_analysis(self, analysis: Dict[str, Any]) -> None:
        """Add analysis result to history"""
        self.state.analysis_history.append({
            **analysis,
            "timestamp": datetime.now().isoformat()
        })
        logger.debug("Added analysis to history")
    
    def add_memory(self, memory: MemoryContext) -> None:
        """
        Add memory context
        
        Args:
            memory: Memory context to add
        """
        self.memory.append(memory)
        logger.debug(f"Added memory: {memory.id}")
    
    def get_relevant_memory(self, top_k: int = 3) -> List[MemoryContext]:
        """
        Get top relevant memories
        
        Args:
            top_k: Number of top memories to retrieve
            
        Returns:
            List of top relevant memories
        """
        sorted_memory = sorted(
            self.memory,
            key=lambda x: x.relevance_score,
            reverse=True
        )
        return sorted_memory[:top_k]
    
    def get_state(self) -> WorkflowState:
        """Get current workflow state"""
        return self.state
    
    def increment_iteration(self) -> None:
        """Increment iteration counter"""
        self.state.iteration += 1
        logger.debug(f"Iteration incremented to {self.state.iteration}")
    
    def add_error(self, error: str) -> None:
        """Add error to history"""
        self.state.errors.append(error)
        logger.warning(f"Error recorded: {error}")
    
    def reset(self) -> None:
        """Reset context to initial state"""
        self.state = WorkflowState()
        self.memory = []
        logger.info("Context reset")
