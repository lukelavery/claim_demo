"""
Document Generator Service

This service handles the generation of legal documents including PDF form filling
and document creation for employment tribunal cases.
"""

import os
import tempfile
import logging
from datetime import datetime
from typing import Dict, Any, Optional

try:
    from PyPDF2 import PdfReader, PdfWriter
    PDF_AVAILABLE = True
except ImportError:
    try:
        from pypdf import PdfReader, PdfWriter
        PDF_AVAILABLE = True
    except ImportError:
        PdfReader = PdfWriter = None
        PDF_AVAILABLE = False

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    Document = None
    DOCX_AVAILABLE = False

try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    AsyncOpenAI = None
    OPENAI_AVAILABLE = False

try:
    import firebase_admin
    from firebase_admin import storage
    FIREBASE_AVAILABLE = True
except ImportError:
    storage = None
    FIREBASE_AVAILABLE = False

from ..models.claim import Claim
from ..models.chronology_event import ChronologyEvent
from ..core.config import settings
from .firebase_service import firebase_service
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

# Log import warnings after logger is initialized
if not PDF_AVAILABLE:
    logger.warning("PyPDF2 or pypdf not available - PDF processing will be disabled")
if not DOCX_AVAILABLE:
    logger.warning("python-docx not available - Word document generation will be disabled")
if not FIREBASE_AVAILABLE:
    logger.warning("Firebase Admin SDK not available - some features will be disabled")

