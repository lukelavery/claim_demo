"""
Claims API Routes

This module provides API endpoints for managing employment tribunal claims.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
from datetime import datetime

from app.core.database import get_db
from app.models.claim import Claim
from app.schemas.claim import ClaimCreate, ClaimResponse, ClaimUpdate, ClaimListResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/claims", tags=["claims"])

@router.post("/", response_model=ClaimResponse)
async def create_claim(
    claim_data: ClaimCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new employment tribunal claim.
    
    Args:
        claim_data: The claim data to create
        db: Database session
        
    Returns:
        The created claim
    """
    try:
        # Check if case_id already exists
        existing_claim = db.query(Claim).filter(Claim.case_id == claim_data.case_id).first()
        if existing_claim:
            raise HTTPException(
                status_code=400,
                detail=f"Claim with case_id '{claim_data.case_id}' already exists"
            )
        
        # Create new claim
        db_claim = Claim(
            case_id=claim_data.case_id,
            client_name=claim_data.client_name,
            claimant_name=claim_data.claimant_name,
            case_type=claim_data.case_type,
            case_summary=claim_data.case_summary,
            settlement_estimate=claim_data.settlement_estimate,
            tribunal_office=claim_data.tribunal_office,
            case_number=claim_data.case_number,
            date_received=claim_data.date_received,
            ai_confidence=claim_data.ai_confidence,
            ai_confidence_display=claim_data.ai_confidence_display,
            documents_count=claim_data.documents_count,
            documents_analyzed=claim_data.documents_analyzed,
            status=claim_data.status,
            key_facts=claim_data.key_facts,
            relevant_laws=claim_data.relevant_laws,
        )
        
        db.add(db_claim)
        db.commit()
        db.refresh(db_claim)
        
        logger.info(f"Created new claim with case_id: {claim_data.case_id}")
        return db_claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create claim: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create claim: {str(e)}"
        )

@router.get("/", response_model=ClaimListResponse)
async def get_claims(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    Get a paginated list of all claims.
    
    Args:
        page: Page number (starts from 1)
        per_page: Number of items per page
        db: Database session
        
    Returns:
        Paginated list of claims
    """
    try:
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Get total count
        total = db.query(Claim).count()
        
        # Get claims with pagination, ordered by created_at desc
        claims = db.query(Claim)\
            .order_by(Claim.created_at.desc())\
            .offset(offset)\
            .limit(per_page)\
            .all()
        
        return ClaimListResponse(
            claims=claims,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        logger.error(f"Failed to retrieve claims: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve claims: {str(e)}"
        )

@router.get("/{claim_id}", response_model=ClaimResponse)
async def get_claim(
    claim_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific claim by ID.
    
    Args:
        claim_id: The claim ID
        db: Database session
        
    Returns:
        The claim details
    """
    try:
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            raise HTTPException(
                status_code=404,
                detail=f"Claim with ID {claim_id} not found"
            )
        
        return claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve claim {claim_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve claim: {str(e)}"
        )

@router.get("/case/{case_id}", response_model=ClaimResponse)
async def get_claim_by_case_id(
    case_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific claim by case ID.
    
    Args:
        case_id: The case ID
        db: Database session
        
    Returns:
        The claim details
    """
    try:
        claim = db.query(Claim).filter(Claim.case_id == case_id).first()
        if not claim:
            raise HTTPException(
                status_code=404,
                detail=f"Claim with case_id '{case_id}' not found"
            )
        
        return claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve claim with case_id {case_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve claim: {str(e)}"
        )

@router.put("/{claim_id}", response_model=ClaimResponse)
async def update_claim(
    claim_id: int,
    claim_update: ClaimUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing claim.
    
    Args:
        claim_id: The claim ID
        claim_update: The updated claim data
        db: Database session
        
    Returns:
        The updated claim
    """
    try:
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            raise HTTPException(
                status_code=404,
                detail=f"Claim with ID {claim_id} not found"
            )
        
        # Update only provided fields
        update_data = claim_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(claim, field, value)
        
        claim.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(claim)
        
        logger.info(f"Updated claim {claim_id}")
        return claim
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update claim {claim_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update claim: {str(e)}"
        )

@router.delete("/{claim_id}")
async def delete_claim(
    claim_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a claim.
    
    Args:
        claim_id: The claim ID
        db: Database session
        
    Returns:
        Success message
    """
    try:
        claim = db.query(Claim).filter(Claim.id == claim_id).first()
        if not claim:
            raise HTTPException(
                status_code=404,
                detail=f"Claim with ID {claim_id} not found"
            )
        
        db.delete(claim)
        db.commit()
        
        logger.info(f"Deleted claim {claim_id}")
        return {"message": f"Claim {claim_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete claim {claim_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete claim: {str(e)}"
        )