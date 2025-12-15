from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from typing import Optional
import logging
from ..core.dependencies import get_document_service
from ..core.database import get_db
from ..services.document_service import DocumentService
from ..services.document_generator import document_generator_service
from ..services.court_bundle_service import get_court_bundle_service
from ..models.claim import Claim
from ..models.document import Document

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["documents"])

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    case_id: Optional[str] = Form(None),
    client_name: Optional[str] = Form(None),
    claimant_name: Optional[str] = Form(None),
    document_type: str = Form("general"),
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Upload a document to storage and save record to database
    """
    return await document_service.upload_document(
        file=file,
        case_id=case_id,
        client_name=client_name,
        claimant_name=claimant_name,
        document_type=document_type,
        db=db
    )

@router.get("/case/{case_id}")
async def get_case_documents(
    case_id: str,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Get all documents for a specific case from database
    """
    return await document_service.get_case_documents(case_id, db=db)

@router.get("/download/{storage_path:path}")
async def get_document_url(
    storage_path: str,
    expires_in: int = Query(60, description="URL expiration in minutes"),
    document_service: DocumentService = Depends(get_document_service)
):
    """
    Get a signed URL for document download
    """
    return await document_service.get_document_download_url(storage_path, expires_in)

@router.delete("/by-id/{document_id}")
async def delete_document_by_id(
    document_id: int,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Delete a document from storage and database by database ID
    """
    return await document_service.delete_document_by_id(document_id, db)

@router.delete("/{storage_path:path}")
async def delete_document(
    storage_path: str,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Delete a document from storage and database by storage path
    """
    return await document_service.delete_document(storage_path, db=db)

@router.post("/generate/response-form/{claim_id}")
async def generate_response_form(
    claim_id: int,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Generate ET3 Response Form for a specific claim
    """
    try:
        # Get claim from database
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        # Check if document generation is available
        if not document_generator_service.is_firebase_available():
            return {
                "status": "demo_mode",
                "message": "Document generation service in demo mode",
                "claim_info": {
                    "case_id": claim.case_id,
                    "client_name": claim.client_name,
                    "claimant_name": claim.claimant_name,
                    "form_fields": document_generator_service.get_et3_form_fields(claim)
                }
            }
        
        # Generate the response form
        storage_path = await document_generator_service.generate_response_form(claim)
        
        # Get download URL for the generated document
        download_url_result = await document_service.get_document_download_url(
            storage_path=storage_path,
            expires_in_minutes=120  # 2 hours
        )
        
        return {
            "status": "success",
            "message": "ET3 Response Form generated successfully",
            "storage_path": storage_path,
            "claim_id": claim_id,
            "download_url": download_url_result['download_url'],
            "expires_at": download_url_result['expires_at']
        }
        
    except Exception as e:
        logger.error(f"Failed to generate response form for claim {claim_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document generation failed: {str(e)}")

@router.post("/generate/grounds-of-resistance/{claim_id}")
async def generate_grounds_of_resistance(
    claim_id: int,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Generate Grounds of Resistance document for a specific claim
    """
    try:
        # Get claim from database
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")
        
        # Check if document generation is available
        if not document_generator_service.is_firebase_available():
            return {
                "status": "demo_mode",
                "message": "Document generation service in demo mode",
                "claim_info": {
                    "case_id": claim.case_id,
                    "client_name": claim.client_name,
                    "claimant_name": claim.claimant_name,
                    "content_preview": document_generator_service.get_grounds_of_resistance_content(claim)
                }
            }
        
        # Generate the grounds of resistance
        storage_path = await document_generator_service.generate_grounds_of_resistance(claim, db)
        
        # Get download URL for the generated document
        download_url_result = await document_service.get_document_download_url(
            storage_path=storage_path,
            expires_in_minutes=120  # 2 hours
        )
        
        return {
            "status": "success",
            "message": "Grounds of Resistance generated successfully",
            "storage_path": storage_path,
            "claim_id": claim_id,
            "download_url": download_url_result['download_url'],
            "expires_at": download_url_result['expires_at']
        }
        
    except Exception as e:
        logger.error(f"Failed to generate grounds of resistance for claim {claim_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document generation failed: {str(e)}")

@router.post("/generate/court-bundle/{claim_id}")
async def generate_court_bundle(
    claim_id: int,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Generate a court bundle PDF from all documents uploaded to a claim.
    This uses the actual uploaded documents and organizes them into a professional bundle.
    Documents must have bundle metadata (section, order, date, name).
    Use /auto-organize/{case_id} first if metadata is missing.
    """
    try:
        # Get the bundle service
        bundle_service = get_court_bundle_service(document_service.storage_service)
        
        # Progress tracking
        progress_updates = []
        def progress_callback(percentage: int):
            progress_updates.append(percentage)
            logger.info(f"Bundle generation progress: {percentage}%")
        
        # Generate the bundle
        result = await bundle_service.generate_bundle_for_claim(
            claim_id=claim_id,
            db=db,
            progress_callback=progress_callback
        )
        
        # Get download URL for the generated bundle
        download_url_result = await document_service.get_document_download_url(
            storage_path=result['storage_path'],
            expires_in_minutes=120  # 2 hours
        )
        
        return {
            "status": "success",
            **result,
            "download_url": download_url_result['download_url'],
            "expires_at": download_url_result['expires_at']
        }
        
    except Exception as e:
        logger.error(f"Failed to generate court bundle for claim {claim_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Court bundle generation failed: {str(e)}"
        )

@router.get("/generation/status")
async def get_generation_status():
    """
    Get the status of document generation services
    """
    return {
        "pdf_processing_available": document_generator_service.is_pdf_processing_available(),
        "firebase_available": document_generator_service.is_firebase_available(),
        "service_status": "ready" if (
            document_generator_service.is_pdf_processing_available() and 
            document_generator_service.is_firebase_available()
        ) else "limited"
    }

@router.get("/health")
async def documents_health_check(
    document_service: DocumentService = Depends(get_document_service)
):
    """
    Check the health of document storage system
    """
    return await document_service.get_service_health()
@router.post("/auto-organize/{case_id}")
async def auto_organize_documents(
    case_id: str,
    document_service: DocumentService = Depends(get_document_service),
    db: Session = Depends(get_db)
):
    """
    Automatically organize documents for bundle generation.
    Uses AI metadata to assign sections, dates, and names.
    """
    try:
        bundle_service = get_court_bundle_service(document_service.storage_service)
        result = await bundle_service.auto_organize_documents(case_id, db)
        return result
    except Exception as e:
        logger.error(f"Failed to auto-organize documents for case {case_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Auto-organization failed: {str(e)}")

@router.put("/bundle-metadata/{document_id}")
async def update_bundle_metadata(
    document_id: int,
    bundle_section: Optional[str] = None,
    bundle_order: Optional[int] = None,
    bundle_date: Optional[str] = None,
    bundle_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Update bundle metadata for a specific document.
    """
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        if bundle_section is not None:
            document.bundle_section = bundle_section
        if bundle_order is not None:
            document.bundle_order = bundle_order
        if bundle_date is not None:
            document.bundle_date = bundle_date
        if bundle_name is not None:
            document.bundle_name = bundle_name
        
        db.commit()
        db.refresh(document)
        
        return {
            "success": True,
            "message": "Bundle metadata updated",
            "document": document.to_dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update bundle metadata for document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Update failed: {str(e)}")
