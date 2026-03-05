"""
Test suite for AI Test Case Generator
Uses pytest for comprehensive testing
"""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.utils.config import Config
from src.memory.vector_store import VectorStore
from src.memory.context_manager import ContextManager, MemoryContext
from src.workflows.state import GenerationState, TestCase

class TestVectorStore:
    """Test vector store functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.store = VectorStore(collection_name="test_collection")
    
    def teardown_method(self):
        """Clean up after tests"""
        self.store.clear_memory()
    
    def test_add_and_retrieve(self):
        """Test adding and retrieving documents"""
        docs = ["test case one", "test case two"]
        ids = ["tc1", "tc2"]
        
        self.store.add_memory(documents=docs, ids=ids)
        results = self.store.retrieve("test", n_results=2)
        
        assert len(results) > 0
    
    def test_clear_memory(self):
        """Test clearing memory"""
        self.store.add_memory(
            documents=["test"],
            ids=["test_id"]
        )
        self.store.clear_memory()
        
        results = self.store.retrieve("test", n_results=1)
        assert len(results) == 0

class TestContextManager:
    """Test context management"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.context = ContextManager()
    
    def test_add_message(self):
        """Test adding messages to context"""
        self.context.add_message("user", "test message")
        
        history = self.context.get_conversation_history()
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "test message"
    
    def test_add_test_case(self):
        """Test adding test cases"""
        self.context.add_test_case("test case 1")
        self.context.add_test_case("test case 2")
        
        cases = self.context.get_test_cases()
        assert len(cases) == 2
    
    def test_add_memory(self):
        """Test adding memory contexts"""
        memory = MemoryContext(
            id="mem1",
            test_case="test case",
            relevance_score=0.9
        )
        self.context.add_memory(memory)
        
        retrieved = self.context.get_relevant_memory(top_k=1)
        assert len(retrieved) == 1
        assert retrieved[0].id == "mem1"
    
    def test_iteration_increment(self):
        """Test iteration counter"""
        assert self.context.state.iteration == 0
        
        self.context.increment_iteration()
        assert self.context.state.iteration == 1
    
    def test_reset(self):
        """Test context reset"""
        self.context.add_message("user", "test")
        self.context.add_test_case("test case")
        
        self.context.reset()
        
        assert len(self.context.get_conversation_history()) == 0
        assert len(self.context.get_test_cases()) == 0

class TestGenerationState:
    """Test generation state model"""
    
    def test_state_creation(self):
        """Test creating generation state"""
        state = GenerationState(
            requirement="test requirement",
            context="test context"
        )
        
        assert state.requirement == "test requirement"
        assert state.context == "test context"
        assert len(state.test_cases) == 0
    
    def test_add_message(self):
        """Test adding messages to state"""
        state = GenerationState(requirement="test")
        state.add_message("user", "hello")
        
        assert len(state.messages) == 1
        assert state.messages[0]["role"] == "user"
    
    def test_add_test_case_to_state(self):
        """Test adding test case to state"""
        state = GenerationState(requirement="test")
        
        tc = TestCase(
            id="tc1",
            name="Test Case 1",
            description="Description",
            inputs={"a": 1},
            expected_output=2,
            assertion="assert result == 2"
        )
        
        state.add_test_case(tc)
        assert len(state.test_cases) == 1
        assert state.test_cases[0].name == "Test Case 1"
    
    def test_add_error(self):
        """Test error handling in state"""
        state = GenerationState(requirement="test")
        state.add_error("Test error")
        
        assert len(state.errors) == 1
        assert state.errors[0] == "Test error"

class TestConfiguration:
    """Test configuration"""
    
    def test_config_exists(self):
        """Test that config is properly defined"""
        assert hasattr(Config, "GOOGLE_API_KEY")
        assert hasattr(Config, "CHROMA_DB_PATH")
        assert hasattr(Config, "LLM_MODEL")
    
    def test_config_validation(self):
        """Test config validation"""
        # This would normally require GOOGLE_API_KEY to be set
        # Skipping for now as it requires setup
        pass

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
