"""
Abstract storage service interface for dependency inversion.

This interface defines the contract for storage services, allowing the application
to be agnostic to the specific storage implementation (Firebase, AWS S3, etc.).
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from dataclasses import dataclass


@dataclass
class UploadResult:
    """Result of a successful file upload operation."""
    file_id: str
    filename: str
    storage_path: str
    download_url: str
    file_size: int
    content_type: str
    uploaded_at: str


@dataclass
class StorageFile:
    """Metadata for a file in storage."""
    file_id: str
    filename: str
    storage_path: str
    file_size: int
    content_type: str
    created_at: str
    metadata: Optional[Dict[str, Any]] = None


class IStorageService(ABC):
    """
    Abstract interface for storage services.
    
    This interface enables dependency inversion by allowing the application
    to depend on abstractions rather than concrete implementations.
    """

    @abstractmethod
    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        case_id: str,
        content_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> UploadResult:
        """
        Upload a file to storage.
        
        Args:
            file_content: The file content as bytes
            filename: Original filename
            case_id: Case identifier for organization
            content_type: MIME type of the file
            metadata: Additional metadata to store with the file
            
        Returns:
            UploadResult with file details and download URL
            
        Raises:
            StorageException: If upload fails
        """
        pass

    @abstractmethod
    async def get_signed_url(
        self,
        storage_path: str,
        expiration_minutes: int = 60
    ) -> str:
        """
        Generate a signed URL for accessing a file.
        
        Args:
            storage_path: Path to the file in storage
            expiration_minutes: URL expiration time in minutes
            
        Returns:
            Signed URL for file access
            
        Raises:
            StorageException: If URL generation fails
        """
        pass

    @abstractmethod
    async def delete_file(self, storage_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            True if deletion was successful
            
        Raises:
            StorageException: If deletion fails
        """
        pass

    @abstractmethod
    async def list_files(
        self,
        case_id: Optional[str] = None,
        prefix: Optional[str] = None
    ) -> List[StorageFile]:
        """
        List files in storage.
        
        Args:
            case_id: Filter by case ID
            prefix: Filter by path prefix
            
        Returns:
            List of StorageFile objects
            
        Raises:
            StorageException: If listing fails
        """
        pass

    @abstractmethod
    async def get_file_metadata(self, storage_path: str) -> StorageFile:
        """
        Get metadata for a specific file.
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            StorageFile with metadata
            
        Raises:
            StorageException: If file not found or metadata retrieval fails
        """
        pass

    @abstractmethod
    async def file_exists(self, storage_path: str) -> bool:
        """
        Check if a file exists in storage.
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            True if file exists, False otherwise
        """
        pass


class StorageException(Exception):
    """Base exception for storage service errors."""
    
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(message)
        self.original_error = original_error