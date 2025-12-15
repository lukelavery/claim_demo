"""
Bundle Generation Service

This service contains the core logic for generating court document bundles.
It can be used in web applications or other contexts independent of the GUI.

Usage:
    service = BundleGenerationService(input_path="/path/to/bundle")
    service.generate_bundle(output_path="/path/to/output.pdf")
"""

import os
import re
import tempfile
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Iterable, Optional, Tuple

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTPage, LTTextBoxHorizontal
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
from PyPDF2.generic import RectangleObject, AnnotationBuilder, Fit
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table as RLTable, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


# Exceptions
class BundleError(Exception):
    """Raised when there's an error processing the bundle."""
    pass


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


# Data Models
class BundleSection:
    """Represents a section in the bundle (e.g., 'A. Court Documents')."""
    
    def __init__(self, section_path: str):
        self.dir_name = os.path.basename(section_path)
        self.section, self.name = self._parse_section_name()
        self.path = section_path
    
    def _parse_section_name(self) -> Tuple[str, str]:
        """Parse section letter and name from directory name."""
        for i, char in enumerate(self.dir_name):
            if char == '.' and i + 1 < len(self.dir_name) and self.dir_name[i + 1] == ' ':
                return self.dir_name[:i], self.dir_name[i + 2:]
        raise ValidationError(
            f"Section name '{self.dir_name}' is formatted incorrectly. "
            f"Expected format: 'A. Section Name'"
        )


class BundleEntry:
    """Represents a single document entry in the bundle."""
    
    def __init__(self, entry_path: str, tab: int):
        self.path = entry_path
        self.tab = tab
        self.file_name = os.path.basename(entry_path)
        
        # Validate file name format: YYYY.MM.DD - Document Name.pdf
        if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2} - .+\.pdf", self.file_name):
            raise ValidationError(
                f"Entry name '{self.file_name}' is formatted incorrectly. "
                f"Expected format: 'YYYY.MM.DD - Document Name.pdf'"
            )
        
        self.date = self._extract_date()
        self.name = self._extract_name()
        self.page_count = len(PdfReader(self.path).pages)
    
    def _extract_date(self) -> date:
        """Extract date from filename."""
        date_str = self.file_name[:10]
        year = int(date_str[:4])
        month = int(date_str[5:7])
        day = int(date_str[8:])
        return date(year, month, day)
    
    def _extract_name(self) -> str:
        """Extract document name from filename."""
        # Remove date prefix (13 chars) and .pdf extension (4 chars)
        return self.file_name[13:-4]


class TextObject:
    """Represents a horizontal text box in a PDF file."""
    
    def __init__(self, text: str, x1: float, y1: float, x2: float, y2: float, page: int):
        self.text = text
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.page = page


class LineObject:
    """Represents a line of text in a PDF file."""
    
    def __init__(self, y1: float, text_objects: List[TextObject], page: Optional[int] = None):
        self.text_objects = text_objects
        self.y1 = y1
        self.compiled_text = ' '.join(obj.text for obj in text_objects) + ' '
        self.page = page


