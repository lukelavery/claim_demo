"""
Claim model for employment tribunal claims.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class Claim(Base):
    """
    Model representing an employment tribunal claim.
    """
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Parties involved
    client_name = Column(String(255), nullable=False, comment="Respondent company name")
    claimant_name = Column(String(255), nullable=False, comment="Employee making the claim")
    
    # Case details
    case_type = Column(String(100), nullable=False, comment="Type of employment claim")
    case_summary = Column(Text, comment="Summary of the claim")
    settlement_estimate = Column(String(100), comment="Estimated settlement amount")
    
    # Tribunal information
    tribunal_office = Column(String(255), comment="Employment Tribunal office handling the case")
    case_number = Column(String(100), comment="Official tribunal case number")
    date_received = Column(String(50), comment="Date the claim was received by the tribunal")
    
    # AI analysis data
    ai_confidence = Column(Float, comment="AI confidence score (0.0 to 1.0)")
    ai_confidence_display = Column(String(10), comment="AI confidence percentage for display")
    
    # Document information
    documents_count = Column(Integer, default=0, comment="Number of uploaded documents")
    documents_analyzed = Column(JSON, comment="List of analyzed document paths")
    
    # Status and tracking
    status = Column(String(50), default="Case Submitted", comment="Current status of the claim")
    
    # Key extracted information
    key_facts = Column(JSON, comment="Key facts extracted by AI")
    relevant_laws = Column(JSON, comment="Relevant laws identified by AI")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    filed_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Claim(id={self.id}, case_id='{self.case_id}', client='{self.client_name}', claimant='{self.claimant_name}')>"
    
    def to_dict(self):
        """Convert claim to dictionary for API responses."""
        return {
            "id": self.id,
            "case_id": self.case_id,
            "client_name": self.client_name,
            "claimant_name": self.claimant_name,
            "case_type": self.case_type,
            "case_summary": self.case_summary,
            "settlement_estimate": self.settlement_estimate,
            "tribunal_office": self.tribunal_office,
            "case_number": self.case_number,
            "date_received": self.date_received,
            "ai_confidence": self.ai_confidence,
            "ai_confidence_display": self.ai_confidence_display,
            "documents_count": self.documents_count,
            "documents_analyzed": self.documents_analyzed,
            "status": self.status,
            "key_facts": self.key_facts,
            "relevant_laws": self.relevant_laws,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "filed_date": self.filed_date.isoformat() if self.filed_date else None,
        }