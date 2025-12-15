"""
OpenAI-powered Analysis Service

This service uses OpenAI's GPT models to analyze legal documents and extract
relevant case information for Employment Tribunal claims.
"""

import os
import json
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

from app.interfaces.analysis_service import (
    IAnalysisService, 
    AnalysisResult, 
    ExtractedEntity, 
    CaseType,
    AIAnalysisException
)
from .document_processing_service import DocumentProcessingService
from app.core.config import settings
from app.interfaces.storage_service import IStorageService

logger = logging.getLogger(__name__)

class OpenAIAnalysisService(IAnalysisService):
    """OpenAI-powered document analysis service."""
    
    def __init__(self, storage_service: IStorageService):
        """Initialize the OpenAI analysis service."""
        self.storage_service = storage_service
        self.document_processor = DocumentProcessingService()
        self.client = None
        self.model = "gpt-4o-mini"  # Cost-effective model
        
        # Initialize OpenAI client if API key is available
        api_key = settings.OPENAI_API_KEY
        if api_key and AsyncOpenAI:
            try:
                self.client = AsyncOpenAI(api_key=api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")
        else:
            logger.warning("OpenAI API key not found or openai package not installed")
    
    async def analyze_case_documents(
        self, 
        case_id: str,
        document_paths: List[str] = None
    ) -> AnalysisResult:
        """Analyze all documents for a case."""
        logger.info(f"Starting analysis for case {case_id}")
        
        try:
            # Check if storage service is available
            if hasattr(self.storage_service, 'is_initialized') and not self.storage_service.is_initialized():
                logger.error("Storage service not initialized")
                raise AIAnalysisException("Storage service not initialized. Cannot access documents for analysis.")
            
            # Get documents for the case if not provided
            if document_paths is None:
                try:
                    # List all documents for the case from storage
                    case_documents = await self.storage_service.list_files(case_id)
                    document_paths = [doc.storage_path for doc in case_documents]
                except Exception as e:
                    logger.error(f"Failed to access storage service: {e}")
                    raise AIAnalysisException(f"Failed to access storage service: {str(e)}")
            
            if not document_paths:
                logger.error(f"No documents found for case {case_id}")
                raise AIAnalysisException(f"No documents found for case {case_id}. Cannot perform analysis without documents.")
            
            # Download and analyze each document
            document_contents = []
            analyzed_docs = []
            
            for doc_path in document_paths:
                try:
                    # Get signed URL and download content
                    signed_url = await self.storage_service.get_signed_url(doc_path)
                    
                    # For now, we'll simulate document content extraction
                    # In a real implementation, you'd use libraries like PyPDF2, python-docx, etc.
                    content = await self._extract_document_content(doc_path, signed_url)
                    if content:
                        document_contents.append({
                            'path': doc_path,
                            'content': content
                        })
                        analyzed_docs.append(doc_path)
                except Exception as e:
                    logger.error(f"Failed to process document {doc_path}: {e}")
                    continue
            
            if not document_contents:
                raise AIAnalysisException("No document content could be extracted")
            
            # Perform AI analysis
            if self.client:
                analysis = await self._analyze_with_openai(document_contents, case_id)
            else:
                # Raise error when OpenAI is not available
                raise AIAnalysisException("OpenAI API key not configured. AI analysis is not available.")
            
            analysis.documents_analyzed = analyzed_docs
            analysis.analysis_timestamp = datetime.now().isoformat()
            
            logger.info(f"Analysis completed for case {case_id} with confidence {analysis.overall_confidence}")
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed for case {case_id}: {e}")
            raise AIAnalysisException(f"Analysis failed: {str(e)}")
    
    async def analyze_single_document(
        self,
        document_path: str,
        case_id: str
    ) -> Dict[str, Any]:
        """Analyze a single document."""
        try:
            analysis = await self.analyze_case_documents(case_id, [document_path])
            return {
                "document_path": document_path,
                "case_id": case_id,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            raise AIAnalysisException(f"Single document analysis failed: {str(e)}")

    async def analyze_document_metadata(
        self,
        document_path: str,
        file_content: bytes,
        original_filename: str
    ) -> Dict[str, Any]:
        """
        Analyze a document to extract metadata: suggested name, date, and summary.
        This is used for additional document uploads to enhance document organization.
        """
        try:
            # Extract text content from the document
            content = await self._extract_content_from_bytes(file_content, original_filename)
            
            if not content or len(content.strip()) < 10:
                # If we can't extract meaningful content, return basic metadata
                return {
                    "suggested_name": original_filename,
                    "document_date": None,
                    "summary": f"Document '{original_filename}' - content could not be analyzed",
                    "confidence": 0.1,
                    "content_extractable": False
                }
            
            if self.client:
                metadata = await self._analyze_document_metadata_with_openai(content, original_filename)
            else:
                # Fallback analysis without OpenAI
                metadata = self._fallback_document_metadata(content, original_filename)
            
            metadata["content_extractable"] = True
            return metadata
            
        except Exception as e:
            logger.error(f"Document metadata analysis failed for {original_filename}: {e}")
            return {
                "suggested_name": original_filename,
                "document_date": None,
                "summary": f"Error analyzing document: {str(e)}",
                "confidence": 0.0,
                "content_extractable": False
            }
    
    async def _extract_document_content(self, doc_path: str, signed_url: str) -> str:
        """Extract text content from document using DocumentProcessingService."""
        return await self.document_processor.extract_content_from_url(doc_path, signed_url)

    async def _extract_content_from_bytes(self, file_content: bytes, filename: str) -> str:
        """Extract text content from file bytes using DocumentProcessingService."""
        return await self.document_processor.extract_content_from_bytes(file_content, filename)

    async def _analyze_document_metadata_with_openai(
        self, 
        content: str, 
        original_filename: str
    ) -> Dict[str, Any]:
        """Use OpenAI to analyze document content and extract metadata."""
        try:
            prompt = f"""
Analyze the following document content and provide metadata in JSON format.

Original filename: {original_filename}
Document content:
{content[:2000]}  # Limit content to avoid token limits

Please extract and return a JSON object with the following structure:
{{
    "suggested_name": "A proper human-readable title for this document",
    "document_date": "YYYY-MM-DD format if a date can be identified, or null if no clear date",
    "summary": "A brief 1-2 sentence summary of what this document contains",
    "category": "Document category based on content analysis",
    "confidence": 0.85
}}

Guidelines:
- For suggested_name: Create a professional, descriptive TITLE based on what the document actually contains. Use proper title case and spaces (not a filename). Do NOT use underscores, hyphens between words, or filename-style formatting.
- For document_date: Look for creation dates, agreement dates, incident dates, etc.
- For summary: Be concise but informative about the document's content and purpose
- For category: Classify the document into one of these four categories based on its actual content:
  * "court_documents" - Legal proceedings, tribunal documents, witness statements, evidence, court orders, judgments
  * "contracts_policies" - Employment contracts, company policies, handbooks, terms and conditions
  * "correspondence" - Emails, letters, memos, communications, grievance letters, complaints, notices
  * "general_documents" - Any other document that doesn't fit the above categories
- Set confidence based on how clear the content analysis was
"""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an AI assistant that analyzes legal and business documents to extract metadata. Provide clear, professional responses in JSON format."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=300
            )
            
            ai_response = response.choices[0].message.content
            return self._parse_metadata_response(ai_response, original_filename)
            
        except Exception as e:
            logger.error(f"OpenAI metadata analysis failed: {e}")
            return self._fallback_document_metadata(content, original_filename)

    def _parse_metadata_response(self, response: str, original_filename: str) -> Dict[str, Any]:
        """Parse AI response for document metadata."""
        try:
            # Try to extract JSON from the response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
                
                return {
                    "suggested_name": data.get("suggested_name", original_filename),
                    "document_date": data.get("document_date"),
                    "summary": data.get("summary", "Document content analyzed"),
                    "category": data.get("category", "general_documents"),
                    "confidence": data.get("confidence", 0.5)
                }
            else:
                raise ValueError("No valid JSON found in response")
                
        except Exception as e:
            logger.error(f"Failed to parse metadata response: {e}")
            return self._fallback_document_metadata("", original_filename)

    def _fallback_document_metadata(self, content: str, original_filename: str) -> Dict[str, Any]:
        """Provide fallback metadata analysis when OpenAI is not available."""
        # Generate a proper title from filename
        base_name = original_filename.rsplit('.', 1)[0] if '.' in original_filename else original_filename
        
        # Convert filename to proper title format
        # Replace underscores and hyphens with spaces, then title case
        suggested_name = base_name.replace('_', ' ').replace('-', ' ')
        # Convert to title case but preserve common abbreviations
        words = suggested_name.split()
        title_words = []
        for word in words:
            if word.upper() in ['HR', 'IT', 'CEO', 'CFO', 'CTO', 'UK', 'US', 'EU']:
                title_words.append(word.upper())
            else:
                title_words.append(word.capitalize())
        suggested_name = ' '.join(title_words)
        
        # Generate a simple summary based on content length
        if len(content) > 100:
            summary = f"Document contains {len(content)} characters of text content"
        else:
            summary = "Brief document with limited text content"
        
        return {
            "suggested_name": suggested_name,
            "document_date": None,  # No date extraction in fallback
            "summary": summary,
            "category": "general_documents",  # Default category for fallback
            "confidence": 0.3  # Low confidence for fallback analysis
        }
    
    async def _analyze_with_openai(
        self, 
        document_contents: List[Dict[str, str]], 
        case_id: str
    ) -> AnalysisResult:
        """Perform analysis using OpenAI GPT."""
        try:
            # Combine all document contents
            combined_content = "\n\n---DOCUMENT SEPARATOR---\n\n".join([
                f"Document: {doc['path']}\nContent: {doc['content']}" 
                for doc in document_contents
            ])
            
            # Create analysis prompt
            prompt = self._create_analysis_prompt(combined_content)
            
            # Call OpenAI API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert legal AI assistant specializing in UK Employment Tribunal cases. Analyze legal documents and extract structured information."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=1500
            )
            
            # Parse the response
            ai_response = response.choices[0].message.content
            return self._parse_ai_response(ai_response, case_id)
            
        except Exception as e:
            logger.error(f"OpenAI analysis failed: {e}")
            # Raise error instead of falling back to dummy data
            raise AIAnalysisException(f"OpenAI analysis failed: {str(e)}")
    
    def _create_analysis_prompt(self, content: str) -> str:
        """Create a structured prompt for AI analysis."""
        return f"""
Analyze the following legal documents for an Employment Tribunal case and extract key information in JSON format.

Documents to analyze:
{content}

Please extract and return a JSON object with the following structure:
IMPORTANT: For case_type, choose exactly ONE case type from the list, not multiple types separated by |

{{
    "client_name": {{"text": "Company/Respondent name", "confidence": 0.95}},
    "claimant_name": {{"text": "Employee/Claimant name", "confidence": 0.90}},
    "case_type": "ONE of: unfair-dismissal, discrimination-race, discrimination-sex, whistleblowing, constructive-dismissal, working-time-breach, holiday-pay-dispute, redundancy, breach-of-contract, general",
    "case_summary": "Brief summary of the case and key allegations",
    "settlement_estimate": "£X,XXX (estimated compensation range)",
    "tribunal_office": {{"text": "Name of the Employment Tribunal office (e.g., Manchester, London Central, Birmingham)", "confidence": 0.85}},
    "case_number": {{"text": "The official tribunal case number if present", "confidence": 0.90}},
    "date_received": {{"text": "Date the claim was received by the tribunal in YYYY-MM-DD format", "confidence": 0.85}},
    "key_facts": ["Fact 1", "Fact 2", "Fact 3"],
    "relevant_laws": ["Employment Rights Act 1996", "Equality Act 2010"],
    "overall_confidence": 0.85
}}

Focus on UK Employment law and tribunal procedures. If information is unclear or missing, use lower confidence scores.
Look specifically for ET1 forms or tribunal correspondence that may contain the tribunal office, case number, and date received.
"""
    
    def _parse_ai_response(self, response: str, case_id: str) -> AnalysisResult:
        """Parse AI response into AnalysisResult."""
        try:
            # Try to extract JSON from the response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
                
                # Helper function to handle both string and object formats
                def extract_entity(field_name: str) -> ExtractedEntity:
                    field_data = data.get(field_name)
                    if not field_data:
                        return None
                    
                    if isinstance(field_data, str):
                        return ExtractedEntity(
                            text=field_data,
                            confidence=0.9,  # Default confidence for string format
                            source_document="AI Analysis"
                        )
                    elif isinstance(field_data, dict):
                        return ExtractedEntity(
                            text=field_data.get("text", ""),
                            confidence=field_data.get("confidence", 0.0),
                            source_document="AI Analysis"
                        )
                    return None
                
                def parse_case_type(case_type_str: str) -> CaseType:
                    """Parse case type from AI response, handling multiple types separated by |"""
                    if not case_type_str:
                        return CaseType.GENERAL
                    
                    # If multiple case types are provided (separated by |), take the first one
                    if '|' in case_type_str:
                        case_type_str = case_type_str.split('|')[0].strip()
                    
                    # Try to match against valid case types
                    try:
                        return CaseType(case_type_str)
                    except ValueError:
                        # If the case type is not recognized, try to map common variations
                        case_type_lower = case_type_str.lower().replace(' ', '-').replace('_', '-')
                        
                        # Map common variations to our enum values
                        type_mappings = {
                            'discrimination': CaseType.DISCRIMINATION_RACE,
                            'unfair-dismissal': CaseType.UNFAIR_DISMISSAL,
                            'constructive-dismissal': CaseType.CONSTRUCTIVE_DISMISSAL,
                            'working-time': CaseType.WORKING_TIME_BREACH,
                            'working-time-breach': CaseType.WORKING_TIME_BREACH,
                            'holiday-pay': CaseType.HOLIDAY_PAY_DISPUTE,
                            'whistleblowing': CaseType.WHISTLEBLOWING,
                            'redundancy': CaseType.REDUNDANCY,
                            'breach-of-contract': CaseType.BREACH_OF_CONTRACT,
                            'contract-breach': CaseType.BREACH_OF_CONTRACT,
                        }
                        
                        return type_mappings.get(case_type_lower, CaseType.GENERAL)
                
                return AnalysisResult(
                    case_id=case_id,
                    client_name=extract_entity("client_name"),
                    claimant_name=extract_entity("claimant_name"),
                    case_type=parse_case_type(data.get("case_type", "general")),
                    case_summary=data.get("case_summary", ""),
                    settlement_estimate=data.get("settlement_estimate", ""),
                    tribunal_office=extract_entity("tribunal_office"),
                    case_number=extract_entity("case_number"),
                    date_received=extract_entity("date_received"),
                    key_facts=data.get("key_facts", []),
                    relevant_laws=data.get("relevant_laws", []),
                    overall_confidence=data.get("overall_confidence", 0.0)
                )
            else:
                raise ValueError("No valid JSON found in response")
                
        except Exception as e:
            logger.error(f"Failed to parse AI response: {e}")
            # Raise error instead of falling back to dummy data
            raise AIAnalysisException(f"Failed to parse AI response: {str(e)}")
    
    
    async def health_check(self) -> Dict[str, Any]:
        """Check service health."""
        return {
            "service": "openai_analysis",
            "status": "healthy" if self.client else "unavailable",
            "openai_available": self.client is not None,
            "model": self.model,
            "fallback_enabled": False,
            "timestamp": datetime.now().isoformat()
        }