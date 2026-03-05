"""
LLM Agent using Google Gemini
Handles all interactions with the language model
"""
from typing import Optional, List, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from ..utils.config import Config
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class LLMAgent:
    """
    Language Model Agent using Google Gemini
    Handles natural language understanding and generation
    """
    
    def __init__(self, model: str = Config.LLM_MODEL):
        """
        Initialize LLM agent
        
        Args:
            model: LLM model name
        """
        try:
            self.model = model
            self.llm = ChatGoogleGenerativeAI(
                model=model,
                google_api_key=Config.GOOGLE_API_KEY,
                temperature=Config.LLM_TEMPERATURE,
                max_output_tokens=Config.LLM_MAX_TOKENS,
                convert_system_message_to_human=True
            )
            logger.info(f"Initialized LLMAgent with model: {model}")
        except Exception as e:
            logger.error(f"Failed to initialize LLMAgent: {e}")
            raise
    
    def invoke(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Invoke LLM with messages
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            system_prompt: Optional system prompt
            
        Returns:
            LLM response text
        """
        try:
            # Convert messages to langchain format
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))
            
            # Invoke LLM
            response = self.llm.invoke(langchain_messages)
            
            logger.debug(f"LLM invoked successfully")
            return response.content
            
        except Exception as e:
            logger.error(f"Error invoking LLM: {e}")
            raise
    
    def stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ):
        """
        Stream LLM response
        
        Args:
            messages: List of message dictionaries
            system_prompt: Optional system prompt
            
        Yields:
            Streaming response chunks
        """
        try:
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))
            
            # Stream response
            for chunk in self.llm.stream(langchain_messages):
                yield chunk.content
                
        except Exception as e:
            logger.error(f"Error streaming LLM: {e}")
            raise
