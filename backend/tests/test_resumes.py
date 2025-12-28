"""Tests for resume upload and management endpoints."""

import io

import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate
from app.services.user_service import user_service


@pytest.fixture
def auth_headers(db: Session, client) -> dict[str, str]:
    """Create a test user and return auth headers."""
    # Create user
    user_data = UserCreate(
        email="test@example.com",
        password="TestPassword123!",
        full_name="Test User",
    )
    user_service.create_user(db=db, user=user_data)

    # Login to get token
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@example.com", "password": "TestPassword123!"},
    )

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_pdf_content() -> bytes:
    """Generate minimal valid PDF content for testing."""
    # Create a minimal valid PDF
    pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj
3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
/Resources <<
/Font <<
/F1 <<
/Type /Font
/Subtype /Type1
/BaseFont /Helvetica
>>
>>
>>
>>
endobj
4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
100 700 Td
(Test Resume Content) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000266 00000 n
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
360
%%EOF
"""
    return pdf_content


class TestResumeUpload:
    """Tests for resume upload endpoint."""

    def test_upload_resume_success(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test successful resume upload."""
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        data = {"title": "Software Engineer Resume"}

        response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data=data,
        )

        assert response.status_code == status.HTTP_201_CREATED
        json_data = response.json()
        assert json_data["title"] == "Software Engineer Resume"
        assert json_data["file_name"] == "resume.pdf"
        assert json_data["file_size"] > 0
        assert json_data["original_content"] is not None
        assert "id" in json_data

    def test_upload_resume_missing_title(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test upload without title fails."""
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}

        response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_upload_resume_missing_file(self, client, auth_headers: dict[str, str]):
        """Test upload without file fails."""
        data = {"title": "Software Engineer Resume"}

        response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            data=data,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_upload_resume_non_pdf_file(self, client, auth_headers: dict[str, str]):
        """Test upload of non-PDF file fails."""
        files = {"file": ("resume.txt", io.BytesIO(b"Not a PDF"), "text/plain")}
        data = {"title": "Software Engineer Resume"}

        response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data=data,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert "Only PDF files are allowed" in response.json()["detail"]

    def test_upload_resume_no_auth(self, client, test_pdf_content: bytes):
        """Test upload without authentication fails."""
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        data = {"title": "Software Engineer Resume"}

        response = client.post(
            "/api/v1/resumes",
            files=files,
            data=data,
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_upload_resume_creates_record(self, client, auth_headers: dict[str, str], test_pdf_content: bytes, db: Session):
        """Test that upload creates database record."""
        from app.models.resume import Resume

        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        data = {"title": "Test Resume"}

        client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data=data,
        )

        resume = db.query(Resume).filter(Resume.title == "Test Resume").first()
        assert resume is not None
        assert resume.title == "Test Resume"
        assert resume.original_content is not None


class TestListResumes:
    """Tests for listing resumes endpoint."""

    def test_list_resumes_empty(self, client, auth_headers: dict[str, str]):
        """Test listing resumes when user has none."""
        response = client.get("/api/v1/resumes", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_list_resumes_with_data(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test listing resumes returns user's resumes."""
        # Upload first resume
        files = {"file": ("resume1.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Resume 1"},
        )

        # Upload second resume
        files = {"file": ("resume2.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Resume 2"},
        )

        response = client.get("/api/v1/resumes", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        resumes = response.json()
        assert len(resumes) == 2
        assert any(r["title"] == "Resume 1" for r in resumes)
        assert any(r["title"] == "Resume 2" for r in resumes)

    def test_list_resumes_no_auth(self, client):
        """Test listing resumes without authentication fails."""
        response = client.get("/api/v1/resumes")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestGetResume:
    """Tests for getting a single resume endpoint."""

    def test_get_resume_success(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test getting a specific resume."""
        # Upload a resume
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Get the resume
        response = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        json_data = response.json()
        assert json_data["id"] == resume_id
        assert json_data["title"] == "Test Resume"

    def test_get_resume_not_found(self, client, auth_headers: dict[str, str]):
        """Test getting non-existent resume returns 404."""
        response = client.get("/api/v1/resumes/999", headers=auth_headers)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_resume_no_auth(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test getting resume without authentication fails."""
        # Upload a resume
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Try to get without auth
        response = client.get(f"/api/v1/resumes/{resume_id}")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestUpdateResume:
    """Tests for updating a resume endpoint."""

    def test_update_resume_title(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test updating resume title."""
        # Upload a resume
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Original Title"},
        )
        resume_id = upload_response.json()["id"]

        # Update title
        response = client.patch(
            f"/api/v1/resumes/{resume_id}",
            headers=auth_headers,
            json={"title": "Updated Title"},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["title"] == "Updated Title"

    def test_update_resume_not_found(self, client, auth_headers: dict[str, str]):
        """Test updating non-existent resume returns 404."""
        response = client.patch(
            "/api/v1/resumes/999",
            headers=auth_headers,
            json={"title": "New Title"},
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDeleteResume:
    """Tests for deleting a resume endpoint."""

    def test_delete_resume_success(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test deleting a resume."""
        # Upload a resume
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Delete the resume
        response = client.delete(f"/api/v1/resumes/{resume_id}", headers=auth_headers)

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify it's deleted
        get_response = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_resume_not_found(self, client, auth_headers: dict[str, str]):
        """Test deleting non-existent resume returns 404."""
        response = client.delete("/api/v1/resumes/999", headers=auth_headers)

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestGenerateResume:
    """Tests for resume generation endpoint."""

    def test_generate_resume_success(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test successful resume generation with mocked AI."""
        from unittest.mock import AsyncMock, MagicMock, patch

        # Upload a resume first
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Mock the AI service
        with patch("app.services.resume_service.zai_service") as mock_service:
            mock_service.optimize_resume = AsyncMock(return_value=("Optimized resume content", 1500))

            # Generate optimized version
            response = client.post(
                "/api/v1/resumes/generate",
                headers=auth_headers,
                json={
                    "resume_id": resume_id,
                    "job_description": "We need a senior software engineer with FastAPI experience.",
                    "job_title": "Senior Software Engineer",
                },
            )

            assert response.status_code == status.HTTP_200_OK
            json_data = response.json()
            assert json_data["id"] == resume_id
            assert json_data["optimized_content"] == "Optimized resume content"
            assert json_data["token_usage"] == 1500

    def test_generate_resume_not_found(self, client, auth_headers: dict[str, str]):
        """Test generating from non-existent resume fails."""
        response = client.post(
            "/api/v1/resumes/generate",
            headers=auth_headers,
            json={
                "resume_id": 999,
                "job_description": "Job description",
            },
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_generate_resume_no_auth(self, client, test_pdf_content: bytes):
        """Test generating without authentication fails."""
        # First need to upload a resume (will need auth)
        # For this test, we just verify the endpoint requires auth
        response = client.post(
            "/api/v1/resumes/generate",
            json={
                "resume_id": 1,
                "job_description": "Job description",
            },
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestDownloadResume:
    """Tests for resume download endpoint."""

    def test_download_resume_success(self, client, auth_headers: dict[str, str], test_pdf_content: bytes):
        """Test successful resume download as PDF."""
        # Upload a resume first
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Download the resume
        response = client.get(f"/api/v1/resumes/{resume_id}/download", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.headers["content-type"] == "application/pdf"
        assert "content-disposition" in response.headers
        # Check for PDF content
        assert len(response.content) > 0
        assert response.content.startswith(b"%PDF")

    def test_download_resume_not_found(self, client, auth_headers: dict[str, str]):
        """Test downloading non-existent resume fails."""
        response = client.get("/api/v1/resumes/999/download", headers=auth_headers)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_download_resume_no_auth(self, client, test_pdf_content: bytes, db: Session):
        """Test downloading without authentication fails."""
        # Create a resume directly in the database for testing
        from app.models.resume import Resume
        from app.schemas.user import UserCreate
        from app.services.user_service import user_service

        user_data = UserCreate(
            email="test@example.com",
            password="TestPassword123!",
            full_name="Test User",
        )
        user = user_service.create_user(db=db, user=user_data)

        resume = Resume(
            user_id=user.id,
            title="Test Resume",
            original_content="Test content",
            file_name="test.pdf",
            file_size=1000,
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)

        # Try to download without auth
        response = client.get(f"/api/v1/resumes/{resume.id}/download")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_download_other_user_resume_fails(self, client, auth_headers: dict[str, str], test_pdf_content: bytes, db: Session):
        """Test downloading another user's resume fails."""
        # Upload a resume as the first user
        files = {"file": ("resume.pdf", io.BytesIO(test_pdf_content), "application/pdf")}
        upload_response = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            files=files,
            data={"title": "Test Resume"},
        )
        resume_id = upload_response.json()["id"]

        # Create a different user and try to download
        from app.schemas.user import UserCreate
        from app.services.user_service import user_service

        user_data2 = UserCreate(
            email="another@example.com",
            password="TestPassword123!",
            full_name="Another User",
        )
        user_service.create_user(db=db, user=user_data2)

        # Login as the second user
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "another@example.com", "password": "TestPassword123!"},
        )
        token2 = login_response.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}

        # Try to download first user's resume
        response = client.get(f"/api/v1/resumes/{resume_id}/download", headers=headers2)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
