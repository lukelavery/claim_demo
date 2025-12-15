# """
# AWS S3 Storage Service Implementation.

# This is an example implementation showing how easy it is to swap storage providers
# using the dependency inversion principle.
# """

# from typing import Optional, List, Dict, Any
# import boto3
# from botocore.exceptions import ClientError
# import uuid
# import os
# from datetime import datetime, timedelta
# import logging

# from ..interfaces.storage_service import IStorageService, UploadResult, StorageFile, StorageException

# logger = logging.getLogger(__name__)


# class S3StorageService(IStorageService):
#     """
#     AWS S3 implementation of the IStorageService interface.
    
#     This demonstrates how easy it is to swap storage providers while keeping
#     the same business logic in DocumentService.
#     """
    
#     def __init__(self, bucket_name: str, region: str = 'us-east-1'):
#         """
#         Initialize S3 storage service.
        
#         Args:
#             bucket_name: Name of the S3 bucket
#             region: AWS region for the bucket
#         """
#         self.bucket_name = bucket_name
#         self.region = region
        
#         # Initialize S3 client
#         # In production, you'd configure credentials via IAM roles, env vars, or AWS config
#         self.s3_client = boto3.client('s3', region_name=region)
        
#     async def upload_file(
#         self,
#         file_content: bytes,
#         filename: str,
#         case_id: str,
#         content_type: Optional[str] = None,
#         metadata: Optional[Dict[str, Any]] = None
#     ) -> UploadResult:
#         """Upload a file to S3."""
#         try:
#             # Generate unique filename
#             file_extension = os.path.splitext(filename)[1]
#             unique_filename = f"{uuid.uuid4()}{file_extension}"
            
#             # Create storage path
#             storage_path = f"documents/{case_id}/{unique_filename}"
            
#             # Prepare metadata
#             s3_metadata = metadata or {}
#             s3_metadata['original_filename'] = filename
#             s3_metadata['case_id'] = case_id
#             s3_metadata['uploaded_at'] = datetime.utcnow().isoformat()
            
#             # Upload file to S3
#             self.s3_client.put_object(
#                 Bucket=self.bucket_name,
#                 Key=storage_path,
#                 Body=file_content,
#                 ContentType=content_type or 'application/octet-stream',
#                 Metadata=s3_metadata
#             )
            
#             # Generate download URL
#             download_url = await self.get_signed_url(storage_path)
            
#             return UploadResult(
#                 file_id=unique_filename,
#                 filename=filename,
#                 storage_path=storage_path,
#                 download_url=download_url,
#                 file_size=len(file_content),
#                 content_type=content_type or 'application/octet-stream',
#                 uploaded_at=datetime.utcnow().isoformat()
#             )
            
#         except ClientError as e:
#             logger.error(f"S3 error uploading {filename}: {str(e)}")
#             raise StorageException(f"S3 upload failed: {str(e)}", e)
#         except Exception as e:
#             logger.error(f"Failed to upload file {filename}: {str(e)}")
#             raise StorageException(f"File upload failed: {str(e)}", e)
    
#     async def get_signed_url(
#         self,
#         storage_path: str,
#         expiration_minutes: int = 60
#     ) -> str:
#         """Generate a signed URL for S3 object access."""
#         try:
#             url = self.s3_client.generate_presigned_url(
#                 'get_object',
#                 Params={'Bucket': self.bucket_name, 'Key': storage_path},
#                 ExpiresIn=expiration_minutes * 60  # Convert to seconds
#             )
#             return url
            
#         except ClientError as e:
#             logger.error(f"S3 error generating URL for {storage_path}: {str(e)}")
#             raise StorageException(f"Failed to generate download URL: {str(e)}", e)
    
#     async def delete_file(self, storage_path: str) -> bool:
#         """Delete a file from S3."""
#         try:
#             self.s3_client.delete_object(
#                 Bucket=self.bucket_name,
#                 Key=storage_path
#             )
            
#             logger.info(f"File deleted successfully from S3: {storage_path}")
#             return True
            
#         except ClientError as e:
#             logger.error(f"S3 error deleting {storage_path}: {str(e)}")
#             raise StorageException(f"Failed to delete file: {str(e)}", e)
    
#     async def list_files(
#         self,
#         case_id: Optional[str] = None,
#         prefix: Optional[str] = None
#     ) -> List[StorageFile]:
#         """List files in S3."""
#         try:
#             if case_id:
#                 search_prefix = f"documents/{case_id}/"
#             elif prefix:
#                 search_prefix = prefix
#             else:
#                 search_prefix = "documents/"
            
#             response = self.s3_client.list_objects_v2(
#                 Bucket=self.bucket_name,
#                 Prefix=search_prefix
#             )
            
#             files = []
#             for obj in response.get('Contents', []):
#                 # Get object metadata
#                 metadata_response = self.s3_client.head_object(
#                     Bucket=self.bucket_name,
#                     Key=obj['Key']
#                 )
                
#                 file_id = os.path.splitext(os.path.basename(obj['Key']))[0]
                
#                 storage_file = StorageFile(
#                     file_id=file_id,
#                     filename=os.path.basename(obj['Key']),
#                     storage_path=obj['Key'],
#                     file_size=obj['Size'],
#                     content_type=metadata_response.get('ContentType', 'application/octet-stream'),
#                     created_at=obj['LastModified'].isoformat(),
#                     metadata=metadata_response.get('Metadata', {})
#                 )
#                 files.append(storage_file)
            
#             return files
            
#         except ClientError as e:
#             logger.error(f"S3 error listing files: {str(e)}")
#             raise StorageException(f"Failed to list files: {str(e)}", e)
    
#     async def get_file_metadata(self, storage_path: str) -> StorageFile:
#         """Get metadata for a specific file in S3."""
#         try:
#             response = self.s3_client.head_object(
#                 Bucket=self.bucket_name,
#                 Key=storage_path
#             )
            
#             file_id = os.path.splitext(os.path.basename(storage_path))[0]
            
#             storage_file = StorageFile(
#                 file_id=file_id,
#                 filename=os.path.basename(storage_path),
#                 storage_path=storage_path,
#                 file_size=response.get('ContentLength', 0),
#                 content_type=response.get('ContentType', 'application/octet-stream'),
#                 created_at=response.get('LastModified', datetime.utcnow()).isoformat(),
#                 metadata=response.get('Metadata', {})
#             )
            
#             return storage_file
            
#         except ClientError as e:
#             logger.error(f"S3 error getting metadata for {storage_path}: {str(e)}")
#             raise StorageException(f"Failed to get file metadata: {str(e)}", e)
    
#     async def file_exists(self, storage_path: str) -> bool:
#         """Check if a file exists in S3."""
#         try:
#             self.s3_client.head_object(
#                 Bucket=self.bucket_name,
#                 Key=storage_path
#             )
#             return True
            
#         except ClientError as e:
#             if e.response['Error']['Code'] == '404':
#                 return False
#             else:
#                 logger.error(f"S3 error checking existence for {storage_path}: {str(e)}")
#                 return False