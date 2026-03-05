"""
Vector Store module for maintaining semantic memory
Uses Chroma for free vector database capabilities
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from ..utils.logger import setup_logger
from ..utils.config import Config

logger = setup_logger(__name__)

class VectorStore:
    """
    Vector store for managing semantic memory of test cases
    Uses Chroma for persistent vector storage
    """
    
    def __init__(self, collection_name: str = Config.CHROMA_COLLECTION_NAME):
        """
        Initialize vector store
        
        Args:
            collection_name: Name of the Chroma collection
        """
        self.collection_name = collection_name
        
        # Create persistent Chroma client
        db_path = Path(Config.CHROMA_DB_PATH)
        db_path.mkdir(parents=True, exist_ok=True)
        
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=str(db_path),
            anonymized_telemetry=False,
        )
        
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        logger.info(f"Initialized VectorStore with collection: {collection_name}")
    
    def add_memory(
        self,
        documents: List[str],
        ids: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        Add documents to vector store
        
        Args:
            documents: List of document texts
            ids: List of unique identifiers
            metadata: Optional list of metadata dictionaries
        """
        try:
            if not metadata:
                metadata = [{"source": "test_case"} for _ in documents]
            
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadata
            )
            logger.info(f"Added {len(documents)} documents to memory")
        except Exception as e:
            logger.error(f"Error adding memory: {e}")
            raise
    
    def retrieve(
        self,
        query: str,
        n_results: int = Config.MEMORY_RETRIEVAL_LIMIT
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents from vector store
        
        Args:
            query: Query string
            n_results: Number of results to retrieve
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if not results or not results.get("documents"):
                return []
            
            # Format results
            retrieved = []
            for i, doc in enumerate(results["documents"][0]):
                retrieved.append({
                    "content": doc,
                    "id": results["ids"][0][i],
                    "distance": results["distances"][0][i] if results.get("distances") else 0,
                    "metadata": results["metadatas"][0][i] if results.get("metadatas") else {}
                })
            
            logger.info(f"Retrieved {len(retrieved)} relevant documents for query")
            return retrieved
            
        except Exception as e:
            logger.error(f"Error retrieving memory: {e}")
            return []
    
    def clear_memory(self) -> None:
        """Clear all memory from the vector store"""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("Cleared all memory from vector store")
        except Exception as e:
            logger.error(f"Error clearing memory: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}
