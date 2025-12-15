import boto3
from botocore.exceptions import ClientError
from typing import Optional
import logging
from .config import settings

logger = logging.getLogger(__name__)

class AWSClient:
    def __init__(self):
        self._s3_client = None
        
    @property
    def s3_client(self):
        """Lazy initialization of S3 client"""
        if self._s3_client is None:
            try:
                self._s3_client = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION
                )
            except Exception as e:
                logger.error(f"Failed to initialize S3 client: {e}")
                raise
        return self._s3_client
    
    async def check_bucket_exists(self, bucket_name: str) -> bool:
        """Check if S3 bucket exists and is accessible"""
        try:
            self.s3_client.head_bucket(Bucket=bucket_name)
            return True
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                logger.warning(f"Bucket {bucket_name} does not exist")
                return False
            else:
                logger.error(f"Error checking bucket {bucket_name}: {e}")
                return False
    
    async def create_bucket_if_not_exists(self, bucket_name: str) -> bool:
        """Create S3 bucket if it doesn't exist"""
        try:
            if await self.check_bucket_exists(bucket_name):
                return True
                
            # Create bucket
            if settings.AWS_REGION == 'us-east-1':
                # us-east-1 doesn't need LocationConstraint
                self.s3_client.create_bucket(Bucket=bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': settings.AWS_REGION}
                )
            
            logger.info(f"Created S3 bucket: {bucket_name}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to create bucket {bucket_name}: {e}")
            return False

# Global AWS client instance
aws_client = AWSClient()