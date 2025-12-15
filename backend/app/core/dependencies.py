"""
Dependency injection factory for services.
This module provides factory functions for creating service instances with proper dependencies.
"""

from ..interfaces.storage_service import IStorageService
from ..interfaces.analysis_service import IAnalysisService
from ..services.firebase_service import FirebaseService
from ..services.document_service import DocumentService
from ..services.openai_analysis_service import OpenAIAnalysisService


def create_storage_service() -> IStorageService:
    """
    Factory function to create a storage service implementation.
    
    Currently returns Firebase implementation, but can be easily swapped
    for other implementations (AWS S3, Google Cloud Storage, etc.)
    
    To switch to S3, simply uncomment the lines below and comment out Firebase:
    
    # from ..services.s3_storage_service import S3StorageService
    # return S3StorageService(bucket_name="my-app-documents", region="us-east-1")
    
    Returns:
        IStorageService: The storage service implementation
    """
    return FirebaseService()


def create_analysis_service() -> IAnalysisService:
    """
    Factory function to create an AI analysis service implementation.
    
    Currently returns OpenAI implementation, but can be easily swapped
    for other implementations (Anthropic, Azure OpenAI, local models, etc.)
    
    Returns:
        IAnalysisService: The AI analysis service implementation
    """
    storage_service = create_storage_service()
    return OpenAIAnalysisService(storage_service)


def create_document_service() -> DocumentService:
    """
    Factory function to create a document service with proper dependencies injected.
    
    Returns:
        DocumentService: The document service with storage dependency injected
    """
    storage_service = create_storage_service()
    return DocumentService(storage_service)


# Global service instances (singleton pattern)
# TODO use a proper DI container
_storage_service: IStorageService = None
_document_service: DocumentService = None
_analysis_service: IAnalysisService = None


def get_storage_service() -> IStorageService:
    """
    Get the singleton storage service instance.
    
    Returns:
        IStorageService: The storage service instance
    """
    global _storage_service
    if _storage_service is None:
        _storage_service = create_storage_service()
    return _storage_service


def get_document_service() -> DocumentService:
    """
    Get the singleton document service instance.
    
    Returns:
        DocumentService: The document service instance
    """
    global _document_service
    if _document_service is None:
        _document_service = create_document_service()
    return _document_service


def get_analysis_service() -> IAnalysisService:
    """
    Get the singleton analysis service instance.
    
    Returns:
        IAnalysisService: The AI analysis service instance
    """
    global _analysis_service
    if _analysis_service is None:
        _analysis_service = create_analysis_service()
    return _analysis_service