"""
Chronology Event model for timeline events extracted from case documents.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Float, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from typing import Optional, List


class ChronologyEvent(Base):
    """
    Model representing a chronological event in a case timeline.
    Events are extracted from documents during upload and stored for efficient retrieval.
    """
    __tablename__ = "chronology_events"

    id = Column(Integer, primary_key=True, index=True)
    
    # Case and document association
    case_id = Column(String(255), nullable=False, index=True, comment="Case identifier")
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="SET NULL"), nullable=True, comment="Reference to source document")
    
    # Event details
    event_date = Column(Date, nullable=False, index=True, comment="Date when the event occurred")
    event_type = Column(String(50), nullable=False, index=True, comment="Type of event (incident, meeting, dismissal, etc.)")
    title = Column(String(255), nullable=False, comment="Brief title of the event")
    description = Column(Text, nullable=True, comment="Detailed description of the event")
    
    # Event metadata
    importance = Column(Integer, nullable=False, index=True, comment="Importance score 1-5")
    confidence = Column(Float, nullable=True, comment="Extraction confidence score 0-1")
    participants = Column(ARRAY(String), nullable=True, comment="List of participants")
    location = Column(String(255), nullable=True, comment="Location where event occurred")
    source_document = Column(String(255), nullable=True, comment="Source document filename")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    document = relationship("Document", backref="chronology_events", foreign_keys=[document_id])
    
    # Constraints
    __table_args__ = (
        CheckConstraint('importance >= 1 AND importance <= 5', name='check_importance_range'),
    )
    
    def __repr__(self):
        return f"<ChronologyEvent(id={self.id}, case_id='{self.case_id}', date={self.event_date}, type='{self.event_type}')>"
    
    def to_dict(self):
        """Convert event to dictionary for API responses."""
        return {
            "id": self.id,
            "case_id": self.case_id,
            "document_id": self.document_id,
            "date": self.event_date.isoformat() if self.event_date else None,
            "event_type": self.event_type,
            "title": self.title,
            "description": self.description,
            "importance": self.importance,
            "confidence": self.confidence,
            "participants": self.participants or [],
            "location": self.location,
            "source_document": self.source_document,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