# Core Service Classes
class IndexGenerator:
    """Handles index document generation and manipulation."""
    
    def __init__(self, bundle_data: Dict[BundleSection, List[BundleEntry]], 
                 template_path: Optional[str] = None):
        self.bundle_data = bundle_data
        self.headings = ('No.', 'Document', 'Date', 'Page No.')
        
        # Use template if provided, otherwise create blank document
        if template_path and os.path.isfile(template_path):
            self.doc = Document(template_path)
        else:
            self.doc = Document()
        
        self.table = self._find_or_create_table()
        self.doc_path = None
        self.pdf_path = None
    
    def _find_or_create_table(self) -> Table:
        """Find existing table with correct headings or create new one."""
        # Try to find existing table with correct headings
        for table in self.doc.tables:
            if len(table.rows) > 0:
                first_row_text = tuple(cell.text for cell in table.row_cells(0))
                if first_row_text == self.headings:
                    return table
        
        # Create new table if not found
        table = self.doc.add_table(rows=1, cols=4)
        table.style = 'Table Grid'
        
        # Set headings
        heading_cells = table.rows[0].cells
        for i, heading in enumerate(self.headings):
            heading_cells[i].text = heading
        
        return table
    
    def _add_text_to_cell(self, cell: _Cell, text: str, alignment: Optional[str] = None):
        """Set text in a table cell with formatting."""
        cell.text = text
        para = cell.paragraphs[0]
        para_fmt = para.paragraph_format
        para_fmt.space_before = 76200
        para_fmt.space_after = 76200
        
        if alignment == 'centre':
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    def _add_section_header(self, section: BundleSection):
        """Add a header row for a section."""
        row = self.table.add_row()
        cells = row.cells
        
        # Set grey background for header
        for cell in cells:
            shading_elm = OxmlElement('w:shd')
            shading_elm.set(qn('w:fill'), "D5D5D5")
            cell._tc.get_or_add_tcPr().append(shading_elm)
        
        self._add_text_to_cell(cells[0], f"{section.section}.")
        self._add_text_to_cell(cells[1], section.name)
    
    def _add_entry_row(self, entry: BundleEntry):
        """Add a row for a document entry."""
        row = self.table.add_row()
        cells = row.cells
        
        self._add_text_to_cell(cells[0], f"{entry.tab}.")
        self._add_text_to_cell(cells[1], entry.name)
        self._add_text_to_cell(cells[2], str(entry.date))
    
    def populate_table(self):
        """Populate the table with sections and entries."""
        for section, entries in self.bundle_data.items():
            self._add_section_header(section)
            for entry in entries:
                self._add_entry_row(entry)
    
    def add_page_numbers(self, index_page_count: int):
        """Add page numbers to the index table."""
        entry_row = 2  # Start after heading and first section
        page_offset = index_page_count
        
        for section, entries in self.bundle_data.items():
            for entry in entries:
                entry_cell = self.table.rows[entry_row].cells[3]
                
                if entry.page_count > 1:
                    page_range = f"{page_offset + 1} - {page_offset + entry.page_count}"
                    self._add_text_to_cell(entry_cell, page_range, 'centre')
                else:
                    self._add_text_to_cell(entry_cell, str(page_offset + 1), 'centre')
                
                page_offset += entry.page_count
                entry_row += 1
            
            entry_row += 1  # Skip section header row
    
    def save_docx(self, output_path: str):
        """Save the index as a Word document."""
        self.doc.save(output_path)
        self.doc_path = output_path
    
    def convert_to_pdf(self, output_path: str):
        """Convert the table data to PDF using reportlab."""
        if not self.table:
            raise BundleError("No table data to convert")
        
        # Create PDF with reportlab
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        elements = []
        
        # Add title
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        title = Paragraph("Court Bundle Index", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Convert table data to reportlab format
        table_data = []
        
        # Add headers
        table_data.append([cell.text for cell in self.table.rows[0].cells])
        
        # Add data rows
        for row in self.table.rows[1:]:
            table_data.append([cell.text for cell in row.cells])
        
        # Create table with styling
        t = RLTable(table_data, colWidths=[0.7*inch, 3.5*inch, 1.2*inch, 1.3*inch])
        
        # Apply table style
        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D5D5D5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),  # No. column centered
            ('ALIGN', (3, 0), (3, -1), 'CENTER'),  # Page No. column centered
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ])
        
        # Add section header styling (gray background rows without numbers)
        for i, row in enumerate(table_data[1:], 1):
            # Section headers end with "."
            if row[0].endswith('.') and not row[0][0].isdigit():
                table_style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#D5D5D5'))
                table_style.add('FONTNAME', (0, i), (-1, i), 'Helvetica-Bold')
        
        t.setStyle(table_style)
        elements.append(t)
        
        # Build PDF
        doc.build(elements)
        self.pdf_path = output_path
    
    def get_page_count(self) -> int:
        """Get the number of pages in the PDF index."""
        if not self.pdf_path:
            raise BundleError("Index has not been converted to PDF yet")
        
        return len(PdfReader(self.pdf_path).pages)


