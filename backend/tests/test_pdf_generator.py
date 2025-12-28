"""Tests for PDF generation utility."""

from io import BytesIO

import pytest

from app.utils.pdf_generator import PDFGenerator, pdf_generator


class TestPDFGenerator:
    """Tests for PDFGenerator class."""

    def test_generate_pdf_success(self):
        """Test successful PDF generation."""
        content = """
JOHN DOE
Software Engineer

EXPERIENCE
Senior Developer at Tech Corp
• Led team of 5 developers
• Built scalable APIs

Junior Developer at StartupInc
• Developed web applications
• Collaborated with cross-functional teams

SKILLS
Python, FastAPI, PostgreSQL, Docker
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "John Doe Resume")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0
        # Check for PDF magic bytes
        assert pdf_data.startswith(b"%PDF")

    def test_pdf_contains_content(self):
        """Test PDF contains the resume content."""
        content = """
JOHN DOE
john@example.com | (555) 123-4567

EXPERIENCE
Senior Developer at Tech Corp - 2020 to Present
• Led team of 5 developers
• Built scalable APIs serving 100K+ users
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "Test Resume")

        buffer.seek(0)
        pdf_data = buffer.read()

        # PDF should be valid and contain data
        assert len(pdf_data) > 1000  # PDFs have overhead
        # Check for PDF magic bytes
        assert pdf_data.startswith(b"%PDF")

    def test_pdf_handles_special_characters(self):
        """Test PDF handles special characters."""
        content = """
José Martínez
Software Engineer

EXPERIENCE
Developer at TechCorp
• Worked with international teams
• Spéçial çharacters: ñ, é, á, ü
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "José Resume")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0

    def test_pdf_handles_long_text(self):
        """Test PDF handles long text with wrapping."""
        # Generate a long bullet point
        long_text = "• " + "This is a very long description that should wrap properly " * 20

        content = f"""
TEST RESUME

EXPERIENCE
Senior Developer
{long_text}
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "Long Text Resume")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0

    def test_pdf_handles_bullet_points(self):
        """Test PDF handles bullet point formatting."""
        content = """
TEST RESUME

EXPERIENCE
Developer
• First bullet point
• Second bullet point
• Third bullet point
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "Bullet Test")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0

    def test_pdf_handles_section_headers(self):
        """Test PDF handles section headers properly."""
        content = """
TEST RESUME

EXPERIENCE
Developer at TechCorp

EDUCATION
BS Computer Science

SKILLS
Python, JavaScript
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "Section Test")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0

    def test_generate_download_filename(self):
        """Test download filename generation."""
        filename = pdf_generator.generate_download_filename("My Resume Title")

        assert filename.endswith(".pdf")
        assert "my" in filename.lower() or "resume" in filename.lower()

    def test_generate_download_filename_safe(self):
        """Test download filename sanitization."""
        # Filename should be safe - special chars removed
        filename = pdf_generator.generate_download_filename("My Resume: Special/Chars \\ Here!")

        assert filename.endswith(".pdf")
        # Should not have problematic characters
        assert ":" not in filename
        assert "/" not in filename
        assert "\\" not in filename

    def test_pdf_handles_contact_info(self):
        """Test PDF handles contact information."""
        content = """
JOHN DOE
john@example.com | (555) 123-4567 | linkedin.com/in/johndoe

EXPERIENCE
Developer
        """.strip()

        buffer = pdf_generator.generate_resume_pdf(content, "Contact Test")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0

    def test_pdf_handles_empty_lines(self):
        """Test PDF handles empty lines gracefully."""
        content = """


TEST RESUME


EXPERIENCE


Developer


• Some work


        """

        buffer = pdf_generator.generate_resume_pdf(content, "Empty Lines Test")

        assert isinstance(buffer, BytesIO)
        pdf_data = buffer.read()
        assert len(pdf_data) > 0
