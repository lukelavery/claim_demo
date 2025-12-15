"""
Document AI Analysis Service for automatically analyzing uploaded documents.

This service uses OpenAI to analyze document content and generate:
- Suggested document names
- Extracted dates from content
- Content summaries
- Confidence scores
"""

import logging
import json
import re
from typing import Dict, Any, Optional
from datetime import datetime
import openai
from openai import OpenAI

from ..interfaces.storage_service import IStorageService
from ..core.config import settings

logger = logging.getLogger(__name__)


class DocumentAIAnalysisService:
    """Service for AI-powered document analysis."""
    
    def __init__(self, storage_service: IStorageService):
        self.storage_service = storage_service
        self.client = None
        
        # Initialize OpenAI client if API key is available
        if hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
            try:
                self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("OpenAI client initialized for document analysis")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")
        else:
            logger.warning("OpenAI API key not found - document AI analysis will be disabled")

    async def analyze_document(
        self, 
        storage_path: str, 
        original_filename: str,
        case_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a document and return AI-generated metadata.
        
        Args:
            storage_path: Path to document in storage
            original_filename: Original filename of the document
            case_context: Optional context about the case for better analysis
            
        Returns:
            Dict containing AI analysis results
        """
        if not self.client:
            logger.warning("OpenAI client not available - returning mock analysis")
            return self._generate_mock_analysis(original_filename)
        
        try:
            # Download document content from storage
            document_content = await self._extract_document_content(storage_path)
            
            if not document_content:
                logger.warning(f"Could not extract content from document: {storage_path}")
                return self._generate_mock_analysis(original_filename)
            
            # Generate AI analysis
            analysis = await self._analyze_with_openai(
                document_content, 
                original_filename,
                case_context
            )
            
            return analysis
            
        except Exception as e:
            logger.error(f"Document analysis failed for {storage_path}: {str(e)}")
            return self._generate_mock_analysis(original_filename)

    async def _extract_document_content(self, storage_path: str) -> Optional[str]:
        """Extract text content from document."""
        try:
            # Get download URL from storage service
            download_url = await self.storage_service.get_signed_url(storage_path)
            
            # For now, we'll extract basic content
            # In production, you'd want more sophisticated text extraction
            # based on file type (PDF, DOC, etc.)
            
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(download_url) as response:
                    if response.status == 200:
                        content = await response.read()
                        
                        # Simple text extraction (you'd want to improve this)
                        if storage_path.lower().endswith('.txt'):
                            return content.decode('utf-8', errors='ignore')
                        elif storage_path.lower().endswith('.pdf'):
                            # For PDFs, you'd use a proper PDF parser like PyPDF2
                            return self._extract_pdf_text(content)
                        else:
                            # For other formats, try to decode as text
                            return content.decode('utf-8', errors='ignore')[:5000]  # Limit content
                            
        except Exception as e:
            logger.error(f"Content extraction failed: {str(e)}")
            return None

    def _extract_pdf_text(self, pdf_content: bytes) -> str:
        """Extract text from PDF content."""
        try:
            import PyPDF2
            import io
            
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_content))
            text = ""
            
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
                
            return text[:5000]  # Limit content for AI processing
            
        except Exception as e:
            logger.error(f"PDF text extraction failed: {str(e)}")
            return "PDF content could not be extracted"

    async def _analyze_with_openai(
        self, 
        content: str, 
        filename: str,
        case_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Use OpenAI to analyze document content."""
        
        # Build context prompt
        context_info = ""
        if case_context:
            context_info = f"""
Case Context:
- Case Type: {case_context.get('case_type', 'Unknown')}
- Client: {case_context.get('client_name', 'Unknown')}
- Claimant: {case_context.get('claimant_name', 'Unknown')}
"""
        
        prompt = f"""
You are an AI assistant helping to analyze legal documents for employment tribunal cases. 

{context_info}

Please analyze the following document content and provide:

1. A suggested descriptive name for this document (should be professional and descriptive)
2. Any dates mentioned in the document (extract the most relevant date, format as YYYY-MM-DD if possible)
3. A brief summary of the document content (2-3 sentences)
4. A confidence score from 0.0 to 1.0 indicating how confident you are in your analysis

Original filename: {filename}

Document content:
{content[:3000]}

Please respond in JSON format:
{{
    "suggested_name": "Descriptive document name",
    "extracted_date": "YYYY-MM-DD or descriptive date",
    "summary": "Brief summary of document content",
    "confidence_score": 0.95
}}
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant specializing in legal document analysis. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse JSON response
            analysis = self._parse_ai_response(ai_response)
            
            # Add processing timestamp
            analysis["processed_at"] = datetime.utcnow().isoformat()
            
            return analysis
            
        except Exception as e:
            logger.error(f"OpenAI analysis failed: {str(e)}")
            return self._generate_mock_analysis(filename)

    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response and extract JSON."""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)
            else:
                # If no JSON found, try parsing the whole response
                return json.loads(response)
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"AI response was: {response}")
            raise ValueError("Could not parse AI response as JSON")

    def _generate_mock_analysis(self, filename: str) -> Dict[str, Any]:
        """Generate mock analysis when AI is not available."""
        # Generate a more professional name based on filename
        base_name = filename.rsplit('.', 1)[0] if '.' in filename else filename
        suggested_name = base_name.replace('_', ' ').replace('-', ' ').title()
        
        # Add current date as extracted date
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        return {
            "suggested_name": f"{suggested_name} Document",
            "extracted_date": current_date,
            "summary": f"Document uploaded: {filename}. AI analysis not available - using basic metadata.",
            "confidence_score": 0.1,  # Low confidence for mock data
            "processed_at": datetime.utcnow().isoformat()
        }

    def is_available(self) -> bool:
        """Check if AI analysis is available."""
        return self.client is not None