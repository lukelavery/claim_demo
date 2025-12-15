"""
Pydantic schemas for Claims API.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ClaimCreate(BaseModel):
    """Schema for creating a new claim."""
    case_id: str = Field(..., description="Unique case identifier")
    client_name: str = Field(..., description="Respondent company name")
    claimant_name: str = Field(..., description="Employee making the claim")
    case_type: str = Field(..., description="Type of employment claim")
    case_summary: Optional[str] = Field(None, description="Summary of the claim")
    settlement_estimate: Optional[str] = Field(None, description="Estimated settlement amount")
    tribunal_office: Optional[str] = Field(None, description="Employment Tribunal office handling the case")
    case_number: Optional[str] = Field(None, description="Official tribunal case number")
    date_received: Optional[str] = Field(None, description="Date the claim was received by the tribunal")
    ai_confidence: Optional[float] = Field(None, description="AI confidence score (0.0 to 1.0)", ge=0.0, le=1.0)
    ai_confidence_display: Optional[str] = Field(None, description="AI confidence percentage for display")
    documents_count: Optional[int] = Field(0, description="Number of uploaded documents")
    documents_analyzed: Optional[List[str]] = Field(default_factory=list, description="List of analyzed document paths")
    status: Optional[str] = Field("Case Submitted", description="Current status of the claim")
    key_facts: Optional[List[str]] = Field(default_factory=list, description="Key facts extracted by AI")
    relevant_laws: Optional[List[str]] = Field(default_factory=list, description="Relevant laws identified by AI")

class ClaimResponse(BaseModel):
    """Schema for claim API responses."""
    id: int
    case_id: str
    client_name: str
    claimant_name: str
    case_type: str
    case_summary: Optional[str]
    settlement_estimate: Optional[str]
    tribunal_office: Optional[str]
    case_number: Optional[str]
    date_received: Optional[str]
    ai_confidence: Optional[float]
    ai_confidence_display: Optional[str]
    documents_count: int
    documents_analyzed: Optional[List[str]]
    status: str
    key_facts: Optional[List[str]]
    relevant_laws: Optional[List[str]]
    created_at: datetime
    updated_at: datetime
    filed_date: datetime

    class Config:
        from_attributes = True  # For SQLAlchemy ORM compatibility

class ClaimUpdate(BaseModel):
    """Schema for updating an existing claim."""
    client_name: Optional[str] = None
    claimant_name: Optional[str] = None
    case_type: Optional[str] = None
    case_summary: Optional[str] = None
    settlement_estimate: Optional[str] = None
    tribunal_office: Optional[str] = None
    case_number: Optional[str] = None
    date_received: Optional[str] = None
    ai_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    ai_confidence_display: Optional[str] = None
    status: Optional[str] = None
    key_facts: Optional[List[str]] = None
    relevant_laws: Optional[List[str]] = None

class ClaimListResponse(BaseModel):
    """Schema for listing claims."""
    claims: List[ClaimResponse]
    total: int
    page: int
    per_page: int