"""
Chronology Extraction Service

This service extracts chronological events from case documents using AI analysis
to build a timeline of significant events in employment tribunal cases.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, date
import json
import re
from dataclasses import dataclass
from sqlalchemy.orm import Session

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

from .chroma_service import get_chroma_service
from app.models.chronology_event import ChronologyEvent as ChronologyEventModel
from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class ChronologyEvent:
    """Represents a single chronological event in a case."""
    date: str  # ISO date string
    event_type: str  # e.g., "incident", "meeting", "dismissal", "claim_filed"
    title: str  # Brief title of the event
    description: str  # Detailed description
    importance: int  # 1-5 scale (5 = critical, 1 = minor)
    source_document: str  # Document ID/filename that mentioned this event
    confidence: float  # 0-1 confidence in the extraction
    participants: List[str]  # People involved
    location: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API response."""
        return {
            "date": self.date,
            "event_type": self.event_type,
            "title": self.title,
            "description": self.description,
            "importance": self.importance,
            "source_document": self.source_document,
            "confidence": self.confidence,
            "participants": self.participants,
            "location": self.location
        }


class ChronologyExtractionService:
    """
    Service for extracting chronological events from case documents.
    Uses AI to identify dates, events, and their significance.
    """
    
    def __init__(self):
        """Initialize the chronology extraction service."""
        self.chroma_service = get_chroma_service()
        self.client = None
        self.model = "gpt-4o-mini"  # Cost-effective model
        
        # Initialize OpenAI client if API key is available
        api_key = settings.OPENAI_API_KEY
        if api_key and AsyncOpenAI:
            try:
                self.client = AsyncOpenAI(api_key=api_key)
                logger.info("OpenAI client initialized for chronology extraction")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client for chronology: {e}")
        else:
            logger.warning("OpenAI API key not found - chronology extraction will be limited")
    
    async def extract_chronology_from_case(self, case_id: str) -> List[ChronologyEvent]:
        """
        Extract chronological events from all documents in a case.
        
        Args:
            case_id: The case identifier
            
        Returns:
            List of ChronologyEvent objects sorted by date
        """
        try:
            # Get all documents for the case from ChromaDB
            # First try with where filter, then fallback to general search
            case_documents = self.chroma_service.search_documents(
                query=case_id,  # Use case_id as search term
                n_results=50,  # Get more documents for comprehensive analysis
                where={"case_id": case_id}
            )
            
            # If no results with where filter, try without it
            if not case_documents["documents"]:
                case_documents = self.chroma_service.search_documents(
                    query=case_id,
                    n_results=50
                )
            
            if not case_documents["documents"]:
                logger.info(f"No documents found for case {case_id}")
                return []
            
            logger.info(f"Found {len(case_documents['documents'])} documents for case {case_id}")
            
            all_events = []
            
            # Extract events from each document
            for i, document_text in enumerate(case_documents["documents"]):
                metadata = case_documents["metadatas"][i]
                document_id = case_documents["ids"][i]
                
                events = await self._extract_events_from_document(
                    document_text=document_text,
                    document_metadata=metadata,
                    document_id=document_id
                )
                
                all_events.extend(events)
            
            # Deduplicate and merge similar events
            merged_events = self._merge_similar_events(all_events)
            
            # Sort by date
            sorted_events = sorted(
                merged_events,
                key=lambda x: self._parse_date(x.date) if x.date else datetime.min
            )
            
            logger.info(f"Extracted {len(sorted_events)} chronological events for case {case_id}")
            return sorted_events
            
        except Exception as e:
            logger.error(f"Error extracting chronology for case {case_id}: {e}")
            return []
    
    async def _extract_events_from_document(
        self,
        document_text: str,
        document_metadata: Dict[str, Any],
        document_id: str
    ) -> List[ChronologyEvent]:
        """
        Extract chronological events from a single document using AI.
        
        Args:
            document_text: The document content
            document_metadata: Document metadata
            document_id: Document identifier
            
        Returns:
            List of extracted events
        """
        try:
            # Check if OpenAI client is available
            if not self.client:
                logger.warning(f"OpenAI client not available - skipping chronology extraction for document {document_id}")
                return []
            
            # Use AI to extract chronological events
            extraction_prompt = self._build_extraction_prompt(document_text, document_metadata)
            
            # Call OpenAI API for event extraction
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert legal AI assistant specializing in UK Employment Tribunal cases. 
Your task is to extract chronological events from legal documents with high accuracy.
Focus on extracting actual events, dates, and facts - NOT form instructions, templates, or navigation text.
Ignore any text that appears to be form fields, questions, or document structure (like "Go to section X").
Only extract genuine events that occurred in the case timeline."""
                    },
                    {
                        "role": "user",
                        "content": extraction_prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistent extraction
                max_tokens=2000
            )
            
            # Parse the AI response
            ai_response = response.choices[0].message.content
            events = self._parse_chronology_response(ai_response, document_metadata, document_id)
            
            logger.info(f"Extracted {len(events)} events from document {document_id} using AI")
            return events
            
        except Exception as e:
            logger.error(f"Error extracting events from document {document_id}: {e}")
            return []
    
    def _build_extraction_prompt(self, document_text: str, document_metadata: Dict[str, Any]) -> str:
        """Build AI prompt for event extraction."""
        # Truncate document text to fit within token limits (roughly 6000 characters = ~1500 tokens)
        max_content_length = 6000
        truncated_text = document_text[:max_content_length]
        if len(document_text) > max_content_length:
            truncated_text += "\n\n[Document truncated for analysis...]"
        
        return f"""Extract chronological events from this employment tribunal document.

