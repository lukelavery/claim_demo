import firebase_admin
from firebase_admin import credentials, storage
from typing import Optional, IO, List, Dict, Any
import os
import uuid
from datetime import datetime, timedelta
import logging
from ..core.config import settings
from ..interfaces.storage_service import IStorageService, UploadResult, StorageFile, StorageException

logger = logging.getLogger(__name__)

class FirebaseService(IStorageService):
    def __init__(self):
        self._initialized = False
        self._bucket = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                if settings.FIREBASE_CREDENTIALS_PATH and os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
                    # Initialize with service account credentials
                    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                    firebase_admin.initialize_app(cred, {
                        'storageBucket': settings.FIREBASE_STORAGE_BUCKET
                    })
                else:
                    # Initialize with default credentials (for production environments)
                    cred = credentials.ApplicationDefault()
                    firebase_admin.initialize_app(cred, {
                        'storageBucket': settings.FIREBASE_STORAGE_BUCKET
                    })
            
            # Get storage bucket
            self._bucket = storage.bucket()
            self._initialized = True
            logger.info("Firebase initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {str(e)}")
            self._initialized = False
    
    def is_initialized(self) -> bool:
        """Check if Firebase is properly initialized"""
        return self._initialized and self._bucket is not None
    
    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        case_id: str,
        content_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> UploadResult:
        """
        Upload a file to Firebase Storage
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            case_id: Case identifier for organization
            content_type: MIME type of the file
            metadata: Additional metadata to store with the file
            
        Returns:
            UploadResult: Upload result with file info
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            # Generate unique filename
            file_extension = os.path.splitext(filename)[1]
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # Create storage path
            if case_id:
                storage_path = f"documents/{case_id}/{unique_filename}"
            else:
                storage_path = f"documents/general/{unique_filename}"
            
            # Upload file
            blob = self._bucket.blob(storage_path)
            
            # For binary content (like PDFs), use upload_from_string with bytes
            # For text content, Firebase handles it properly
            if isinstance(file_content, bytes):
                blob.upload_from_string(
                    file_content, 
                    content_type=content_type
                )
            else:
                # For string content
                blob.upload_from_string(
                    file_content, 
                    content_type=content_type or 'text/plain'
                )
            
            # Make file publicly readable (optional - adjust based on security requirements)
            # blob.make_public()
            
            # Get download URL (this requires the file to be public)
            # For private files, you'll need to generate signed URLs
            download_url = await self.get_signed_url(storage_path)
            
            # Create UploadResult
            upload_result = UploadResult(
                file_id=unique_filename,
                filename=filename,
                storage_path=storage_path,
                download_url=download_url,
                file_size=len(file_content),
                content_type=content_type or 'application/octet-stream',
                uploaded_at=datetime.utcnow().isoformat()
            )
            
            logger.info(f"File uploaded successfully: {storage_path}")
            return upload_result
            
        except Exception as e:
            logger.error(f"Failed to upload file {filename}: {str(e)}")
            raise StorageException(f"File upload failed: {str(e)}", e)
    
    async def get_signed_url(
        self,
        storage_path: str,
        expiration_minutes: int = 60
    ) -> str:
        """
        Generate a signed URL for private file access
        
        Args:
            storage_path: Path to the file in storage
            expiration_minutes: URL expiration time in minutes
            
        Returns:
            str: Signed URL
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            blob = self._bucket.blob(storage_path)
            
            # Generate signed URL
            url = blob.generate_signed_url(
                expiration=datetime.utcnow() + timedelta(minutes=expiration_minutes),
                method='GET'
            )
            
            return url
            
        except Exception as e:
            logger.error(f"Failed to generate signed URL for {storage_path}: {str(e)}")
            raise StorageException(f"Failed to generate download URL: {str(e)}", e)
    
    async def delete_file(self, storage_path: str) -> bool:
        """
        Delete a file from Firebase Storage
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            bool: True if deleted successfully
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            blob = self._bucket.blob(storage_path)
            blob.delete()
            
            logger.info(f"File deleted successfully: {storage_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete file {storage_path}: {str(e)}")
            raise StorageException(f"Failed to delete file: {str(e)}", e)
    
    async def list_files(
        self,
        case_id: Optional[str] = None,
        prefix: Optional[str] = None
    ) -> List[StorageFile]:
        """
        List files for a specific case or all files
        
        Args:
            case_id: Optional case ID to filter files
            prefix: Optional prefix to filter files
            
        Returns:
            List[StorageFile]: List of file information
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            if case_id:
                search_prefix = f"documents/{case_id}/"
            elif prefix:
                search_prefix = prefix
            else:
                search_prefix = "documents/"
            
            blobs = self._bucket.list_blobs(prefix=search_prefix)
            
            files = []
            for blob in blobs:
                # Extract file_id from the blob name (last part of path without extension)
                file_id = os.path.splitext(os.path.basename(blob.name))[0]
                
                storage_file = StorageFile(
                    file_id=file_id,
                    filename=os.path.basename(blob.name),
                    storage_path=blob.name,
                    file_size=blob.size or 0,
                    content_type=blob.content_type or 'application/octet-stream',
                    created_at=blob.time_created.isoformat() if blob.time_created else datetime.utcnow().isoformat(),
                    metadata=blob.metadata
                )
                files.append(storage_file)
            
            return files
            
        except Exception as e:
            logger.error(f"Failed to list files: {str(e)}")
            raise StorageException(f"Failed to list files: {str(e)}", e)
    
    async def get_file_metadata(self, storage_path: str) -> StorageFile:
        """
        Get metadata for a specific file.
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            StorageFile: File metadata
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            blob = self._bucket.blob(storage_path)
            blob.reload()  # Fetch metadata from server
            
            # Extract file_id from the blob name
            file_id = os.path.splitext(os.path.basename(blob.name))[0]
            
            storage_file = StorageFile(
                file_id=file_id,
                filename=os.path.basename(blob.name),
                storage_path=blob.name,
                file_size=blob.size or 0,
                content_type=blob.content_type or 'application/octet-stream',
                created_at=blob.time_created.isoformat() if blob.time_created else datetime.utcnow().isoformat(),
                metadata=blob.metadata
            )
            
            return storage_file
            
        except Exception as e:
            logger.error(f"Failed to get file metadata for {storage_path}: {str(e)}")
            raise StorageException(f"Failed to get file metadata: {str(e)}", e)
    
    async def file_exists(self, storage_path: str) -> bool:
        """
        Check if a file exists in storage.
        
        Args:
            storage_path: Path to the file in storage
            
        Returns:
            bool: True if file exists, False otherwise
        """
        if not self.is_initialized():
            raise StorageException("Firebase service not initialized")
        
        try:
            blob = self._bucket.blob(storage_path)
            return blob.exists()
            
        except Exception as e:
            logger.error(f"Failed to check file existence for {storage_path}: {str(e)}")
            return False

    def health_check(self) -> dict:
        """
        Check the health of Firebase service
        
        Returns:
            dict: Health status
        """
        return {
            "initialized": self.is_initialized(),
            "bucket_name": settings.FIREBASE_STORAGE_BUCKET,
            "service": "firebase_storage"
        }

# Global instance
firebase_service = FirebaseService()