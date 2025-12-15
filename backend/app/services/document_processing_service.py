"""
Document Processing Service

This service handles document content extraction from various file types
including PDF, TXT, DOC, DOCX and other document formats.
"""

import io
import re
import logging
from typing import Dict, Any, Optional
import PyPDF2
import httpx

logger = logging.getLogger(__name__)


class DocumentProcessingService:
    """
    Service for extracting text content from various document formats.
    Supports PDF, TXT, DOC/DOCX and other common document types.
    """
    
    def __init__(self):
        """Initialize the document processing service."""
        self.supported_types = {
            'application/pdf': ['.pdf'],
            'text/plain': ['.txt'],
            'application/msword': ['.doc'],
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
            'application/rtf': ['.rtf']
        }
    
    async def extract_content_from_bytes(self, file_content: bytes, filename: str) -> str:
        """
        Extract text content from file bytes.
        
        Args:
            file_content: The raw file content as bytes
            filename: Original filename to determine processing method
            
        Returns:
            Extracted text content as string
        """
        filename_lower = filename.lower()
        
        try:
            if filename_lower.endswith('.txt'):
                return await self._extract_text_content(file_content)
            elif filename_lower.endswith('.pdf'):
                return await self._extract_pdf_content(file_content, filename)
            elif filename_lower.endswith(('.doc', '.docx')):
                return await self._extract_word_content(file_content, filename)
            elif filename_lower.endswith('.rtf'):
                return await self._extract_rtf_content(file_content, filename)
            else:
                # Try to decode as text as fallback
                return await self._extract_text_content(file_content)
                
        except Exception as e:
            logger.error(f"Error extracting content from {filename}: {e}")
            return f"Error extracting content from {filename}: {str(e)}"
    
    async def extract_content_from_url(self, doc_path: str, signed_url: str) -> str:
        """
        Download and extract text content from a document URL.
        
        Args:
            doc_path: The document storage path
            signed_url: Signed URL to download the document
            
        Returns:
            Extracted text content as string
        """
        filename = doc_path.split('/')[-1].lower()
        
        try:
            # Download document content
            async with httpx.AsyncClient() as client:
                response = await client.get(signed_url)
                response.raise_for_status()
                file_content = response.content
            
            return await self.extract_content_from_bytes(file_content, filename)
            
        except Exception as e:
            logger.error(f"Error downloading/extracting document {doc_path}: {e}")
            return f"Error extracting content from {filename}: {str(e)}"
    
    async def _extract_text_content(self, file_content: bytes) -> str:
        """Extract content from plain text files."""
        try:
            # Try UTF-8 first
            return file_content.decode('utf-8')
        except UnicodeDecodeError:
            # Try other common encodings
            for encoding in ['latin-1', 'cp1252', 'ascii']:
                try:
                    return file_content.decode(encoding)
                except UnicodeDecodeError:
                    continue
            
            # If all else fails, decode with errors ignored
            return file_content.decode('utf-8', errors='ignore')
    
    async def _extract_pdf_content(self, file_content: bytes, filename: str) -> str:
        """Extract text content from PDF files using PyPDF2."""
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text_content = []
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1} of {filename}: {e}")
                    continue
            
            extracted_text = '\n\n'.join(text_content).strip()
            
            if extracted_text:
                logger.info(f"Successfully extracted {len(extracted_text)} characters from PDF {filename}")
                return extracted_text
            else:
                logger.warning(f"PDF {filename} appears to be empty or image-based")
                return f"PDF document {filename} - no extractable text found (may contain images or be scanned)"
                
        except Exception as e:
            logger.error(f"Error processing PDF {filename}: {e}")
            return f"Error processing PDF {filename}: {str(e)}"
    
    async def _extract_word_content(self, file_content: bytes, filename: str) -> str:
        """
        Extract content from Word documents.
        Note: This is a placeholder for future implementation with python-docx.
        """
        try:
            # TODO: Implement python-docx integration when needed
            logger.info(f"Word document processing not yet implemented for {filename}")
            return f"Word document {filename} - text extraction not yet implemented. Please convert to PDF or TXT format."
        except Exception as e:
            logger.error(f"Error processing Word document {filename}: {e}")
            return f"Error processing Word document {filename}: {str(e)}"
    
    async def _extract_rtf_content(self, file_content: bytes, filename: str) -> str:
        """
        Extract content from RTF documents.
        Note: This is a placeholder for future RTF processing implementation.
        """
        try:
            # Basic RTF processing - strip RTF control words
            text_content = file_content.decode('utf-8', errors='ignore')
            
            # Remove RTF control words (basic approach)
            # This is a simple implementation - for production use striprtf library
            text_content = re.sub(r'\\[a-z]+\d*\s?', '', text_content)
            text_content = re.sub(r'[{}]', '', text_content)
            text_content = re.sub(r'\\[\'"][0-9a-fA-F]{2}', '', text_content)
            
            # Clean up whitespace
            text_content = re.sub(r'\s+', ' ', text_content).strip()
            
            if text_content:
                logger.info(f"Extracted {len(text_content)} characters from RTF {filename}")
                return text_content
            else:
                return f"RTF document {filename} - no readable text content found"
                
        except Exception as e:
            logger.error(f"Error processing RTF document {filename}: {e}")
            return f"Error processing RTF document {filename}: {str(e)}"
    
    def get_supported_formats(self) -> Dict[str, list]:
        """Get dictionary of supported MIME types and their extensions."""
        return self.supported_types.copy()
    
    def is_supported_format(self, filename: str) -> bool:
        """Check if a file format is supported for content extraction."""
        filename_lower = filename.lower()
        
        for mime_type, extensions in self.supported_types.items():
            if any(filename_lower.endswith(ext) for ext in extensions):
                return True
        
        return False
    
    async def get_document_info(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Get basic information about a document without full content extraction.
        
        Args:
            file_content: The raw file content as bytes
            filename: Original filename
            
        Returns:
            Dictionary with document information
        """
        info = {
            'filename': filename,
            'size_bytes': len(file_content),
            'size_mb': round(len(file_content) / (1024 * 1024), 2),
            'supported': self.is_supported_format(filename),
            'estimated_type': self._guess_document_type(filename)
        }
        
        # For PDFs, try to get page count
        if filename.lower().endswith('.pdf'):
            try:
                pdf_file = io.BytesIO(file_content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                info['page_count'] = len(pdf_reader.pages)
            except Exception:
                info['page_count'] = 'unknown'
        
        return info
    
    def _guess_document_type(self, filename: str) -> str:
        """Guess the document type based on filename using four main categories."""
        filename_lower = filename.lower()
        
        # Court Documents - legal proceedings, tribunal documents, witness statements
        if any(keyword in filename_lower for keyword in [
            'tribunal', 'court', 'witness', 'statement', 'claim', 'response', 
            'judgment', 'order', 'hearing', 'evidence', 'submission', 'pleading',
            'affidavit', 'declaration', 'bundle', 'skeleton', 'argument'
        ]):
            return 'court_documents'
        
        # Contracts & Policies - employment contracts, policies, procedures, handbooks
        elif any(keyword in filename_lower for keyword in [
            'contract', 'agreement', 'policy', 'procedure', 'handbook', 
            'terms', 'conditions', 'employment', 'job_description', 'offer',
            'disciplinary', 'grievance_policy', 'hr_policy', 'code_of_conduct'
        ]):
            return 'contracts_policies'
        
        # Correspondence - emails, letters, memos, communications
        elif any(keyword in filename_lower for keyword in [
            'email', 'letter', 'correspondence', 'memo', 'memorandum',
            'communication', 'message', 'chain', 'reply', 'response_letter',
            'grievance_letter', 'complaint', 'notice', 'notification'
        ]):
            return 'correspondence'
        
        # General Documents - everything else
        else:
            return 'general_documents'