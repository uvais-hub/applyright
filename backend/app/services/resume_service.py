"""Resume service for CRUD operations."""

from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.schemas.resume import ResumeCreate, ResumeUpdate
from app.services.llm_service import anthropic_service
from app.utils.pdf_generator import pdf_generator


class ResumeService:
    """Service for managing resume CRUD operations."""

    @staticmethod
    def create_resume(
        db: Session,
        user_id: int,
        title: str,
        original_content: str | None = None,
        file_name: str | None = None,
        file_size: int | None = None,
    ) -> Resume:
        """
        Create a new resume.

        Args:
            db: Database session
            user_id: ID of the user creating the resume
            title: Title for the resume
            original_content: Original resume text content
            file_name: Original filename
            file_size: File size in bytes

        Returns:
            Created Resume instance
        """
        resume = Resume(
            user_id=user_id,
            title=title,
            original_content=original_content,
            file_name=file_name,
            file_size=file_size,
        )
        db.add(resume)
        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    def get_resume(db: Session, resume_id: int, user_id: int) -> Resume | None:
        """
        Get a resume by ID for a specific user.

        Args:
            db: Database session
            resume_id: ID of the resume
            user_id: ID of the user (for ownership check)

        Returns:
            Resume instance if found and owned by user, None otherwise
        """
        return (
            db.query(Resume)
            .filter(Resume.id == resume_id, Resume.user_id == user_id)
            .first()
        )

    @staticmethod
    def list_resumes(
        db: Session, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[Resume]:
        """
        List all resumes for a user.

        Args:
            db: Database session
            user_id: ID of the user
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Resume instances
        """
        return (
            db.query(Resume)
            .filter(Resume.user_id == user_id)
            .order_by(Resume.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_resume(
        db: Session, resume: Resume, update_data: ResumeUpdate
    ) -> Resume:
        """
        Update a resume.

        Args:
            db: Database session
            resume: Resume instance to update
            update_data: Update data

        Returns:
            Updated Resume instance
        """
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(resume, field, value)

        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    def delete_resume(db: Session, resume: Resume) -> None:
        """
        Delete a resume.

        Args:
            db: Database session
            resume: Resume instance to delete
        """
        db.delete(resume)
        db.commit()

    @staticmethod
    def update_optimized_content(
        db: Session, resume: Resume, optimized_content: str, job_description: str
    ) -> Resume:
        """
        Update a resume with AI-generated optimized content.

        Args:
            db: Database session
            resume: Resume instance to update
            optimized_content: AI-generated optimized resume
            job_description: Job description used for optimization

        Returns:
            Updated Resume instance
        """
        resume.optimized_content = optimized_content
        resume.job_description = job_description
        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    def update_token_usage(db: Session, resume: Resume, token_count: int) -> Resume:
        """
        Update token usage for a resume.

        Args:
            db: Database session
            resume: Resume instance to update
            token_count: Number of tokens used

        Returns:
            Updated Resume instance
        """
        resume.token_usage = token_count
        db.commit()
        db.refresh(resume)
        return resume

    @staticmethod
    async def generate_optimized_resume(
        db: Session,
        resume_id: int,
        job_description: str,
        user_id: int,
        job_title: str | None = None,
    ) -> Resume:
        """
        Generate an AI-optimized resume based on a job description.

        Args:
            db: Database session
            resume_id: ID of the resume to optimize
            job_description: Target job description
            user_id: ID of the user (for ownership check)
            job_title: Optional job title for context

        Returns:
            Updated Resume instance with optimized content

        Raises:
            ValueError: If resume not found or doesn't belong to user
        """
        # Get the original resume
        resume = ResumeService.get_resume(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")

        if not resume.original_content:
            raise ValueError("Resume has no content to optimize")

        # Call AI service to optimize
        optimized_content, tokens_used = await anthropic_service.optimize_resume(
            resume_content=resume.original_content,
            job_description=job_description,
            job_title=job_title,
        )

        # Update resume with optimized content
        resume.optimized_content = optimized_content
        resume.job_description = job_description
        resume.token_usage = tokens_used

        db.commit()
        db.refresh(resume)

        return resume

    @staticmethod
    def generate_resume_pdf(db: Session, resume_id: int, user_id: int) -> tuple[bytes, str]:
        """
        Generate a PDF for a resume.

        Args:
            db: Database session
            resume_id: ID of the resume
            user_id: ID of the user (for ownership check)

        Returns:
            A tuple of (pdf_bytes, filename)

        Raises:
            ValueError: If resume not found or has no optimized content
        """
        # Get the resume
        resume = ResumeService.get_resume(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")

        # Use optimized content if available, otherwise use original
        content = resume.optimized_content or resume.original_content
        if not content:
            raise ValueError("Resume has no content to generate PDF from")

        # Generate PDF
        buffer = pdf_generator.generate_resume_pdf(content, resume.title)
        filename = pdf_generator.generate_download_filename(resume.title)

        return buffer.read(), filename
