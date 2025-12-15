from typing import Optional, Dict, Any, List
from fastapi import HTTPException, UploadFile, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
import logging
from ..interfaces.storage_service import IStorageService, UploadResult, StorageException
from ..models.document import Document
from ..core.database import get_db
from .openai_analysis_service import OpenAIAnalysisService
from .document_processing_service import DocumentProcessingService
from .chroma_service import get_chroma_service
from .chronology_service import ChronologyExtractionService

logger = logging.getLogger(__name__)


class DocumentService:
    """
    Service layer for document operations.
    Handles business logic, validation, and orchestration of document-related operations.
    """
    
    def __init__(self, storage_service: IStorageService, db_session: Session = None):
        self.storage_service = storage_service
        self.db_session = db_session
        self.max_file_size = 50 * 1024 * 1024  # 50MB
        self.ai_analysis_service = OpenAIAnalysisService(storage_service)
        self.document_processing_service = DocumentProcessingService()
        self.chroma_service = get_chroma_service()
        self.chronology_service = ChronologyExtractionService()
        self.allowed_file_types = {
            'text/plain': ['.txt'],
            'application/pdf': ['.pdf'],
            'application/msword': ['.doc'],
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
            'image/jpeg': ['.jpg', '.jpeg'],
            'image/png': ['.png'],
            'image/gif': ['.gif'],
            'application/vnd.ms-excel': ['.xls'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']
        }

    async def upload_document(
        self,
        file: UploadFile,
        case_id: Optional[str] = None,
        client_name: Optional[str] = None,
        claimant_name: Optional[str] = None,
        document_type: str = "general",
        db: Session = None
    ) -> Dict[str, Any]:
        """
        Upload a document with business logic validation and processing.
        
        Args:
            file: The uploaded file
            case_id: Optional case identifier
            client_name: Optional client name
            claimant_name: Optional claimant name
            document_type: Type of document being uploaded
            
        Returns:
            Dict containing upload result and metadata
            
        Raises:
            HTTPException: For validation errors or upload failures
        """
        # Validate file
        await self._validate_file(file)
        
        # Read file content
        file_content = await file.read()
        
        # Perform AI analysis for metadata extraction
        ai_metadata = None
        try:
            ai_metadata = await self.ai_analysis_service.analyze_document_metadata(
                document_path=file.filename,
                file_content=file_content,
                original_filename=file.filename
            )
            logger.info(f"AI analysis completed for {file.filename}: confidence={ai_metadata.get('confidence', 0)}")
        except Exception as e:
            logger.warning(f"AI analysis failed for {file.filename}: {str(e)}")
            # Continue with upload even if AI analysis fails
        
        try:
            # Upload to storage service
            upload_result = await self.storage_service.upload_file(
                file_content=file_content,
                filename=file.filename,
                case_id=case_id,
                content_type=file.content_type
            )
            
            # Save document record to database if db session is provided
            document_record = None
            if db:
                # Prepare AI metadata fields
                ai_suggested_name = ai_metadata.get('suggested_name') if ai_metadata else None
                ai_extracted_date = ai_metadata.get('document_date') if ai_metadata else None
                ai_summary = ai_metadata.get('summary') if ai_metadata else None
                ai_confidence_score = ai_metadata.get('confidence') if ai_metadata else None
                
                document_record = Document(
                    file_id=upload_result.file_id,
                    name=file.filename,
                    storage_path=upload_result.storage_path,
                    size=upload_result.file_size,
                    content_type=upload_result.content_type,
                    case_id=case_id,
                    document_type=document_type,
                    document_category=self._categorize_document(file.filename),
                    client_name=client_name,
                    claimant_name=claimant_name,
                    processing_status="uploaded",
                    ai_suggested_name=ai_suggested_name,
                    ai_extracted_date=ai_extracted_date,
                    ai_summary=ai_summary,
                    ai_confidence_score=ai_confidence_score,
                    ai_processed_at=func.now() if ai_metadata else None
                )
                
                db.add(document_record)
                db.commit()
                db.refresh(document_record)
                
                logger.info(f"Document saved to database: {file.filename} (ID: {document_record.id})")
            
            # Extract text content and add to vector database
            vector_ingestion_success = await self._ingest_document_to_vector_db(
                file_content=file_content,
                filename=file.filename,
                document_record=document_record,
                case_id=case_id,
                document_type=document_type,
                ai_metadata=ai_metadata
            )
            
            # Extract chronology events and save to database
            chronology_events_count = 0
            if document_record and case_id:
                try:
                    chronology_events_count = await self._extract_chronology_events(
                        file_content=file_content,
                        document_record=document_record,
                        case_id=case_id,
                        client_name=client_name,
                        claimant_name=claimant_name,
                        db=db
                    )
                    logger.info(f"Extracted {chronology_events_count} chronology events from {file.filename}")
                except Exception as e:
                    logger.error(f"Failed to extract chronology events from {file.filename}: {str(e)}")
                    # Continue even if chronology extraction fails
            
            # Build response with business context
            response_data = self._build_upload_response(
                upload_result=upload_result,
                case_id=case_id,
                client_name=client_name,
                claimant_name=claimant_name,
                document_type=document_type,
                db_record=document_record,
                ai_metadata=ai_metadata
            )
            
            logger.info(f"Document uploaded successfully: {file.filename} for case {case_id}")
            
            return {
                "success": True,
                "message": "Document uploaded successfully",
                "data": response_data,
                "vector_ingestion": {
                    "success": vector_ingestion_success,
                    "searchable": vector_ingestion_success
                },
                "chronology_processing": {
                    "enabled": True,
                    "events_extracted": chronology_events_count,
                    "note": f"Extracted {chronology_events_count} timeline events from document"
                }
            }
            
        except StorageException as e:
            logger.error(f"Storage error for file {file.filename}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Storage error: {str(e)}")
        except Exception as e:
            logger.error(f"Upload failed for file {file.filename}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

    async def get_case_documents(self, case_id: str, db: Session = None) -> Dict[str, Any]:
        """
        Retrieve all documents for a specific case.
        
        Args:
            case_id: The case identifier
            db: Database session
            
        Returns:
            Dict containing case documents and metadata
        """
        try:
            # If we have a database session, fetch from database first
            processed_files = []
            
            if db:
                # Fetch documents from database
                db_documents = db.query(Document).filter(Document.case_id == case_id).all()
                processed_files = [doc.to_dict() for doc in db_documents]
                logger.info(f"Found {len(processed_files)} documents in database for case {case_id}")
            
            # If no documents in database, fall back to storage service
            if not processed_files:
                files = await self.storage_service.list_files(case_id=case_id)
                
                # Convert StorageFile objects to dicts for processing
                file_dicts = []
                for storage_file in files:
                    file_dict = {
                        "name": storage_file.filename,
                        "storage_path": storage_file.storage_path,
                        "size": storage_file.file_size,
                        "content_type": storage_file.content_type,
                        "created": storage_file.created_at,
                        "file_id": storage_file.file_id
                    }
                    file_dicts.append(file_dict)
                
                # Add business logic for document categorization or filtering if needed
                processed_files = self._process_document_list(file_dicts, case_id)
                logger.info(f"Found {len(processed_files)} documents in storage for case {case_id}")
            
            return {
                "success": True,
                "case_id": case_id,
                "documents": processed_files,
                "count": len(processed_files),
                "summary": self._generate_case_summary(processed_files)
            }
            
        except StorageException as e:
            logger.error(f"Storage error getting documents for {case_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Storage error: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to get case documents for {case_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {str(e)}")

    async def get_document_download_url(
        self, 
        storage_path: str, 
        expires_in_minutes: int = 60
    ) -> Dict[str, Any]:
        """
        Generate a signed URL for document download.
        
        Args:
            storage_path: Path to the document in storage
            expires_in_minutes: URL expiration time in minutes
            
        Returns:
            Dict containing download URL and metadata
        """
        try:
            download_url = await self.storage_service.get_signed_url(
                storage_path, 
                expiration_minutes=expires_in_minutes
            )
            
            return {
                "success": True,
                "download_url": download_url,
                "expires_in_minutes": expires_in_minutes,
                "storage_path": storage_path,
                "expires_at": self._calculate_expiry_time(expires_in_minutes * 60)
            }
            
        except StorageException as e:
            logger.error(f"Storage error generating URL for {storage_path}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Storage error: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to generate download URL for {storage_path}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to generate download URL: {str(e)}")

    async def delete_document(self, storage_path: str, db: Session = None) -> Dict[str, Any]:
        """
        Delete a document from both storage and database.
        
        Args:
            storage_path: Path to the document in storage
            db: Database session
            
        Returns:
            Dict containing deletion result
        """
        try:
            # First, try to find the document in database
            db_document = None
            if db:
                db_document = db.query(Document).filter(Document.storage_path == storage_path).first()
                if not db_document:
                    logger.warning(f"Document not found in database: {storage_path}")
            
            # Delete from storage service
            success = await self.storage_service.delete_file(storage_path)
            
            if success:
                # Delete from vector database
                vector_deletion_success = await self._remove_document_from_vector_db(
                    storage_path=storage_path,
                    document_record=db_document
                )
                
                # Delete from database if record exists
                if db and db_document:
                    db.delete(db_document)
                    db.commit()
                    logger.info(f"Document deleted from database: {db_document.name} (ID: {db_document.id})")
                
                logger.info(f"Document deleted successfully: {storage_path}")
                return {
                    "success": True,
                    "message": "Document deleted successfully from storage, database, and vector search",
                    "storage_path": storage_path,
                    "db_record_deleted": db_document is not None,
                    "vector_deletion": vector_deletion_success,
                    "document_name": db_document.name if db_document else "unknown"
                }
            else:
                raise HTTPException(status_code=404, detail="Document not found in storage or already deleted")
                
        except HTTPException:
            raise
        except StorageException as e:
            logger.error(f"Storage error deleting {storage_path}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Storage error: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to delete document {storage_path}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

    async def delete_document_by_id(self, document_id: int, db: Session) -> Dict[str, Any]:
        """
        Delete a document by its database ID.
        
        Args:
            document_id: Database ID of the document to delete
            db: Database session
            
        Returns:
            Dict containing deletion result
        """
        try:
            # Find the document in database
            db_document = db.query(Document).filter(Document.id == document_id).first()
            
            if not db_document:
                raise HTTPException(status_code=404, detail=f"Document with ID {document_id} not found")
            
            storage_path = db_document.storage_path
            document_name = db_document.name
            
            # Delete from storage service
            try:
                await self.storage_service.delete_file(storage_path)
                logger.info(f"Document deleted from storage: {storage_path}")
            except (StorageException, Exception) as e:
                logger.warning(f"Could not delete from storage (may already be deleted): {storage_path} - {str(e)}")
            
            # Delete from vector database
            vector_deletion_success = await self._remove_document_from_vector_db(
                storage_path=storage_path,
                document_record=db_document
            )
            
            # Delete from database
            db.delete(db_document)
            db.commit()
            
            logger.info(f"Document deleted successfully: {document_name} (ID: {document_id})")
            return {
                "success": True,
                "message": "Document deleted successfully from storage, database, and vector search",
                "document_id": document_id,
                "document_name": document_name,
                "storage_path": storage_path,
                "vector_deletion": vector_deletion_success
            }
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete document ID {document_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

    async def get_service_health(self) -> Dict[str, Any]:
        """
        Check the health of the document service.
        
        Returns:
            Dict containing health status and details
        """
        try:
            # Try to perform a basic operation to check service health
            # This is storage-agnostic approach
            await self.storage_service.file_exists("health-check-test")
            
            return {
                "status": "healthy",
                "message": "Document storage service is operational",
                "service": "document_storage"
            }
                
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "message": f"Health check failed: {str(e)}",
                "service": "document_storage"
            }

    async def _validate_file(self, file: UploadFile):
        """Validate the uploaded file."""
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Read file content for size validation
        file_content = await file.read()
        
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="Empty file provided")
        
        # Check file size
        if len(file_content) > self.max_file_size:
            max_size_mb = self.max_file_size // (1024 * 1024)
            raise HTTPException(
                status_code=413, 
                detail=f"File too large. Maximum size is {max_size_mb}MB"
            )
        
        # Reset file pointer for subsequent reads
        await file.seek(0)

    def _build_upload_response(
        self,
        upload_result: UploadResult,
        case_id: Optional[str],
        client_name: Optional[str],
        claimant_name: Optional[str],
        document_type: str,
        db_record: Optional[Document] = None,
        ai_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Build the upload response with business context."""
        response = {
            "document_id": upload_result.file_id,
            "filename": upload_result.filename,
            "storage_path": upload_result.storage_path,
            "download_url": upload_result.download_url,
            "size": upload_result.file_size,
            "content_type": upload_result.content_type,
            "case_id": case_id,
            "client_name": client_name,
            "claimant_name": claimant_name,
            "document_type": document_type,
            "uploaded_at": upload_result.uploaded_at,
            "status": "uploaded"
        }
        
        # Add database record information if available
        if db_record:
            response.update({
                "db_id": db_record.id,
                "document_category": db_record.document_category,
                "processing_status": db_record.processing_status,
                "created_at": db_record.created_at.isoformat() if db_record.created_at else None
            })
        
        # Add AI metadata if available
        if ai_metadata:
            response.update({
                "ai_metadata": {
                    "suggested_name": ai_metadata.get('suggested_name'),
                    "document_date": ai_metadata.get('document_date'),
                    "summary": ai_metadata.get('summary'),
                    "confidence": ai_metadata.get('confidence'),
                    "analysis_available": True
                }
            })
        else:
            response.update({
                "ai_metadata": {
                    "analysis_available": False,
                    "reason": "AI analysis failed or not attempted"
                }
            })
        
        return response

    def _process_document_list(self, files: List[Dict], case_id: str) -> List[Dict]:
        """Process and enrich the document list with business logic."""
        processed_files = []
        
        for file_info in files:
            processed_file = {
                **file_info,
                "case_id": case_id,
                "document_category": self._categorize_document(file_info.get("name", "")),
                "processing_status": "available"
            }
            processed_files.append(processed_file)
        
        return processed_files

    def _categorize_document(self, filename: str) -> str:
        """Categorize document based on filename into four main categories."""
        filename_lower = filename.lower()
        
        # Court Documents - legal proceedings, tribunal documents, witness statements
        if any(term in filename_lower for term in [
            'tribunal', 'court', 'witness', 'statement', 'claim', 'response', 
            'judgment', 'order', 'hearing', 'evidence', 'submission', 'pleading',
            'affidavit', 'declaration', 'bundle', 'skeleton', 'argument'
        ]):
            return "court_documents"
        
        # Contracts & Policies - employment contracts, policies, procedures, handbooks
        elif any(term in filename_lower for term in [
            'contract', 'agreement', 'policy', 'procedure', 'handbook', 
            'terms', 'conditions', 'employment', 'job_description', 'offer',
            'disciplinary', 'grievance_policy', 'hr_policy', 'code_of_conduct'
        ]):
            return "contracts_policies"
        
        # Correspondence - emails, letters, memos, communications
        elif any(term in filename_lower for term in [
            'email', 'letter', 'correspondence', 'memo', 'memorandum',
            'communication', 'message', 'chain', 'reply', 'response_letter',
            'grievance_letter', 'complaint', 'notice', 'notification'
        ]):
            return "correspondence"
        
        # General Documents - everything else
        else:
            return "general_documents"

    def _generate_case_summary(self, files: List[Dict]) -> Dict[str, Any]:
        """Generate a summary of case documents."""
        if not files:
            return {"total_documents": 0}
        
        categories = {}
        total_size = 0
        
        for file_info in files:
            category = file_info.get("document_category", "general")
            categories[category] = categories.get(category, 0) + 1
            total_size += file_info.get("size", 0)
        
        return {
            "total_documents": len(files),
            "total_size_bytes": total_size,
            "categories": categories,
            "has_evidence": "evidence" in categories,
            "has_contracts": "employment_contract" in categories
        }

    def _calculate_expiry_time(self, expires_in_seconds: int) -> str:
        """Calculate expiry timestamp."""
        from datetime import datetime, timedelta
        expiry_time = datetime.utcnow() + timedelta(seconds=expires_in_seconds)
        return expiry_time.isoformat()

    async def _ingest_document_to_vector_db(
        self,
        file_content: bytes,
        filename: str,
        document_record: Optional[Document] = None,
        case_id: Optional[str] = None,
        document_type: str = "general",
        ai_metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Ingest document content into ChromaDB for vector search.
        
        Args:
            file_content: Raw file content
            filename: Original filename
            document_record: Database document record
            case_id: Case identifier
            document_type: Type of document
            ai_metadata: AI analysis metadata
            
        Returns:
            True if ingestion successful, False otherwise
        """
        try:
            # Extract text content from the document
            extracted_text = await self.document_processing_service.extract_content_from_bytes(
                file_content, filename
            )
            
            # Skip if no meaningful text was extracted
            if not extracted_text or len(extracted_text.strip()) < 10:
                logger.info(f"Skipping vector ingestion for {filename} - insufficient text content")
                return False
            
            # Prepare metadata for ChromaDB
            metadata = {
                "filename": filename,
                "case_id": case_id or "unknown",
                "document_type": document_type,
                "document_category": self._categorize_document(filename),
                "file_size": len(file_content),
                "content_length": len(extracted_text),
                "ingested_at": self._get_current_timestamp()
            }
            
            # Add database record info if available
            if document_record:
                metadata.update({
                    "db_id": document_record.id,
                    "storage_path": document_record.storage_path,
                    "client_name": document_record.client_name or "",
                    "claimant_name": document_record.claimant_name or ""
                })
            
            # Add AI metadata if available
            if ai_metadata:
                metadata.update({
                    "ai_summary": ai_metadata.get('summary', '')[:500],  # Truncate for storage
                    "ai_confidence": ai_metadata.get('confidence', 0),
                    "ai_suggested_name": ai_metadata.get('suggested_name', '')
                })
            
            # Create unique document ID for ChromaDB
            doc_id = f"doc_{document_record.id}" if document_record else f"file_{hash(filename + str(case_id))}"
            
            # Add to ChromaDB
            success = self.chroma_service.add_documents(
                documents=[extracted_text],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            if success:
                logger.info(f"Successfully ingested document to vector DB: {filename} (ID: {doc_id})")
                return True
            else:
                logger.error(f"Failed to ingest document to vector DB: {filename}")
                return False
                
        except Exception as e:
            logger.error(f"Error ingesting document {filename} to vector DB: {e}")
            return False

    async def _extract_chronology_events(
        self,
        file_content: bytes,
        document_record: Document,
        case_id: str,
        client_name: Optional[str] = None,
        claimant_name: Optional[str] = None,
        db: Session = None
    ) -> int:
        """
        Extract chronological events from document and save to database.
        
        Args:
            file_content: Raw file content
            document_record: Database document record
            case_id: Case identifier
            client_name: Client name for metadata
            claimant_name: Claimant name for metadata
            db: Database session
            
        Returns:
            Number of events extracted and saved
        """
        try:
            # Extract text content from the document
            extracted_text = await self.document_processing_service.extract_content_from_bytes(
                file_content, document_record.name
            )
            
            # Skip if no meaningful text was extracted
            if not extracted_text or len(extracted_text.strip()) < 10:
                logger.info(f"Skipping chronology extraction for {document_record.name} - insufficient text content")
                return 0
            
            # Prepare document metadata for chronology extraction
            document_metadata = {
                "filename": document_record.name,
                "case_id": case_id,
                "document_type": document_record.document_type,
                "document_category": document_record.document_category,
                "client_name": client_name,
                "claimant_name": claimant_name
            }
            
            # Extract and save chronology events
            events_count = await self.chronology_service.extract_and_save_events_from_document(
                document_text=extracted_text,
                document_metadata=document_metadata,
                document_id=document_record.id,
                db=db
            )
            
            return events_count
                
        except Exception as e:
            logger.error(f"Error extracting chronology events from {document_record.name}: {e}")
            return 0

    async def _remove_document_from_vector_db(
        self,
        storage_path: str,
        document_record: Optional[Document] = None
    ) -> bool:
        """
        Remove document from ChromaDB vector database.
        
        Args:
            storage_path: Storage path of the document
            document_record: Database document record
            
        Returns:
            True if deletion successful, False otherwise
        """
        try:
            # Determine document ID in ChromaDB
            if document_record:
                doc_id = f"doc_{document_record.id}"
            else:
                # Fallback to storage path hash
                doc_id = f"file_{hash(storage_path)}"
            
            # Remove from ChromaDB
            success = self.chroma_service.delete_documents(ids=[doc_id])
            
            if success:
                logger.info(f"Successfully removed document from vector DB: {doc_id}")
                return True
            else:
                logger.warning(f"Failed to remove document from vector DB: {doc_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error removing document from vector DB: {e}")
            return False

    def _get_current_timestamp(self) -> str:
        """Get current timestamp as ISO string."""
        from datetime import datetime
        return datetime.utcnow().isoformat()