Document Type: {document_metadata.get('document_type', 'unknown')}
Case ID: {document_metadata.get('case_id', 'unknown')}
Filename: {document_metadata.get('filename', 'unknown')}

Document Content:
{truncated_text}

IMPORTANT INSTRUCTIONS:
- Extract ONLY genuine events that occurred in the case timeline
- IGNORE form fields, templates, instructions, and navigation text (e.g., "Go to section X", "Yes/No", question marks)
- IGNORE document structure elements and formatting instructions
- Focus on actual incidents, meetings, communications, and actions that happened
- Each event must have a clear, specific date (not just year ranges)
- Provide professional, clear titles - not form text or questions

Please identify all significant dates and events mentioned in this document.

Return a JSON array with this EXACT structure:
[
  {{
    "date": "YYYY-MM-DD",
    "event_type": "incident|complaint|dismissal|legal_action|meeting|employment_start|disciplinary|settlement|general",
    "title": "Clear, professional title describing the event",
    "description": "Detailed description of what happened (not form text or instructions)",
    "importance": 1-5,
    "participants": ["Person 1", "Person 2"],
    "location": "Location if mentioned or null"
  }}
]

Event Type Guidelines:
- "incident": Harassment, discrimination, workplace conflicts, confrontations
- "complaint": Grievances, formal complaints, concerns raised
- "dismissal": Termination, redundancy, resignation
- "legal_action": Tribunal claims filed, legal consultations, court proceedings
- "meeting": Discussions, reviews, interviews, hearings
- "employment_start": Employment commencement date
- "disciplinary": Warnings, suspensions, investigations
- "settlement": Settlement offers, negotiations, mediation
- "general": Other significant case-related events

Importance Scale:
- 5: Critical (dismissal, tribunal filing, major discrimination incident)
- 4: Major (formal complaints, disciplinary hearings, serious incidents)
- 3: Significant (meetings, warnings, documented incidents)
- 2: Minor (routine communications, general events)
- 1: Minimal (procedural items)

