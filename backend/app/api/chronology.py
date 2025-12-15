"""
Chronology API endpoints for generating case timelines from documents.
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
import logging

from ..services.chronology_service import ChronologyExtractionService, ChronologyEvent
from ..models.chronology_event import ChronologyEvent as ChronologyEventModel
from ..core.database import get_db

router = APIRouter(prefix="/api/v1/chronology", tags=["chronology"])
logger = logging.getLogger(__name__)


@router.get("/case/{case_id}")
async def get_case_chronology(
    case_id: str,
    min_importance: int = Query(1, ge=1, le=5, description="Minimum importance level (1-5)"),
    limit: int = Query(50, le=100, description="Maximum number of events to return"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get chronological timeline for a case from database.
    
    Events are pre-extracted during document upload and stored in the database
    for fast retrieval without needing to re-process documents.
    
    Args:
        case_id: The case identifier
        min_importance: Filter events by minimum importance (1-5 scale)
        limit: Maximum number of events to return
        db: Database session
        
    Returns:
        Dictionary containing timeline events and statistics
    """
    try:
        # Query all events for the case
        all_events_query = db.query(ChronologyEventModel).filter(
            ChronologyEventModel.case_id == case_id
        )
        all_events = all_events_query.all()
        
        # Filter by importance
        filtered_events_query = all_events_query.filter(
            ChronologyEventModel.importance >= min_importance
        )
        
        # Order by date (ascending - oldest first)
        filtered_events_query = filtered_events_query.order_by(
            asc(ChronologyEventModel.event_date)
        )
        
        # Apply limit
        limited_events = filtered_events_query.limit(limit).all()
        
        # Calculate statistics
        stats = _calculate_chronology_stats_from_db(all_events, limited_events)
        
        # Convert events to dict format for response
        timeline_events = [event.to_dict() for event in limited_events]
        
        logger.info(f"Retrieved chronology for case {case_id}: {len(limited_events)} events")
        
        return {
            "case_id": case_id,
            "total_events_found": len(all_events),
            "filtered_events": filtered_events_query.count(),
            "returned_events": len(limited_events),
            "min_importance_filter": min_importance,
            "statistics": stats,
            "timeline": timeline_events
        }
        
    except Exception as e:
        logger.error(f"Error retrieving chronology for case {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve chronology: {str(e)}")


