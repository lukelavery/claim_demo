"""
Court Bundle Service

Adapts the bundle_generation_service to work with documents stored in the database
and cloud storage (Firebase/S3). This service fetches documents for a claim, organizes
them, and generates a court bundle PDF.
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.claim import Claim
from app.services.bundle_generation_service import (
    BundleGenerationService,
    BundleSection,
    BundleEntry,
    ValidationError,
    BundleError
)
from app.interfaces.storage_service import IStorageService

logger = logging.getLogger(__name__)


class CourtBundleService:
    """
    Service for generating court bundles from documents uploaded to claims.
    
    This service bridges the gap between your FastAPI app's document storage
    and the bundle_generation_service's file-based approach.
    """
    
    def __init__(self, storage_service: IStorageService):
        """
        Initialize the court bundle service.
        
        Args:
            storage_service: Storage service for downloading documents
        """
        self.storage_service = storage_service
    
    async def generate_bundle_for_claim(
        self,
        claim_id: int,
        db: Session,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Generate a court bundle for a specific claim.
        
        Args:
            claim_id: Database ID of the claim
            db: Database session
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary with bundle generation results and storage path
        """
        try:
            # Step 1: Fetch claim and documents
            if progress_callback:
                progress_callback(5)
            
            claim = db.query(Claim).filter(Claim.id == claim_id).first()
            if not claim:
                raise ValidationError(f"Claim with ID {claim_id} not found")
            
            documents = db.query(Document).filter(
                Document.case_id == claim.case_id
            ).order_by(
                Document.bundle_section,
                Document.bundle_order,
                Document.bundle_date
            ).all()
            
            if not documents:
                raise ValidationError(f"No documents found for claim {claim_id}")
            
            logger.info(f"Found {len(documents)} documents for claim {claim_id}")
            
            # Step 2: Validate documents have bundle metadata
            self._validate_bundle_metadata(documents)
            
            if progress_callback:
                progress_callback(10)
            
            # Step 3: Create temporary directory structure
            with tempfile.TemporaryDirectory() as temp_dir:
                bundle_input_path = await self._prepare_bundle_directory(
                    documents,
                    temp_dir,
                    progress_callback
                )
                
                if progress_callback:
                    progress_callback(40)
                
                # Step 4: Generate bundle using bundle_generation_service
                output_filename = f"{claim.case_id}_Bundle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                output_path = os.path.join(temp_dir, output_filename)
                
                # Create bundle generator
                def bundle_progress(percentage: int):
                    # Map 40-90% of overall progress to bundle generation
                    if progress_callback:
                        overall_progress = 40 + int((percentage / 100) * 50)
                        progress_callback(overall_progress)
                
                bundle_service = BundleGenerationService(bundle_input_path)
                bundle_service.generate_bundle(output_path, bundle_progress)
                
                if progress_callback:
                    progress_callback(90)
                
                # Step 5: Upload generated bundle back to storage
                storage_path = await self._upload_bundle_to_storage(
                    output_path,
                    claim.case_id,
                    output_filename
                )
                
                if progress_callback:
                    progress_callback(100)
                
                return {
                    "success": True,
                    "message": "Court bundle generated successfully",
                    "claim_id": claim_id,
                    "case_id": claim.case_id,
                    "storage_path": storage_path,
                    "filename": output_filename,
                    "documents_included": len(documents)
                }
        
        except (ValidationError, BundleError) as e:
            logger.error(f"Bundle generation validation error for claim {claim_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to generate bundle for claim {claim_id}: {e}")
            raise BundleError(f"Bundle generation failed: {str(e)}")
    
    def _validate_bundle_metadata(self, documents: List[Document]):
        """
        Validate that documents have required bundle metadata.
        
        Args:
            documents: List of documents to validate
            
        Raises:
            ValidationError: If required metadata is missing
        """
        missing_metadata = []
        
        for doc in documents:
            issues = []
            
            if not doc.bundle_section:
                issues.append("bundle_section")
            if doc.bundle_order is None:
                issues.append("bundle_order")
            if not doc.bundle_date:
                issues.append("bundle_date")
            if not doc.bundle_name:
                issues.append("bundle_name")
            
            if issues:
                missing_metadata.append({
                    "document_id": doc.id,
                    "filename": doc.name,
                    "missing": issues
                })
        
        if missing_metadata:
            error_msg = "Documents missing bundle metadata:\n"
            for item in missing_metadata[:5]:  # Show first 5
                error_msg += f"  - {item['filename']}: missing {', '.join(item['missing'])}\n"
            
            if len(missing_metadata) > 5:
                error_msg += f"  ... and {len(missing_metadata) - 5} more"
            
            raise ValidationError(error_msg)
    
    async def _prepare_bundle_directory(
        self,
        documents: List[Document],
        temp_dir: str,
        progress_callback: Optional[callable] = None
    ) -> str:
        """
        Download documents and organize them into the bundle directory structure.
        
        Args:
            documents: List of documents to include
            temp_dir: Temporary directory path
            progress_callback: Optional progress callback
            
        Returns:
            Path to the prepared bundle directory
        """
        bundle_path = os.path.join(temp_dir, "bundle")
        os.makedirs(bundle_path, exist_ok=True)
        
        # Group documents by section
        sections = {}
        for doc in documents:
            if doc.bundle_section not in sections:
                sections[doc.bundle_section] = []
            sections[doc.bundle_section].append(doc)
        
        # Download documents for each section
        total_docs = len(documents)
        downloaded = 0
        
        for section_letter, section_docs in sorted(sections.items()):
            # Create section directory
            # Format: "A. Court Documents" or "B. Evidence"
            section_name = self._get_section_name(section_letter)
            section_dir = os.path.join(bundle_path, f"{section_letter}. {section_name}")
            os.makedirs(section_dir, exist_ok=True)
            
            # Download each document in the section
            for doc in sorted(section_docs, key=lambda d: (d.bundle_order or 0)):
                try:
                    # Download document from storage
                    file_content = await self._download_document(doc.storage_path)
                    
                    # Create filename in required format: "YYYY.MM.DD - Document Name.pdf"
                    bundle_filename = f"{doc.bundle_date} - {doc.bundle_name}.pdf"
                    file_path = os.path.join(section_dir, bundle_filename)
                    
                    # Save to temporary directory
                    with open(file_path, 'wb') as f:
                        f.write(file_content)
                    
                    downloaded += 1
                    
                    # Update progress (10-40% range)
                    if progress_callback:
                        progress = 10 + int((downloaded / total_docs) * 30)
                        progress_callback(progress)
                    
                    logger.info(f"Downloaded document: {doc.name} -> {bundle_filename}")
                
                except Exception as e:
                    logger.error(f"Failed to download document {doc.id}: {e}")
                    raise BundleError(f"Failed to download document '{doc.name}': {str(e)}")
        
        return bundle_path
    
    def _get_section_name(self, section_letter: str) -> str:
        """
        Get the section name based on the section letter.
        
        Args:
            section_letter: Section letter (A, B, C, etc.)
            
        Returns:
            Human-readable section name
        """
        section_names = {
            'A': 'Court Documents',
            'B': 'Contracts and Policies',
            'C': 'Correspondence',
            'D': 'Evidence',
            'E': 'Witness Statements',
            'F': 'Expert Reports',
            'G': 'Other Documents'
        }
        
        return section_names.get(section_letter, f'Section {section_letter}')
    
    async def _download_document(self, storage_path: str) -> bytes:
        """
        Download a document from storage.
        
        Args:
            storage_path: Path to document in storage
            
        Returns:
            Document content as bytes
        """
        # Get signed URL for download
        url_result = await self.storage_service.get_signed_url(storage_path)
        
        # Download the file
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get(url_result)
            response.raise_for_status()
            return response.content
    
    async def _upload_bundle_to_storage(
        self,
        bundle_path: str,
        case_id: str,
        filename: str
    ) -> str:
        """
        Upload the generated bundle to storage.
        
        Args:
            bundle_path: Path to the generated bundle PDF
            case_id: Case ID for organization
            filename: Filename for the bundle
            
        Returns:
            Storage path of the uploaded bundle
        """
        # Read the bundle file
        with open(bundle_path, 'rb') as f:
            bundle_content = f.read()
        
        # Upload to storage
        upload_result = await self.storage_service.upload_file(
            file_content=bundle_content,
            filename=filename,
            case_id=case_id,
            content_type='application/pdf',
            metadata={
                'document_type': 'court_bundle',
                'generated_at': datetime.utcnow().isoformat()
            }
        )
        
        logger.info(f"Uploaded bundle to storage: {upload_result.storage_path}")
        return upload_result.storage_path
    
    async def auto_organize_documents(
        self,
        case_id: str,
        db: Session
    ) -> Dict[str, Any]:
        """
        Automatically organize documents for a case into bundle sections.
        Uses AI-suggested metadata and document categories.
        
        Args:
            case_id: Case ID
            db: Database session
            
        Returns:
            Dictionary with organization results
        """
        documents = db.query(Document).filter(Document.case_id == case_id).all()
        
        if not documents:
            return {
                "success": False,
                "message": "No documents found for case"
            }
        
        organized_count = 0
        
        for idx, doc in enumerate(documents):
            # Skip if already organized
            if doc.bundle_section and doc.bundle_order is not None:
                continue
            
            # Auto-assign section based on document category
            section = self._auto_assign_section(doc)
            
            # Auto-assign order (within section)
            order = idx + 1
            
            # Auto-assign date (use AI extracted date or created date)
            date_str = self._auto_assign_date(doc)
            
            # Auto-assign name (use AI suggested name or original name)
            name = doc.ai_suggested_name or self._clean_filename(doc.name)
            
            # Update document
            doc.bundle_section = section
            doc.bundle_order = order
            doc.bundle_date = date_str
            doc.bundle_name = name
            
            organized_count += 1
        
        db.commit()
        
        return {
            "success": True,
            "message": f"Auto-organized {organized_count} documents",
            "organized_count": organized_count,
            "total_documents": len(documents)
        }
    
    def _auto_assign_section(self, doc: Document) -> str:
        """Auto-assign bundle section based on document category."""
        category_to_section = {
            'court_documents': 'A',
            'contracts_policies': 'B',
            'correspondence': 'C',
            'general_documents': 'D'
        }
        
        return category_to_section.get(doc.document_category, 'D')
    
    def _auto_assign_date(self, doc: Document) -> str:
        """Auto-assign bundle date from AI extracted date or created date."""
        if doc.ai_extracted_date:
            # Try to parse and format
            try:
                # Handle various date formats
                date_obj = self._parse_date(doc.ai_extracted_date)
                return date_obj.strftime('%Y.%m.%d')
            except:
                pass
        
        # Fallback to created date
        if doc.created_at:
            return doc.created_at.strftime('%Y.%m.%d')
        
        # Ultimate fallback
        return datetime.now().strftime('%Y.%m.%d')
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse various date formats."""
        formats = [
            '%Y-%m-%d',
            '%Y.%m.%d',
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%B %d, %Y',
            '%d %B %Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except:
                continue
        
        raise ValueError(f"Could not parse date: {date_str}")
    
    def _clean_filename(self, filename: str) -> str:
        """Clean filename for bundle display."""
        # Remove extension
        name = os.path.splitext(filename)[0]
        
        # Remove common prefixes/suffixes
        name = name.replace('_', ' ').replace('-', ' ')
        
        # Capitalize properly
        name = ' '.join(word.capitalize() for word in name.split())
        
        return name


# Singleton instance getter
_court_bundle_service = None


def get_court_bundle_service(storage_service: IStorageService) -> CourtBundleService:
    """Get or create the court bundle service singleton."""
    global _court_bundle_service
    if _court_bundle_service is None:
        _court_bundle_service = CourtBundleService(storage_service)
    return _court_bundle_service