class DocumentGeneratorService:
    """Service for generating legal documents and filling PDF forms."""
    
    def __init__(self):
        self.firebase_service = firebase_service
        self.openai_client = None
        self.model = "gpt-4o-mini"
        
        # Initialize OpenAI client if available
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            try:
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("OpenAI client initialized for document generation")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")
        
    def is_pdf_processing_available(self) -> bool:
        """Check if PDF processing capabilities are available."""
        return PDF_AVAILABLE
        
    def is_firebase_available(self) -> bool:
        """Check if Firebase storage is available."""
        return FIREBASE_AVAILABLE and self.firebase_service.is_initialized()
        
    async def complete_pdf_form_fields(
        self, 
        template_path: str, 
        output_filename: str, 
        field_values: Dict[str, str],
        case_id: str
    ) -> str:
        """
        Fill out PDF form fields and upload the completed form to Firebase Storage.
        
        Args:
            template_path: Path to the PDF template in Firebase Storage
            output_filename: Name for the generated PDF file
            field_values: Dictionary of field names and values to fill
            case_id: Case ID for file organization
            
        Returns:
            str: Storage path of the generated PDF
        """
        # Check if required dependencies are available
        if not self.is_pdf_processing_available():
            raise Exception("PDF processing not available - PyPDF2 or pypdf library required")
            
        if not self.is_firebase_available():
            raise Exception("Firebase storage not available or not initialized")
        
        try:
            # Create temporary files
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as input_temp:
                input_pdf_path = input_temp.name
                
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as output_temp:
                output_pdf_path = output_temp.name

            try:
                # Download the template PDF from Firebase Storage
                bucket = storage.bucket()
                blob = bucket.blob(template_path)
                blob.download_to_filename(input_pdf_path)

                # Fill out PDF form fields
                reader = PdfReader(input_pdf_path)
                writer = PdfWriter()
                writer.append(reader)

                # Update form fields on all pages
                for page_num in range(len(reader.pages)):
                    writer.update_page_form_field_values(
                        writer.pages[page_num],
                        field_values
                    )

                # Save the updated PDF
                with open(output_pdf_path, "wb") as output_stream:
                    writer.write(output_stream)

                # Read the completed PDF and upload to Firebase
                with open(output_pdf_path, 'rb') as pdf_file:
                    pdf_content = pdf_file.read()

                # Upload to Firebase Storage
                upload_result = await self.firebase_service.upload_file(
                    file_content=pdf_content,
                    filename=output_filename,
                    case_id=case_id,
                    content_type='application/pdf',
                    metadata={
                        'document_type': 'generated_form',
                        'template_path': template_path,
                        'generated_at': datetime.utcnow().isoformat()
                    }
                )

                logger.info(f"PDF form completed and uploaded: {upload_result.storage_path}")
                return upload_result.storage_path

            finally:
                # Clean up temporary files
                if os.path.exists(input_pdf_path):
                    os.remove(input_pdf_path)
                if os.path.exists(output_pdf_path):
                    os.remove(output_pdf_path)

        except Exception as e:
            logger.error(f"Failed to complete PDF form: {str(e)}")
            raise Exception(f"PDF form completion failed: {str(e)}")

    def get_et3_form_fields(self, claim: Claim) -> Dict[str, Any]:
        """
        Generate ET3 response form field values from claim data.
        
        Args:
            claim: Claim model instance
            
        Returns:
            Dict[str, Any]: Dictionary of form field names and values
        """
        # Extract data from claim or use dummy data where information is not available
        return {
            # Case Information
            "case_number": claim.case_number or "ET/1234567/2024",
            "claimant_name": claim.claimant_name or "Unknown Claimant",
            
            # Respondent (Client) Information
            "respondent_name": claim.client_name or "ABC Limited",
            "respondent_address": self._get_dummy_address(),
            "respondent_postcode": "SW1A 1AA",  # Dummy postcode
            "company_number": "12345678",  # Dummy company number
            "employer_type": "Limited Company",
            "respondent_contact_name": "HR Manager",  # Dummy contact
            "respondent_phone_number": "020 7123 4567",  # Dummy phone
            "respondent_mobile_number": "07700 900123",  # Dummy mobile
            "respondent_email": "hr@company.com",  # Dummy email
            "respondent_contact_email": "/yes_email",  # Prefer email contact
            "respondent_video_hearing": "/yes_video",  # Accept video hearings
            "respondent_phone_hearing": "/yes_phone_hearing",  # Accept phone hearings
            "respondent_employment_number": "50",  # Dummy employee count
            "org_greater_one_site_yes": "/yes_one_site",  # Multiple sites
            "respondent_employment_number_place": "25",  # Employees at this location
            
            # Representative Information (Legal Representative)
            "representative_name": "Smith & Partners Solicitors",
            "representative_organisation": "Smith & Partners LLP",
            "representative_address": self._get_dummy_rep_address(),
            "representative_postcode": "EC1A 1BB",
            "representative_phone_number": "020 7987 6543",
            "representative_mobile_number": "07700 900456",
            "representative_reference": claim.case_id or "SP2024001",
            "representative_email": "legal@smithpartners.com",
            
            # Additional fields that might be needed
            "case_type": claim.case_type or "Unfair Dismissal",
            "settlement_estimate": claim.settlement_estimate or "£10,000 - £25,000",
            "filed_date": claim.filed_date.strftime("%d/%m/%Y") if claim.filed_date else datetime.now().strftime("%d/%m/%Y"),
            "response_date": datetime.now().strftime("%d/%m/%Y"),
            
            # Boolean checkboxes (ET3 specific format)
            "title_mr": None,  # Not specified in current model
            "title_mrs": None,
            "title_miss": None,
            "title_ms": None,
            "accept_jurisdiction": "/yes_jurisdiction",  # Accept tribunal jurisdiction
            "contest_claim": "/yes_contest",  # Contest the claim
        }

    def get_grounds_of_resistance_content(self, claim: Claim) -> str:
        """
        Generate grounds of resistance document content.
        
        Args:
            claim: Claim model instance
            
        Returns:
            str: Formatted grounds of resistance content
        """
        case_summary = claim.case_summary or "No case summary available"
        case_type = claim.case_type or "Employment Dispute"
        
        return f"""
GROUNDS OF RESISTANCE

Case Number: {claim.case_id}
Claimant: {claim.claimant_name}
Respondent: {claim.client_name}
Case Type: {case_type}

SUMMARY OF RESPONDENT'S CASE:

{case_summary}

GROUNDS FOR RESISTANCE:

1. JURISDICTION
   The Respondent accepts the jurisdiction of the Employment Tribunal.

2. FACTUAL DISPUTES
   The Respondent disputes the following facts as alleged by the Claimant:
   - [To be detailed based on specific case facts]

3. LEGAL ARGUMENTS
   The Respondent contends that:
   - The claim is without merit and should be dismissed
   - [Additional legal arguments to be added based on case analysis]

4. PROCEDURAL MATTERS
   The Respondent requests:
   - Full disclosure of all relevant documents
   - Witness statements to be exchanged
   - Case management directions as appropriate

This response is served in accordance with the Employment Tribunals Rules of Procedure.

Date: {datetime.now().strftime("%d %B %Y")}
Respondent's Representative: Smith & Partners Solicitors
        """.strip()

    def get_court_bundle_structure(self, claim: Claim) -> Dict[str, Any]:
        """
        Generate court bundle structure and content list.
        
        Args:
            claim: Claim model instance
            
        Returns:
            Dict[str, Any]: Court bundle structure
        """
        return {
            "case_info": {
                "case_number": claim.case_id,
                "claimant": claim.claimant_name,
                "respondent": claim.client_name,
                "case_type": claim.case_type
            },
            "sections": [
                {
                    "section": "A",
                    "title": "Pleadings",
                    "documents": [
                        "ET1 - Claim Form",
                        "ET3 - Response Form",
                        "Grounds of Resistance"
                    ]
                },
                {
                    "section": "B", 
                    "title": "Correspondence",
                    "documents": [
                        "ACAS Early Conciliation Certificate",
                        "Tribunal Correspondence",
                        "Inter-Party Correspondence"
                    ]
                },
                {
                    "section": "C",
                    "title": "Witness Statements",
                    "documents": [
                        "Claimant's Witness Statement",
                        "Respondent's Witness Statements"
                    ]
                },
                {
                    "section": "D",
                    "title": "Documents",
                    "documents": [
                        "Contract of Employment",
                        "Personnel Records",
                        "Policies and Procedures",
                        "Relevant Correspondence"
                    ]
                }
            ],
            "total_pages": "TBC",
            "prepared_by": "Smith & Partners Solicitors",
            "date_prepared": datetime.now().strftime("%d %B %Y")
        }

    async def generate_response_form(self, claim: Claim) -> str:
        """Generate ET3 Response Form for the claim."""
        field_values = self.get_et3_form_fields(claim)
        template_path = "templates/ET3_template.pdf"  # Path to ET3 template
        output_filename = f"ET3_Response_{claim.case_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        return await self.complete_pdf_form_fields(
            template_path=template_path,
            output_filename=output_filename,
            field_values=field_values,
            case_id=claim.case_id
        )

    async def _generate_legal_arguments_with_ai(self, claim: Claim, chronology_events: list) -> dict:
        """Use AI to generate factual disputes and legal arguments."""
        if not self.openai_client:
            return None
        
        try:
            # Prepare chronology summary
            chronology_summary = ""
            if chronology_events:
                chronology_summary = "\n".join([
                    f"- {event.event_date.strftime('%d %B %Y') if event.event_date else 'Unknown date'}: {event.title}"
                    for event in chronology_events[:10]  # Limit to first 10 events
                ])
            
            prompt = f"""
You are a legal expert drafting a Grounds of Resistance document for an Employment Tribunal case in the UK.

Case Details:
- Case ID: {claim.case_id}
- Case Type: {claim.case_type or 'Employment Dispute'}
- Claimant: {claim.claimant_name}
- Respondent: {claim.client_name}
- Case Summary: {claim.case_summary or 'No summary available'}

Key Chronology Events:
{chronology_summary or 'No chronology available'}

Key Facts from Analysis:
{', '.join(claim.key_facts) if claim.key_facts else 'No key facts available'}

Relevant Laws:
{', '.join(claim.relevant_laws) if claim.relevant_laws else 'No laws identified'}

Please generate TWO sections for the Grounds of Resistance:

1. FACTUAL DISPUTES: List 3-5 specific factual disputes from the Respondent's perspective, challenging the Claimant's allegations
2. LEGAL ARGUMENTS: List 3-5 legal arguments explaining why the claim should be dismissed or reduced

Return your response in JSON format:
{{
    "factual_disputes": [
        "First factual dispute",
        "Second factual dispute",
        "Third factual dispute"
    ],
    "legal_arguments": [
        "First legal argument",
        "Second legal argument",
        "Third legal argument"
    ]
}}

Be professional, specific, and based on UK Employment law. Each point should be a complete sentence.
"""
            
            response = await self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert UK employment solicitor drafting legal documents for Employment Tribunal cases. Provide professional, legally sound responses."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse JSON response
            import json
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = ai_response[json_start:json_end]
                return json.loads(json_str)
            
            return None
            
        except Exception as e:
            logger.error(f"AI generation of legal arguments failed: {e}")
            return None
    
    async def generate_grounds_of_resistance(self, claim: Claim, db: Session) -> str:
        """Generate Grounds of Resistance document as a formatted Word document."""
        if not DOCX_AVAILABLE:
            raise Exception("python-docx library not available")
        
        # Create Word document
        doc = Document()
        
        # Set up document styling
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)
        
        # Title
        title = doc.add_paragraph()
        title_run = title.add_run("GROUNDS OF RESISTANCE")
        title_run.bold = True
        title_run.font.size = Pt(16)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()  # Spacing
        
        # Case details
        case_type = claim.case_type or "Employment Dispute"
        doc.add_paragraph(f"Case Number: {claim.case_number}")
        doc.add_paragraph(f"Claimant: {claim.claimant_name}")
        doc.add_paragraph(f"Respondent: {claim.client_name}")
        doc.add_paragraph(f"Case Type: {case_type}")
        doc.add_paragraph()  # Spacing
        
        # Summary section
        summary_heading = doc.add_paragraph()
        summary_heading_run = summary_heading.add_run("SUMMARY OF RESPONDENT'S CASE:")
        summary_heading_run.bold = True
        summary_heading_run.font.size = Pt(12)
        
        case_summary = claim.case_summary or "No case summary available"
        summary_para = doc.add_paragraph(case_summary)
        summary_para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        doc.add_paragraph()  # Spacing
        
        # Chronology section
        chronology_events = db.query(ChronologyEvent).filter(
            ChronologyEvent.case_id == claim.case_id
        ).order_by(ChronologyEvent.event_date.asc()).all()
        
        if chronology_events:
            chronology_heading = doc.add_paragraph()
            chronology_heading_run = chronology_heading.add_run("CHRONOLOGY OF EVENTS:")
            chronology_heading_run.bold = True
            chronology_heading_run.font.size = Pt(12)
            doc.add_paragraph()  # Spacing
            
            for event in chronology_events:
                # Event date and title - smaller and more compact
                event_para = doc.add_paragraph()
                event_para.paragraph_format.space_after = Pt(2)  # Minimal spacing after
                date_str = event.event_date.strftime("%d %B %Y") if event.event_date else "Date unknown"
                event_title_run = event_para.add_run(f"{date_str} - {event.title}")
                event_title_run.bold = True
                event_title_run.font.size = Pt(10)  # Smaller font
                
                # Event description
                if event.description:
                    desc_para = doc.add_paragraph(event.description)
                    desc_para.paragraph_format.left_indent = Inches(0.3)
                    desc_para.paragraph_format.space_after = Pt(2)  # Minimal spacing
                    desc_para.runs[0].font.size = Pt(10)  # Match title size
                
                # Event metadata (type, participants, location)
                metadata_parts = []
                if event.event_type:
                    metadata_parts.append(f"Type: {event.event_type}")
                if event.participants:
                    metadata_parts.append(f"Participants: {', '.join(event.participants)}")
                if event.location:
                    metadata_parts.append(f"Location: {event.location}")
                
                if metadata_parts:
                    metadata_para = doc.add_paragraph(" | ".join(metadata_parts))
                    metadata_para.paragraph_format.left_indent = Inches(0.3)
                    metadata_para.paragraph_format.space_after = Pt(6)  # Small spacing between events
                    metadata_run = metadata_para.runs[0]
                    metadata_run.font.size = Pt(8)  # Smaller metadata
                    metadata_run.font.color.rgb = RGBColor(100, 100, 100)
                else:
                    # If no metadata, add small spacing after description
                    if event.description:
                        desc_para.paragraph_format.space_after = Pt(6)
        
        # Generate AI-powered legal arguments
        ai_arguments = await self._generate_legal_arguments_with_ai(claim, chronology_events)
        
        # Grounds for resistance heading
        grounds_heading = doc.add_paragraph()
        grounds_heading_run = grounds_heading.add_run("GROUNDS FOR RESISTANCE:")
        grounds_heading_run.bold = True
        grounds_heading_run.font.size = Pt(12)
        doc.add_paragraph()  # Spacing
        
        # Section 1: Jurisdiction
        section1 = doc.add_paragraph()
        section1_title = section1.add_run("1. JURISDICTION")
        section1_title.bold = True
        section1_title.font.size = Pt(11)
        doc.add_paragraph("The Respondent accepts the jurisdiction of the Employment Tribunal.")
        doc.add_paragraph()  # Spacing
        
        # Section 2: Factual disputes (AI-generated or fallback)
        section2 = doc.add_paragraph()
        section2_title = section2.add_run("2. FACTUAL DISPUTES")
        section2_title.bold = True
        section2_title.font.size = Pt(11)
        doc.add_paragraph("The Respondent disputes the following facts as alleged by the Claimant:")
        
        if ai_arguments and ai_arguments.get('factual_disputes'):
            for dispute in ai_arguments['factual_disputes']:
                doc.add_paragraph(dispute, style='List Bullet')
        else:
            doc.add_paragraph("[To be detailed based on specific case facts]", style='List Bullet')
        
        doc.add_paragraph()  # Spacing
        
        # Section 3: Legal arguments (AI-generated or fallback)
        section3 = doc.add_paragraph()
        section3_title = section3.add_run("3. LEGAL ARGUMENTS")
        section3_title.bold = True
        section3_title.font.size = Pt(11)
        doc.add_paragraph("The Respondent contends that:")
        
        if ai_arguments and ai_arguments.get('legal_arguments'):
            for argument in ai_arguments['legal_arguments']:
                doc.add_paragraph(argument, style='List Bullet')
        else:
            doc.add_paragraph("The claim is without merit and should be dismissed", style='List Bullet')
            doc.add_paragraph("[Additional legal arguments to be added based on case analysis]", style='List Bullet')
        
        doc.add_paragraph()  # Spacing
        
        # Section 4: Procedural matters
        section4 = doc.add_paragraph()
        section4_title = section4.add_run("4. PROCEDURAL MATTERS")
        section4_title.bold = True
        section4_title.font.size = Pt(11)
        doc.add_paragraph("The Respondent requests:")
        doc.add_paragraph("Full disclosure of all relevant documents", style='List Bullet')
        doc.add_paragraph("Witness statements to be exchanged", style='List Bullet')
        doc.add_paragraph("Case management directions as appropriate", style='List Bullet')
        doc.add_paragraph()  # Spacing
        
        # Footer
        doc.add_paragraph("This response is served in accordance with the Employment Tribunals Rules of Procedure.")
        doc.add_paragraph()  # Spacing
        doc.add_paragraph(f"Date: {datetime.now().strftime('%d %B %Y')}")
        doc.add_paragraph("Respondent's Representative: Smith & Partners Solicitors")
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
            doc.save(tmp_file.name)
            tmp_file.seek(0)
            
            # Read the file content
            with open(tmp_file.name, 'rb') as f:
                file_content = f.read()
            
            # Clean up temp file
            os.unlink(tmp_file.name)
        
        # Upload to Firebase
        filename = f"Grounds_of_Resistance_{claim.case_id}_{datetime.now().strftime('%Y%m%d')}.docx"
        upload_result = await self.firebase_service.upload_file(
            file_content=file_content,
            filename=filename,
            case_id=claim.case_id,
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            metadata={
                'document_type': 'grounds_of_resistance',
                'generated_at': datetime.utcnow().isoformat()
            }
        )
        
        return upload_result.storage_path

    async def generate_court_bundle(self, claim: Claim) -> str:
        """Generate Court Bundle structure document."""
        bundle_structure = self.get_court_bundle_structure(claim)
        
        # Convert to formatted text
        content = f"""
COURT BUNDLE

Case Number: {bundle_structure['case_info']['case_number']}
Claimant: {bundle_structure['case_info']['claimant']}
Respondent: {bundle_structure['case_info']['respondent']}
Case Type: {bundle_structure['case_info']['case_type']}

BUNDLE CONTENTS:

"""
        
        for section in bundle_structure['sections']:
            content += f"\nSECTION {section['section']} - {section['title'].upper()}\n"
            content += "-" * 40 + "\n"
            for doc in section['documents']:
                content += f"• {doc}\n"
        
        content += f"\nTotal Pages: {bundle_structure['total_pages']}\n"
        content += f"Prepared By: {bundle_structure['prepared_by']}\n"
        content += f"Date Prepared: {bundle_structure['date_prepared']}\n"
        
        filename = f"Court_Bundle_{claim.case_id}_{datetime.now().strftime('%Y%m%d')}.txt"
        
        # Upload as text file to Firebase
        upload_result = await self.firebase_service.upload_file(
            file_content=content.encode('utf-8'),
            filename=filename,
            case_id=claim.case_id,
            content_type='text/plain',
            metadata={
                'document_type': 'court_bundle',
                'generated_at': datetime.utcnow().isoformat()
            }
        )
        
        return upload_result.storage_path

    def _get_dummy_address(self) -> str:
        """Return a dummy address for respondent."""
        return "123 Business Park\nCommercial Road\nLondon"
        
    def _get_dummy_rep_address(self) -> str:
        """Return a dummy address for legal representative."""
        return "Legal House\n456 Solicitor Street\nLondon"

# Global service instance
document_generator_service = DocumentGeneratorService()