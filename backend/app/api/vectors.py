"""
Vector database API endpoints using ChromaDB.
Provides endpoints for document vectorization and semantic search.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging

from ..services.chroma_service import get_chroma_service
from ..core.config import settings

router = APIRouter(prefix="/api/v1/vectors", tags=["vectors"])
logger = logging.getLogger(__name__)


class DocumentAddRequest(BaseModel):
    """Request model for adding documents to vector database."""
    documents: List[str]
    ids: Optional[List[str]] = None
    metadatas: Optional[List[Dict[str, Any]]] = None
    collection_name: Optional[str] = None


class DocumentSearchRequest(BaseModel):
    """Request model for searching documents."""
    query: str
    n_results: int = 5
    collection_name: Optional[str] = None
    where: Optional[Dict[str, Any]] = None


class DocumentDeleteRequest(BaseModel):
    """Request model for deleting documents."""
    ids: List[str]
    collection_name: Optional[str] = None


class SearchResponse(BaseModel):
    """Response model for search results."""
    documents: List[str]
    metadatas: List[Dict[str, Any]]
    distances: List[float]
    ids: List[str]
    total_results: int


@router.post("/documents/add")
async def add_documents(request: DocumentAddRequest):
    """
    Add documents to the vector database.
    
    This endpoint allows you to add text documents to ChromaDB for vector search.
    Documents will be automatically embedded using OpenAI's text-embedding-ada-002 model.
    """
    try:
        chroma_service = get_chroma_service()
        
        success = chroma_service.add_documents(
            documents=request.documents,
            metadatas=request.metadatas,
            ids=request.ids,
            collection_name=request.collection_name
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to add documents")
        
        return {
            "message": f"Successfully added {len(request.documents)} documents",
            "document_count": len(request.documents),
            "collection": request.collection_name or settings.CHROMA_COLLECTION_NAME
        }
        
    except Exception as e:
        logger.error(f"Error adding documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents/search", response_model=SearchResponse)
async def search_documents(request: DocumentSearchRequest):
    """
    Search for similar documents using semantic search.
    
    This endpoint performs vector similarity search to find documents
    that are semantically similar to the query text.
    """
    try:
        chroma_service = get_chroma_service()
        
        results = chroma_service.search_documents(
            query=request.query,
            n_results=request.n_results,
            collection_name=request.collection_name,
            where=request.where
        )
        
        return SearchResponse(
            documents=results["documents"],
            metadatas=results["metadatas"],
            distances=results["distances"],
            ids=results["ids"],
            total_results=len(results["documents"])
        )
        
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/delete")
async def delete_documents(request: DocumentDeleteRequest):
    """
    Delete documents from the vector database.
    
    This endpoint removes documents from ChromaDB by their IDs.
    """
    try:
        chroma_service = get_chroma_service()
        
        success = chroma_service.delete_documents(
            ids=request.ids,
            collection_name=request.collection_name
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete documents")
        
        return {
            "message": f"Successfully deleted {len(request.ids)} documents",
            "deleted_count": len(request.ids),
            "collection": request.collection_name or settings.CHROMA_COLLECTION_NAME
        }
        
    except Exception as e:
        logger.error(f"Error deleting documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/collections/{collection_name}/count")
async def get_collection_count(collection_name: str = None):
    """
    Get the number of documents in a collection.
    """
    try:
        chroma_service = get_chroma_service()
        count = chroma_service.get_collection_count(collection_name)
        
        return {
            "collection": collection_name or settings.CHROMA_COLLECTION_NAME,
            "document_count": count
        }
        
    except Exception as e:
        logger.error(f"Error getting collection count: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/collections/{collection_name}/reset")
async def reset_collection(collection_name: str = None):
    """
    Reset/clear all documents from a collection.
    
    WARNING: This action cannot be undone!
    """
    try:
        chroma_service = get_chroma_service()
        
        success = chroma_service.reset_collection(collection_name)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to reset collection")
        
        return {
            "message": f"Successfully reset collection",
            "collection": collection_name or settings.CHROMA_COLLECTION_NAME
        }
        
    except Exception as e:
        logger.error(f"Error resetting collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/admin/browse")
async def browse_documents(
    limit: int = 10,
    offset: int = 0,
    collection_name: Optional[str] = None
):
    """
    Browse all documents in the vector database with metadata.
    
    This endpoint provides a way to view all stored documents and their metadata
    for admin/debugging purposes.
    """
    try:
        chroma_service = get_chroma_service()
        
        # Get the collection
        collection = chroma_service.get_or_create_collection(collection_name)
        
        # Get all documents (ChromaDB doesn't have offset/limit, so we'll implement it ourselves)
        results = collection.get(limit=limit + offset if limit + offset > limit else None)
        
        # Apply offset manually
        if offset > 0:
            results = {
                'ids': results['ids'][offset:offset + limit] if results['ids'] else [],
                'documents': results['documents'][offset:offset + limit] if results['documents'] else [],
                'metadatas': results['metadatas'][offset:offset + limit] if results['metadatas'] else []
            }
        else:
            results = {
                'ids': results['ids'][:limit] if results['ids'] else [],
                'documents': results['documents'][:limit] if results['documents'] else [],
                'metadatas': results['metadatas'][:limit] if results['metadatas'] else []
            }
        
        # Get total count
        total_count = collection.count()
        
        return {
            "total_documents": total_count,
            "returned_count": len(results['ids']),
            "offset": offset,
            "limit": limit,
            "collection": collection_name or settings.CHROMA_COLLECTION_NAME,
            "documents": [
                {
                    "id": results['ids'][i],
                    "content": results['documents'][i][:200] + "..." if len(results['documents'][i]) > 200 else results['documents'][i],
                    "full_content_length": len(results['documents'][i]),
                    "metadata": results['metadatas'][i]
                }
                for i in range(len(results['ids']))
            ]
        }
        
    except Exception as e:
        logger.error(f"Error browsing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/admin/document/{document_id}")
async def get_document_by_id(
    document_id: str,
    collection_name: Optional[str] = None
):
    """
    Get a specific document by ID with full content and metadata.
    """
    try:
        chroma_service = get_chroma_service()
        
        # Get the collection
        collection = chroma_service.get_or_create_collection(collection_name)
        
        # Get specific document
        results = collection.get(ids=[document_id])
        
        if not results['ids']:
            raise HTTPException(status_code=404, detail=f"Document {document_id} not found")
        
        return {
            "id": results['ids'][0],
            "content": results['documents'][0],
            "content_length": len(results['documents'][0]),
            "metadata": results['metadatas'][0],
            "collection": collection_name or settings.CHROMA_COLLECTION_NAME
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/admin/collections")
async def list_collections():
    """
    List all collections in ChromaDB.
    """
    try:
        chroma_service = get_chroma_service()
        
        # Get all collections
        collections = chroma_service.client.list_collections()
        
        collection_info = []
        for collection in collections:
            try:
                count = collection.count()
                collection_info.append({
                    "name": collection.name,
                    "document_count": count,
                    "metadata": collection.metadata if hasattr(collection, 'metadata') else {}
                })
            except Exception as e:
                collection_info.append({
                    "name": collection.name,
                    "document_count": "error",
                    "error": str(e)
                })
        
        return {
            "total_collections": len(collection_info),
            "collections": collection_info
        }
        
    except Exception as e:
        logger.error(f"Error listing collections: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/admin/stats")
async def get_collection_stats(collection_name: Optional[str] = None):
    """
    Get detailed statistics about a collection.
    """
    try:
        chroma_service = get_chroma_service()
        
        # Get the collection
        collection = chroma_service.get_or_create_collection(collection_name)
        
        # Get all documents to analyze
        results = collection.get()
        
        # Calculate statistics
        total_docs = len(results['ids'])
        
        if total_docs == 0:
            return {
                "collection": collection_name or settings.CHROMA_COLLECTION_NAME,
                "total_documents": 0,
                "statistics": {}
            }
        
        # Analyze metadata
        metadata_stats = {}
        content_lengths = []
        
        for i in range(total_docs):
            metadata = results['metadatas'][i]
            content_lengths.append(len(results['documents'][i]))
            
            for key, value in metadata.items():
                if key not in metadata_stats:
                    metadata_stats[key] = {}
                
                if isinstance(value, (str, int, float, bool)):
                    value_str = str(value)
                    if value_str not in metadata_stats[key]:
                        metadata_stats[key][value_str] = 0
                    metadata_stats[key][value_str] += 1
        
        # Content length statistics
        avg_length = sum(content_lengths) / len(content_lengths)
        min_length = min(content_lengths)
        max_length = max(content_lengths)
        
        return {
            "collection": collection_name or settings.CHROMA_COLLECTION_NAME,
            "total_documents": total_docs,
            "content_statistics": {
                "average_length": round(avg_length, 2),
                "min_length": min_length,
                "max_length": max_length,
                "total_characters": sum(content_lengths)
            },
            "metadata_distribution": metadata_stats
        }
        
    except Exception as e:
        logger.error(f"Error getting collection stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def vector_health_check():
    """
    Check the health of the vector database service.
    """
    try:
        chroma_service = get_chroma_service()
        
        # Try to get collection count as a health check
        count = chroma_service.get_collection_count()
        
        return {
            "status": "healthy",
            "service": "ChromaDB",
            "collection": settings.CHROMA_COLLECTION_NAME,
            "document_count": count,
            "persist_directory": settings.CHROMA_PERSIST_DIRECTORY
        }
        
    except Exception as e:
        logger.error(f"Vector service health check failed: {e}")
        raise HTTPException(status_code=503, detail=f"Vector service unhealthy: {str(e)}")