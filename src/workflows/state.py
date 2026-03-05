"""
Workflow state definitions for LangGraph
Defines the state schema for the test case generation workflow
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class TestCase(BaseModel):
    """Individual test case model"""
    id: str
    name: str
    description: str
    inputs: Dict[str, Any]
    expected_output: Any
    assertion: str
    edge_cases: List[str] = Field(default_factory=list)
    priority: str = "medium"  # low, medium, high, critical
    tags: List[str] = Field(default_factory=list)

class GenerationState(BaseModel):
    """
    State model for test case generation workflow
    Used by LangGraph for state management
    """
    # Input
    requirement: str
    code_snippet: Optional[str] = None
    context: str = ""
    
    # Processing
    analysis: Optional[Dict[str, Any]] = None
    test_strategy: Optional[str] = None
    edge_cases: List[str] = Field(default_factory=list)
    
    # Output
    test_cases: List[TestCase] = Field(default_factory=list)
    validation_results: Optional[Dict[str, Any]] = None
    
    # Metadata
    iteration: int = 0
    messages: List[Dict[str, str]] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        """Pydantic config"""
        arbitrary_types_allowed = True
    
    def add_message(self, role: str, content: str) -> None:
        """Add message to state"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def add_test_case(self, test_case: TestCase) -> None:
        """Add test case to state"""
        self.test_cases.append(test_case)
    
    def add_error(self, error: str) -> None:
        """Add error to state"""
        self.errors.append(error)
