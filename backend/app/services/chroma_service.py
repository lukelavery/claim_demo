"""
ChromaDB service for vector database operations.
Provides a simple interface for storing and querying document embeddings.
"""

import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)


class ChromaService:
    """Service for managing ChromaDB operations."""
    
    def __init__(self, persist_directory: str = "./chroma_data", embedding_function=None):
        """
        Initialize ChromaDB client.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            embedding_function: Custom embedding function (for testing)
        """
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(
                allow_reset=True,
                anonymized_telemetry=False
            )
        )
        
        # Use provided embedding function or default to OpenAI
        if embedding_function:
            self.embedding_function = embedding_function
        else:
            try:
                # Use OpenAI embeddings (requires API key)
                self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                    model_name="text-embedding-ada-002"
                )
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI embeddings: {e}")
                # Fallback to default sentence transformers for testing
                self.embedding_function = embedding_functions.DefaultEmbeddingFunction()
        
        # Default collection for documents
        self.collection_name = "documents"
        self._collection = None
        
    def get_or_create_collection(self, collection_name: str = None) -> chromadb.Collection:
        """
        Get or create a ChromaDB collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            ChromaDB collection instance
        """
        if collection_name is None:
            collection_name = self.collection_name
            
        try:
            collection = self.client.get_or_create_collection(
                name=collection_name,
                embedding_function=self.embedding_function
            )
            self._collection = collection
            logger.info(f"Successfully connected to collection: {collection_name}")
            return collection
        except Exception as e:
            logger.error(f"Error creating/accessing collection {collection_name}: {e}")
            raise
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]] = None,
        ids: List[str] = None,
        collection_name: str = None
    ) -> bool:
        """
        Add documents to the vector database.
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries for each document
            ids: List of unique IDs for each document
            collection_name: Name of the collection
            
        Returns:
            True if successful, False otherwise
        """
        try:
            collection = self.get_or_create_collection(collection_name)
            
            # Generate IDs if not provided
            if ids is None:
                ids = [f"doc_{i}" for i in range(len(documents))]
            
            # Add empty metadata if not provided
            if metadatas is None:
                metadatas = [{}] * len(documents)
            
            collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully added {len(documents)} documents to collection")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return False
    
    def search_documents(
        self,
        query: str,
        n_results: int = 5,
        collection_name: str = None,
        where: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Search for similar documents using vector similarity.
        
        Args:
            query: Search query text
            n_results: Number of results to return
            collection_name: Name of the collection
            where: Metadata filter conditions
            
        Returns:
            Dictionary containing search results
        """
        try:
            collection = self.get_or_create_collection(collection_name)
            
            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where
            )
            
            logger.info(f"Search completed, found {len(results['documents'][0])} results")
            
            return {
                "documents": results["documents"][0],
                "metadatas": results["metadatas"][0],
                "distances": results["distances"][0],
                "ids": results["ids"][0]
            }
            
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return {"documents": [], "metadatas": [], "distances": [], "ids": []}
    
    def delete_documents(
        self,
        ids: List[str],
        collection_name: str = None
    ) -> bool:
        """
        Delete documents from the collection.
        
        Args:
            ids: List of document IDs to delete
            collection_name: Name of the collection
            
        Returns:
            True if successful, False otherwise
        """
        try:
            collection = self.get_or_create_collection(collection_name)
            collection.delete(ids=ids)
            
            logger.info(f"Successfully deleted {len(ids)} documents")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False
    
    def get_collection_count(self, collection_name: str = None) -> int:
        """
        Get the number of documents in a collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            Number of documents in the collection
        """
        try:
            collection = self.get_or_create_collection(collection_name)
            return collection.count()
        except Exception as e:
            logger.error(f"Error getting collection count: {e}")
            return 0
    
    def reset_collection(self, collection_name: str = None) -> bool:
        """
        Reset/clear all documents from a collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if collection_name is None:
                collection_name = self.collection_name
                
            self.client.delete_collection(name=collection_name)
            logger.info(f"Successfully reset collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False


# Global instance
chroma_service = None


def get_chroma_service() -> ChromaService:
    """Get the global ChromaService instance."""
    global chroma_service
    if chroma_service is None:
        chroma_service = ChromaService()
    return chroma_service