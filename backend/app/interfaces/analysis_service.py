"""
AI Analysis Service Interface

This module defines the interface for AI-powered document analysis services.
It provides contract for extracting case information from legal documents.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class CaseType(Enum):
    """Enumeration of case types that can be detected."""
    UNFAIR_DISMISSAL = "unfair-dismissal"
    DISCRIMINATION_RACE = "discrimination-race"
    DISCRIMINATION_SEX = "discrimination-sex" 
    DISCRIMINATION_AGE = "discrimination-age"
    DISCRIMINATION_DISABILITY = "discrimination-disability"
    WHISTLEBLOWING = "whistleblowing"
    CONSTRUCTIVE_DISMISSAL = "constructive-dismissal"
    WORKING_TIME_BREACH = "working-time-breach"
    HOLIDAY_PAY_DISPUTE = "holiday-pay-dispute"
    REDUNDANCY = "redundancy"
    BREACH_OF_CONTRACT = "breach-of-contract"
    GENERAL = "general"

@dataclass
class ExtractedEntity:
    """Represents an extracted entity from document analysis."""
    text: str
    confidence: float
    source_document: str
    page_number: Optional[int] = None

@dataclass 
class AnalysisResult:
    """Result of AI document analysis."""
    case_id: str
    client_name: Optional[ExtractedEntity] = None
    claimant_name: Optional[ExtractedEntity] = None
    case_type: Optional[CaseType] = None
    case_summary: Optional[str] = None
    settlement_estimate: Optional[str] = None
    tribunal_office: Optional[ExtractedEntity] = None
    case_number: Optional[ExtractedEntity] = None
    date_received: Optional[ExtractedEntity] = None
    key_facts: List[str] = None
    relevant_laws: List[str] = None
    documents_analyzed: List[str] = None
    overall_confidence: float = 0.0
    analysis_timestamp: Optional[str] = None
    
    def __post_init__(self):
        if self.key_facts is None:
            self.key_facts = []
        if self.relevant_laws is None:
            self.relevant_laws = []
        if self.documents_analyzed is None:
            self.documents_analyzed = []

class AIAnalysisException(Exception):
    """Exception raised during AI analysis operations."""
    pass

class IAnalysisService(ABC):
    """Interface for AI document analysis services."""
    
    @abstractmethod
    async def analyze_case_documents(
        self, 
        case_id: str,
        document_paths: List[str] = None
    ) -> AnalysisResult:
        """
        Analyze all documents for a case and extract relevant information.
        
        Args:
            case_id: The case identifier
            document_paths: Optional list of specific document paths to analyze
            
        Returns:
            AnalysisResult containing extracted information
            
        Raises:
            AIAnalysisException: If analysis fails
        """
        pass
    
    @abstractmethod
    async def analyze_single_document(
        self,
        document_path: str,
        case_id: str
    ) -> Dict[str, Any]:
        """
        Analyze a single document and extract information.
        
        Args:
            document_path: Path to the document to analyze
            case_id: The case identifier
            
        Returns:
            Dictionary containing extracted information
            
        Raises:
            AIAnalysisException: If analysis fails
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """
        Check the health status of the AI analysis service.
        
        Returns:
            Dictionary containing health status information
        """
        pass