If no valid events are found, return an empty array: []
"""
    
    def _parse_chronology_response(
        self, 
        response: str, 
        document_metadata: Dict[str, Any],
        document_id: str
    ) -> List[ChronologyEvent]:
        """Parse AI response to extract chronology events."""
        try:
            # Try to extract JSON from the response
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                events_data = json.loads(json_str)
                
                events = []
                for event_data in events_data:
                    try:
                        # Validate that this is a real event, not form text
                        title = event_data.get("title", "").strip()
                        description = event_data.get("description", "").strip()
                        
                        # Skip events with suspicious patterns that indicate form text
                        suspicious_patterns = [
                            "go to section",
                            "yes. go to",
                            "no. go to",
                            "your claim against?",
                            "tick one",
                            "please complete",
                            "see guidance"
                        ]
                        
                        if any(pattern in title.lower() for pattern in suspicious_patterns):
                            logger.debug(f"Skipping suspicious event with title: {title}")
                            continue
                        
                        if any(pattern in description.lower() for pattern in suspicious_patterns):
                            logger.debug(f"Skipping suspicious event with description containing form text")
                            continue
                        
                        # Validate required fields
                        if not title or not description or not event_data.get("date"):
                            logger.debug(f"Skipping event with missing required fields")
                            continue
                        
                        event = ChronologyEvent(
                            date=self._normalize_date(event_data.get("date")),
                            event_type=event_data.get("event_type", "general"),
                            title=title,
                            description=description,
                            importance=int(event_data.get("importance", 3)),
                            source_document=document_metadata.get("filename", document_id),
                            confidence=0.9,  # High confidence for AI extraction
                            participants=event_data.get("participants", []),
                            location=event_data.get("location")
                        )
                        events.append(event)
                    except Exception as e:
                        logger.warning(f"Failed to parse individual event: {e}")
                        continue
                
                return events
            else:
                logger.warning("No valid JSON array found in AI response")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse chronology JSON response: {e}")
            return []
        except Exception as e:
            logger.error(f"Error parsing chronology response: {e}")
            return []
    

    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date string to ISO format (YYYY-MM-DD)."""
        try:
            # If already in ISO format, return as-is
            if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                return date_str
            
            # Clean up the date string
            date_str = date_str.strip()
            
            # Try different date formats
            formats = [
                "%Y-%m-%d", "%Y/%m/%d",
                "%d/%m/%Y", "%m/%d/%Y",
                "%d-%m-%Y", "%m-%d-%Y",
                "%d %B %Y", "%B %d, %Y", "%B %d %Y",
                "%d %b %Y", "%b %d, %Y", "%b %d %Y"
            ]
            
            for fmt in formats:
                try:
                    parsed_date = datetime.strptime(date_str, fmt)
                    return parsed_date.strftime("%Y-%m-%d")
                except ValueError:
                    continue
            
            # If no format matches, return original
            logger.warning(f"Could not parse date format: {date_str}")
            return date_str
            
        except Exception as e:
            logger.warning(f"Error normalizing date '{date_str}': {e}")
            return date_str
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object."""
        try:
            return datetime.fromisoformat(date_str)
        except ValueError:
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                return datetime.min
    
    def _merge_similar_events(self, events: List[ChronologyEvent]) -> List[ChronologyEvent]:
        """Merge similar events that likely refer to the same occurrence."""
        if not events:
            return events
        
        merged = []
        events_by_date = {}
        
        # Group events by date
        for event in events:
            date_key = event.date
            if date_key not in events_by_date:
                events_by_date[date_key] = []
            events_by_date[date_key].append(event)
        
        # Merge events on the same date with similar content
        for date_key, date_events in events_by_date.items():
            if len(date_events) == 1:
                merged.extend(date_events)
            else:
                # Look for similar events to merge
                unique_events = []
                for event in date_events:
                    is_duplicate = False
                    for existing in unique_events:
                        # Check if events are similar (same type, similar description)
                        if (event.event_type == existing.event_type and 
                            self._text_similarity(event.description, existing.description) > 0.7):
                            # Merge into existing event
                            existing.confidence = max(existing.confidence, event.confidence)
                            existing.importance = max(existing.importance, event.importance)
                            if event.source_document not in existing.source_document:
                                existing.source_document += f", {event.source_document}"
                            is_duplicate = True
                            break
                    
                    if not is_duplicate:
                        unique_events.append(event)
                
                merged.extend(unique_events)
        
        return merged
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate basic text similarity."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def extract_and_save_events_from_document(
        self,
        document_text: str,
        document_metadata: Dict[str, Any],
        document_id: int,
        db: Session
    ) -> int:
        """
        Extract chronological events from a document and save them to the database.
        
        This is called during document upload to persist events immediately.
        
        Args:
            document_text: The document content
            document_metadata: Document metadata
            document_id: Database ID of the document
            db: Database session
            
        Returns:
            Number of events saved
        """
        try:
            # Extract events using existing logic
            events = await self._extract_events_from_document(
                document_text=document_text,
                document_metadata=document_metadata,
                document_id=str(document_id)
            )
            
            if not events:
                logger.info(f"No events extracted from document {document_id}")
                return 0
            
            # Save each event to database
            saved_count = 0
            for event in events:
                try:
                    # Convert ChronologyEvent dataclass to database model
                    db_event = ChronologyEventModel(
                        case_id=document_metadata.get("case_id", "unknown"),
                        document_id=document_id,
                        event_date=self._parse_date(event.date),
                        event_type=event.event_type,
                        title=event.title,
                        description=event.description,
                        importance=event.importance,
                        confidence=event.confidence,
                        participants=event.participants,
                        location=event.location,
                        source_document=event.source_document
                    )
                    
                    db.add(db_event)
                    saved_count += 1
                    
                except Exception as e:
                    logger.error(f"Error saving event to database: {e}")
                    continue
            
            # Commit all events
            db.commit()
            logger.info(f"Saved {saved_count} chronology events for document {document_id}")
            return saved_count
            
        except Exception as e:
            logger.error(f"Error extracting and saving events from document {document_id}: {e}")
            db.rollback()
            return 0