class DocumentProcessor:
    """Handles PDF document merging, pagination, and hyperlinking."""
    
    def __init__(self, bundle_data: Dict[BundleSection, List[BundleEntry]]):
        self.bundle_data = bundle_data
        self.merged_reader = None
    
    def get_all_entry_paths(self) -> List[str]:
        """Get paths to all document entries in order."""
        paths = []
        for entries in self.bundle_data.values():
            for entry in entries:
                paths.append(entry.path)
        return paths
    
    def get_all_entries(self) -> List[BundleEntry]:
        """Get all document entries in order."""
        entries = []
        for entry_list in self.bundle_data.values():
            entries.extend(entry_list)
        return entries
    
    def merge_documents(self, index_pdf_path: str, output_path: str):
        """Merge index and all documents into a single PDF."""
        merger = PdfMerger()
        
        # Add index first
        merger.append(index_pdf_path)
        
        # Add all documents
        for entry_path in self.get_all_entry_paths():
            merger.append(entry_path)
        
        merger.write(output_path)
        merger.close()
        
        # Store reader for pagination
        self.merged_reader = PdfReader(output_path)
    
    def add_pagination(self, merged_pdf_path: str, output_path: str):
        """Add page numbers to the merged document."""
        if not self.merged_reader:
            self.merged_reader = PdfReader(merged_pdf_path)
        
        # Generate overlay PDF with page numbers
        temp_overlay = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_overlay.close()
        
        try:
            self._generate_page_number_overlay(temp_overlay.name)
            self._apply_page_numbers(temp_overlay.name, output_path)
        finally:
            if os.path.exists(temp_overlay.name):
                os.unlink(temp_overlay.name)
    
    def _generate_page_number_overlay(self, output_path: str):
        """Generate a PDF with page numbers."""
        c = canvas.Canvas(output_path)
        
        for i, page in enumerate(self.merged_reader.pages):
            _, y1, x2, y2 = page.mediabox
            
            page_num = i + 1
            c.setFont('Helvetica-Bold', 15)
            c.drawString(x2 - 30, y1 + 20, str(page_num))
            c.setPageSize((x2, y2))
            c.showPage()
        
        c.save()
    
    def _apply_page_numbers(self, overlay_path: str, output_path: str):
        """Overlay page numbers onto the merged document."""
        overlay_reader = PdfReader(overlay_path)
        writer = PdfWriter()
        
        for i, content_page in enumerate(self.merged_reader.pages):
            overlay_page = overlay_reader.pages[i]
            mediabox = content_page.mediabox
            content_page.merge_page(overlay_page)
            content_page.mediabox = mediabox
            writer.add_page(content_page)
        
        with open(output_path, 'wb') as f:
            writer.write(f)
    
    def add_hyperlinks(self, index_pdf_path: str, paginated_pdf_path: str, 
                       output_path: str, index_page_count: int):
        """Add clickable hyperlinks from index to documents."""
        # Extract text boxes from index
        text_boxes = self._extract_text_boxes(index_pdf_path)
        
        # Group into lines
        line_objects = self._group_into_lines(text_boxes)
        
        # Match lines to entries
        matched_lines = self._match_lines_to_entries(line_objects)
        
        # Add links to PDF
        self._insert_hyperlinks(paginated_pdf_path, output_path, matched_lines, index_page_count)
    
    def _extract_text_boxes(self, pdf_path: str) -> List[TextObject]:
        """Extract text boxes from PDF using pdfminer."""
        text_objects = []
        current_page = -1
        
        def extract_from_layout(layout_obj: Any, page_num: int):
            if isinstance(layout_obj, Iterable):
                for item in layout_obj:
                    if isinstance(item, LTPage):
                        extract_from_layout(item, page_num)
                    elif isinstance(item, LTTextBoxHorizontal):
                        x1, y1, x2, y2 = item.bbox
                        text = item.get_text().strip()
                        text_objects.append(TextObject(text, x1, y1, x2, y2, page_num))
                    else:
                        extract_from_layout(item, page_num)
        
        pages = extract_pages(Path(pdf_path).expanduser())
        for page_num, page in enumerate(pages):
            extract_from_layout(page, page_num)
        
        return text_objects
    
    def _group_into_lines(self, text_objects: List[TextObject]) -> List[LineObject]:
        """Group text boxes into lines based on y-coordinate."""
        # Sort by page and y-coordinate
        text_objects.sort(key=lambda x: (x.page, -x.y1))
        
        # Group by y-coordinate
        y_groups = {}
        for obj in text_objects:
            y = obj.y1
            if y not in y_groups:
                y_groups[y] = []
            y_groups[y].append(obj)
        
        # Create line objects
        return [LineObject(y, objects) for y, objects in y_groups.items()]
    
    def _match_lines_to_entries(self, line_objects: List[LineObject]) -> List[LineObject]:
        """Match line objects to bundle entries."""
        matched_lines = []
        entries = self.get_all_entries()
        remaining_entries = entries.copy()
        
        for line in line_objects:
            for entry in entries:
                if entry in remaining_entries and entry.name in line.compiled_text:
                    line.page = entry.page_count
                    matched_lines.append(line)
                    remaining_entries.remove(entry)
                    break
        
        return matched_lines
    
    def _insert_hyperlinks(self, input_pdf_path: str, output_path: str, 
                          line_objects: List[LineObject], index_page_count: int):
        """Insert hyperlinks into the PDF using PyPDF2 3.0 AnnotationBuilder."""
        import logging
        
        logger = logging.getLogger(__name__)
        
        with open(input_pdf_path, 'rb') as f:
            reader = PdfReader(f)
            writer = PdfWriter()
            
            # Add all pages
            for page in reader.pages:
                writer.add_page(page)
            
            # Add links - destination starts after index pages
            destination_page = index_page_count
            
            logger.info(f"Adding hyperlinks to index. Index page count: {index_page_count}")
            logger.info(f"Processing {len(line_objects)} line objects for hyperlinks")
            
            for line in line_objects:
                for text_obj in line.text_objects:
                    try:
                        # Use PyPDF2 3.0 AnnotationBuilder.link API
                        rect = RectangleObject([text_obj.x1, text_obj.y1, text_obj.x2, text_obj.y2])
                        annotation = AnnotationBuilder.link(
                            rect=rect,
                            target_page_index=destination_page,  # 0-indexed destination page
                            fit=Fit.fit()  # Fit object for displaying the destination page
                        )
                        writer.add_annotation(
                            page_number=text_obj.page,  # 0-indexed source page
                            annotation=annotation
                        )
                        logger.debug(f"Added link from page {text_obj.page} to page {destination_page}")
                    except Exception as e:
                        logger.warning(f"Failed to add hyperlink: {e}")
                
                destination_page += line.page
            
            logger.info(f"Successfully added hyperlinks to {len(line_objects)} entries")
            
            # Write output
            with open(output_path, 'wb') as out_f:
                writer.write(out_f)


