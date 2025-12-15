"""
AI Analysis API Routes

This module provides API endpoints for AI-powered document analysis.
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
import logging

from app.interfaces.analysis_service import IAnalysisService, AIAnalysisException
from app.core.dependencies import get_analysis_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

@router.post("/analyze/{case_id}")
async def analyze_case_documents(
    case_id: str,
    document_paths: Optional[List[str]] = None,
    analysis_service: IAnalysisService = Depends(get_analysis_service)
):
    """
    Analyze all documents for a case and extract relevant information.
    
    Args:
        case_id: The case identifier
        document_paths: Optional list of specific document paths to analyze
        
    Returns:
        Analysis results with extracted case information
    """
    try:
        logger.info(f"Starting AI analysis for case {case_id}")
        
        analysis_result = await analysis_service.analyze_case_documents(
            case_id=case_id,
            document_paths=document_paths
        )
        
        # Convert to API response format
        response = {
            "success": True,
            "message": "Analysis completed successfully",
            "data": {
                "case_id": analysis_result.case_id,
                "client_name": {
                    "text": analysis_result.client_name.text if analysis_result.client_name else "",
                    "confidence": analysis_result.client_name.confidence if analysis_result.client_name else 0.0
                } if analysis_result.client_name else None,
                "claimant_name": {
                    "text": analysis_result.claimant_name.text if analysis_result.claimant_name else "",
                    "confidence": analysis_result.claimant_name.confidence if analysis_result.claimant_name else 0.0
                } if analysis_result.claimant_name else None,
                "case_type": analysis_result.case_type.value if analysis_result.case_type else "general",
                "case_summary": analysis_result.case_summary or "",
                "settlement_estimate": analysis_result.settlement_estimate or "",
                "tribunal_office": {
                    "text": analysis_result.tribunal_office.text if analysis_result.tribunal_office else "",
                    "confidence": analysis_result.tribunal_office.confidence if analysis_result.tribunal_office else 0.0
                } if analysis_result.tribunal_office else None,
                "case_number": {
                    "text": analysis_result.case_number.text if analysis_result.case_number else "",
                    "confidence": analysis_result.case_number.confidence if analysis_result.case_number else 0.0
                } if analysis_result.case_number else None,
                "date_received": {
                    "text": analysis_result.date_received.text if analysis_result.date_received else "",
                    "confidence": analysis_result.date_received.confidence if analysis_result.date_received else 0.0
                } if analysis_result.date_received else None,
                "key_facts": analysis_result.key_facts or [],
                "relevant_laws": analysis_result.relevant_laws or [],
                "documents_analyzed": analysis_result.documents_analyzed or [],
                "overall_confidence": analysis_result.overall_confidence,
                "analysis_timestamp": analysis_result.analysis_timestamp
            }
        }
        
        logger.info(f"Analysis completed for case {case_id} with confidence {analysis_result.overall_confidence}")
        return response
        
    except AIAnalysisException as e:
        logger.error(f"AI analysis failed for case {case_id}: {e}")
        raise HTTPException(
            status_code=422,
            detail=f"AI analysis failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error during analysis for case {case_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during analysis"
        )

@router.post("/analyze-document/{case_id}")
async def analyze_single_document(
    case_id: str,
    document_path: str,
    analysis_service: IAnalysisService = Depends(get_analysis_service)
):
    """
    Analyze a single document and extract information.
    
    Args:
        case_id: The case identifier
        document_path: Path to the document to analyze
        
    Returns:
        Analysis results for the single document
    """
    try:
        logger.info(f"Starting single document analysis: {document_path} for case {case_id}")
        
        result = await analysis_service.analyze_single_document(
            document_path=document_path,
            case_id=case_id
        )
        
        return {
            "success": True,
            "message": "Document analysis completed successfully",
            "data": result
        }
        
    except AIAnalysisException as e:
        logger.error(f"Document analysis failed: {e}")
        raise HTTPException(
            status_code=422,
            detail=f"Document analysis failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error during document analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during document analysis"
        )

@router.get("/health")
async def analysis_health_check(
    analysis_service: IAnalysisService = Depends(get_analysis_service)
):
    """
    Check the health status of the AI analysis service.
    
    Returns:
        Health status information
    """
    try:
        health_status = await analysis_service.health_check()
        
        return {
            "success": True,
            "message": "Analysis service health check completed",
            "data": health_status
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "success": False,
            "message": f"Health check failed: {str(e)}",
            "data": {
                "service": "analysis",
                "status": "unhealthy",
                "error": str(e)
            }
        }