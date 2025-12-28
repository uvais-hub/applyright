"""PDF generation utility for resumes using ReportLab."""

from io import BytesIO

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.utils.file_validator import get_safe_filename


class PDFGenerator:
    """Generate professional PDF resumes from text content."""

    def __init__(self) -> None:
        """Initialize PDF generator with custom styles."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self) -> None:
        """Set up custom styles for resume formatting."""
        # Only add custom styles if they don't exist yet
        if "ResumeTitle" not in self.styles:
            # Title style - for name/titles at the top
            self.styles.add(
                ParagraphStyle(
                    name="ResumeTitle",
                    parent=self.styles["Heading1"],
                    fontSize=16,
                    spaceAfter=12,
                    alignment=TA_CENTER,
                    textColor="#2C3E50",
                    fontName="Helvetica-Bold",
                )
            )

        if "SectionHeader" not in self.styles:
            # Section header style - for EXPERIENCE, EDUCATION, etc.
            self.styles.add(
                ParagraphStyle(
                    name="SectionHeader",
                    parent=self.styles["Heading2"],
                    fontSize=11,
                    spaceAfter=6,
                    spaceBefore=12,
                    textColor="#2C3E50",
                    fontName="Helvetica-Bold",
                    leading=14,
                )
            )

        if "Subsection" not in self.styles:
            # Subsection style - for company names, job titles
            self.styles.add(
                ParagraphStyle(
                    name="Subsection",
                    parent=self.styles["Heading3"],
                    fontSize=10,
                    spaceAfter=3,
                    spaceBefore=6,
                    textColor="#34495E",
                    fontName="Helvetica-Bold",
                    leading=12,
                )
            )

        if "ResumeBodyText" not in self.styles:
            # Body text style - for bullet points and descriptions
            self.styles.add(
                ParagraphStyle(
                    name="ResumeBodyText",
                    fontSize=9,
                    spaceAfter=4,
                    leading=12,
                    fontName="Helvetica",
                )
            )

        if "ContactInfo" not in self.styles:
            # Contact info style
            self.styles.add(
                ParagraphStyle(
                    name="ContactInfo",
                    parent=self.styles["Normal"],
                    fontSize=9,
                    spaceAfter=6,
                    alignment=TA_CENTER,
                    textColor="#7F8C8D",
                    fontName="Helvetica",
                    leading=11,
                )
            )

    def _parse_resume_content(self, content: str) -> list:
        """
        Parse resume content into structured elements.

        Args:
            content: Raw resume text content

        Returns:
            List of flowables for ReportLab
        """
        story = []
        lines = content.split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect all-caps section headers (EXPERIENCE, EDUCATION, etc.)
            if line.isupper() and len(line) < 50 and not line.endswith(":"):
                # Skip if it looks like a name line (usually shorter)
                if len(line.split()) <= 4 and not any(
                    word in line for word in ["EXPERIENCE", "EDUCATION", "SKILLS", "PROJECTS"]
                ):
                    # Might be a name, use as title
                    story.append(Paragraph(line, self.styles["ResumeTitle"]))
                else:
                    story.append(Paragraph(line, self.styles["SectionHeader"]))

            # Detect subsections (lines with special formatting)
            elif line.endswith(":"):
                story.append(Paragraph(line, self.styles["Subsection"]))

            # Detect bullet points
            elif line.startswith(("•", "-", "*", "o")):
                bullet_text = line[1:].strip()
                story.append(Paragraph(f"• {bullet_text}", self.styles["ResumeBodyText"]))

            # Detect contact info (lines with @, |, or phone-like patterns)
            elif "@" in line or "|" in line:
                story.append(Paragraph(line, self.styles["ContactInfo"]))

            # Regular body text
            else:
                story.append(Paragraph(line, self.styles["ResumeBodyText"]))

        return story

    def generate_resume_pdf(self, content: str, title: str = "Resume") -> BytesIO:
        """
        Generate a PDF from resume content.

        Args:
            content: The resume text content
            title: Title for the resume (used for filename)

        Returns:
            BytesIO buffer containing the PDF data
        """
        buffer = BytesIO()

        # Create document with standard margins
        doc = SimpleDocTemplate(
            buffer,
            pagesize=LETTER,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )

        # Build the story (document elements)
        story = self._parse_resume_content(content)

        # Build the PDF
        doc.build(story)

        # Reset buffer position for reading
        buffer.seek(0)
        return buffer

    def generate_download_filename(self, resume_title: str) -> str:
        """
        Generate a safe filename for download.

        Args:
            resume_title: The title of the resume

        Returns:
            Safe filename with .pdf extension
        """
        safe_name = get_safe_filename(resume_title)
        # get_safe_filename already adds .pdf
        return safe_name


# Singleton instance
pdf_generator = PDFGenerator()
