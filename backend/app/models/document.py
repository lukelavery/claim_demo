"""
Document model for uploaded files.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, BigInteger, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Document(Base):
    """
    Model representing an uploaded document.
    """
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(String(100), unique=True, index=True, nullable=False, comment="Unique file identifier")
    
    # Document details
    name = Column(String(255), nullable=False, comment="Original filename")
    storage_path = Column(String(500), nullable=False, comment="Path in storage system")
    size = Column(BigInteger, nullable=False, comment="File size in bytes")
    content_type = Column(String(100), comment="MIME type of the file")
    
    # Case association
    case_id = Column(String(100), index=True, nullable=False, comment="Associated case ID")
    
    # Document categorization
    document_type = Column(String(100), default="general", comment="Type of document uploaded")
    document_category = Column(String(100), comment="Categorized type based on content")
    
    # Processing status
    processing_status = Column(String(50), default="uploaded", comment="Current processing status")
    
    # AI-generated metadata
    ai_suggested_name = Column(String(255), comment="AI-suggested document name")
    ai_extracted_date = Column(String(100), comment="AI-extracted date from document content")
    ai_summary = Column(Text, comment="AI-generated summary of document content")
    ai_confidence_score = Column(Float, comment="AI confidence score (0.0 to 1.0)")
    ai_processed_at = Column(DateTime(timezone=True), comment="When AI analysis was completed")
    
    # Business context
    client_name = Column(String(255), comment="Client associated with this document")
    claimant_name = Column(String(255), comment="Claimant associated with this document")
    
    # Court bundle organization
    bundle_section = Column(String(10), comment="Bundle section (e.g., 'A', 'B', 'C')")
    bundle_order = Column(Integer, comment="Order within bundle section")
    bundle_date = Column(String(100), comment="Document date for bundle (YYYY.MM.DD format)")
    bundle_name = Column(String(255), comment="Document name for bundle display")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Document(id={self.id}, file_id='{self.file_id}', name='{self.name}', case_id='{self.case_id}')>"
    
    def to_dict(self):
        """Convert document to dictionary for API responses."""
        return {
            "id": self.id,
            "file_id": self.file_id,
            "name": self.name,
            "storage_path": self.storage_path,
            "size": self.size,
            "content_type": self.content_type,
            "case_id": self.case_id,
            "document_type": self.document_type,
            "document_category": self.document_category,
            "processing_status": self.processing_status,
            "ai_suggested_name": self.ai_suggested_name,
            "ai_extracted_date": self.ai_extracted_date,
            "ai_summary": self.ai_summary,
            "ai_confidence_score": self.ai_confidence_score,
            "ai_processed_at": self.ai_processed_at.isoformat() if self.ai_processed_at else None,
            "client_name": self.client_name,
            "claimant_name": self.claimant_name,
            "bundle_section": self.bundle_section,
            "bundle_order": self.bundle_order,
            "bundle_date": self.bundle_date,
            "bundle_name": self.bundle_name,
            "created": self.created_at.isoformat() if self.created_at else None,
            "updated": self.updated_at.isoformat() if self.updated_at else None,
        }