# Main Service Class
class BundleGenerationService:
    """
    Main service for generating court document bundles.
    
    This service orchestrates the entire bundle generation process:
    1. Validates input directory structure
    2. Parses sections and entries
    3. Generates index
    4. Merges documents
    5. Adds pagination
    6. Creates hyperlinks
    
    Example:
        service = BundleGenerationService("/path/to/bundle")
        service.generate_bundle("/path/to/output/bundle.pdf")
    """
    
    def __init__(self, input_path: str, index_template_path: Optional[str] = None):
        """
        Initialize the bundle generation service.
        
        Args:
            input_path: Path to directory containing bundle files
            index_template_path: Optional path to index template Word document
        """
        self.input_path = self._validate_input_path(input_path)
        self.index_template_path = index_template_path or self._find_template()
        self.bundle_data = self._parse_bundle_structure()
    
    def _validate_input_path(self, path: str) -> str:
        """Validate that input path exists and is a directory."""
        if not path:
            raise ValidationError("Input path cannot be empty")
        
        if not os.path.isdir(path):
            raise ValidationError(f"Input path does not exist or is not a directory: {path}")
        
        return path
    
    def _find_template(self) -> Optional[str]:
        """Look for index_template.docx in input directory."""
        template_path = os.path.join(self.input_path, 'index_template.docx')
        return template_path if os.path.isfile(template_path) else None
    
    def _parse_bundle_structure(self) -> Dict[BundleSection, List[BundleEntry]]:
        """
        Parse the directory structure to extract sections and entries.
        
        Returns:
            Dictionary mapping sections to their entries
        """
        bundle_data = {}
        tab_counter = 1
        
        # Get all subdirectories
        for item in sorted(os.listdir(self.input_path)):
            item_path = os.path.join(self.input_path, item)
            
            # Skip files, only process directories
            if not os.path.isdir(item_path):
                continue
            
            # Create section
            section = BundleSection(item_path)
            entries = []
            
            # Process all PDF files in section
            for filename in sorted(os.listdir(item_path)):
                file_path = os.path.join(item_path, filename)
                
                # Only process PDF files
                if os.path.isfile(file_path) and filename.lower().endswith('.pdf'):
                    entry = BundleEntry(file_path, tab_counter)
                    entries.append(entry)
                    tab_counter += 1
            
            if entries:
                bundle_data[section] = entries
        
        if not bundle_data:
            raise ValidationError("No valid sections found in input directory")
        
        return bundle_data
    
    def get_bundle_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the bundle structure.
        
        Returns:
            Dictionary with bundle statistics
        """
        total_entries = sum(len(entries) for entries in self.bundle_data.values())
        total_pages = sum(
            entry.page_count 
            for entries in self.bundle_data.values() 
            for entry in entries
        )
        
        return {
            'section_count': len(self.bundle_data),
            'entry_count': total_entries,
            'total_pages': total_pages,
            'sections': [
                {
                    'section': section.section,
                    'name': section.name,
                    'entry_count': len(entries)
                }
                for section, entries in self.bundle_data.items()
            ]
        }
    
    def generate_bundle(self, output_path: str, progress_callback: Optional[callable] = None) -> str:
        """
        Generate the complete bundle PDF.
        
        Args:
            output_path: Path where the final bundle PDF should be saved
            progress_callback: Optional callback function(percentage: int) for progress updates
        
        Returns:
            Path to the generated bundle PDF
        """
        # Create temporary directory for intermediate files
        with tempfile.TemporaryDirectory() as temp_dir:
            # Define temporary file paths
            index_docx_path = os.path.join(temp_dir, "index.docx")
            index_pdf_path = os.path.join(temp_dir, "index.pdf")
            merged_path = os.path.join(temp_dir, "merged.pdf")
            paginated_path = os.path.join(temp_dir, "paginated.pdf")
            
            # Step 1: Generate index (0-33%)
            if progress_callback:
                progress_callback(10)
            
            index_gen = IndexGenerator(self.bundle_data, self.index_template_path)
            index_gen.populate_table()
            index_gen.save_docx(index_docx_path)
            index_gen.convert_to_pdf(index_pdf_path)
            
            if progress_callback:
                progress_callback(33)
            
            # Step 2: Add page numbers to index (33-50%)
            index_page_count = index_gen.get_page_count()
            index_gen.add_page_numbers(index_page_count)
            index_gen.save_docx(index_docx_path)
            index_gen.convert_to_pdf(index_pdf_path)
            
            if progress_callback:
                progress_callback(50)
            
            # Step 3: Merge documents (50-70%)
            doc_processor = DocumentProcessor(self.bundle_data)
            doc_processor.merge_documents(index_pdf_path, merged_path)
            
            if progress_callback:
                progress_callback(70)
            
            # Step 4: Add pagination (70-85%)
            doc_processor.add_pagination(merged_path, paginated_path)
            
            if progress_callback:
                progress_callback(85)
            
            # Step 5: Add hyperlinks (85-100%)
            doc_processor.add_hyperlinks(
                index_pdf_path, 
                paginated_path, 
                output_path,
                index_page_count
            )
            
            if progress_callback:
                progress_callback(100)
        
        return output_path


# Convenience function for simple usage
def generate_bundle(input_path: str, output_path: str, 
                   index_template_path: Optional[str] = None,
                   progress_callback: Optional[callable] = None) -> str:
    """
    Convenience function to generate a bundle in one call.
    
    Args:
        input_path: Path to directory containing bundle files
        output_path: Path where the final bundle PDF should be saved
        index_template_path: Optional path to index template Word document
        progress_callback: Optional callback function(percentage: int) for progress updates
    
    Returns:
        Path to the generated bundle PDF
    
    Example:
        generate_bundle(
            input_path="/path/to/bundle",
            output_path="/path/to/output.pdf",
            progress_callback=lambda p: print(f"Progress: {p}%")
        )
    """
    service = BundleGenerationService(input_path, index_template_path)
    return service.generate_bundle(output_path, progress_callback)