@router.get("/case/{case_id}/summary")
async def get_chronology_summary(
    case_id: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get a high-level summary of the case chronology from database.
    
    Returns key events and timeline overview without full details.
    """
    try:
        # Query all events for the case
        events = db.query(ChronologyEventModel).filter(
            ChronologyEventModel.case_id == case_id
        ).order_by(asc(ChronologyEventModel.event_date)).all()
        
        if not events:
            return {
                "case_id": case_id,
                "summary": "No chronological events found in case documents",
                "key_events": [],
                "timeline_span": None,
                "event_types": {}
            }
        
        # Get only high-importance events for summary
        key_events = [event for event in events if event.importance >= 4][:10]
        
        # Calculate timeline span
        timeline_span = None
        if events:
            try:
                start_date = events[0].event_date
                end_date = events[-1].event_date
                timeline_span = {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "duration_days": (end_date - start_date).days
                }
            except Exception:
                timeline_span = None
        
        # Event type distribution
        event_types = {}
        for event in events:
            event_types[event.event_type] = event_types.get(event.event_type, 0) + 1
        
        return {
            "case_id": case_id,
            "summary": f"Found {len(events)} chronological events spanning from {timeline_span['start_date'] if timeline_span else 'unknown'} to {timeline_span['end_date'] if timeline_span else 'unknown'}",
            "key_events": [
                {
                    "date": event.event_date.isoformat(),
                    "title": event.title,
                    "event_type": event.event_type,
                    "importance": event.importance
                }
                for event in key_events
            ],
            "timeline_span": timeline_span,
            "event_types": event_types,
            "total_events": len(events)
        }
        
    except Exception as e:
        logger.error(f"Error retrieving chronology summary for case {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve summary: {str(e)}")


@router.get("/event-types")
async def get_supported_event_types() -> Dict[str, Any]:
    """
    Get list of supported event types and their descriptions.
    
    Returns information about what types of events the system can identify.
    """
    event_type_descriptions = {
        "employment_start": {
            "description": "Employment commencement dates",
            "examples": ["Started work", "Hired", "Employment began"],
            "importance_range": "2-3"
        },
        "incident": {
            "description": "Workplace incidents and conflicts",
            "examples": ["Harassment", "Discrimination", "Bullying", "Arguments"],
            "importance_range": "3-5"
        },
        "complaint": {
            "description": "Formal complaints and grievances",
            "examples": ["Grievance raised", "Complaint filed", "Concern reported"],
            "importance_range": "3-4"
        },
        "meeting": {
            "description": "Meetings and discussions",
            "examples": ["Meeting", "Discussion", "Conference", "Review"],
            "importance_range": "1-3"
        },
        "disciplinary": {
            "description": "Disciplinary actions and processes",
            "examples": ["Warning", "Suspension", "Investigation", "Disciplinary"],
            "importance_range": "3-4"
        },
        "dismissal": {
            "description": "Employment termination",
            "examples": ["Dismissed", "Terminated", "Fired", "Resignation"],
            "importance_range": "4-5"
        },
        "legal_action": {
            "description": "Legal proceedings and actions",
            "examples": ["Claim filed", "Tribunal", "Legal advice", "Solicitor"],
            "importance_range": "4-5"
        },
        "settlement": {
            "description": "Settlement discussions and offers",
            "examples": ["Settlement offer", "Negotiation", "Mediation"],
            "importance_range": "4-5"
        },
        "general": {
            "description": "Other significant events",
            "examples": ["Various workplace events"],
            "importance_range": "1-3"
        }
    }
    
    return {
        "supported_event_types": event_type_descriptions,
        "importance_scale": {
            "5": "Critical events (dismissal, legal action, settlement)",
            "4": "Major events (incidents, disciplinary actions)",
            "3": "Significant events (complaints, employment changes)",
            "2": "Minor events (routine meetings, general activities)",
            "1": "Informational events (background information)"
        },
        "extraction_methods": [
            "Pattern matching for dates and events",
            "Keyword-based event classification",
            "Context analysis for importance scoring",
            "Participant and location extraction"
        ]
    }


def _calculate_chronology_stats_from_db(
    all_events: List[ChronologyEventModel], 
    filtered_events: List[ChronologyEventModel]
) -> Dict[str, Any]:
    """Calculate statistics about the chronology from database models."""
    if not all_events:
        return {"message": "No events found"}
    
    # Event type distribution
    event_types = {}
    for event in all_events:
        event_types[event.event_type] = event_types.get(event.event_type, 0) + 1
    
    # Importance distribution
    importance_dist = {}
    for event in all_events:
        importance_dist[event.importance] = importance_dist.get(event.importance, 0) + 1
    
    # Source document distribution
    source_docs = set()
    for event in all_events:
        if event.source_document:
            source_docs.add(event.source_document)
    
    # Confidence statistics
    confidences = [event.confidence for event in all_events if event.confidence is not None]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
    
    # Date range
    date_range = None
    if all_events:
        try:
            dates = [event.event_date for event in all_events if event.event_date]
            if dates:
                sorted_dates = sorted(dates)
                date_range = {
                    "earliest": sorted_dates[0].isoformat(),
                    "latest": sorted_dates[-1].isoformat()
                }
        except Exception:
            pass
    
    return {
        "total_events": len(all_events),
        "filtered_events": len(filtered_events),
        "event_types": event_types,
        "importance_distribution": importance_dist,
        "source_documents": len(source_docs),
        "average_confidence": round(avg_confidence, 2),
        "date_range": date_range
    }