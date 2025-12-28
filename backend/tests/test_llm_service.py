"""Tests for LLM service."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.exceptions import (
    LLMConnectionError,
    LLMAPIError,
    LLMTimeoutError,
    RateLimitError,
)
from app.services.llm_service import zai_service


class TestZAIService:
    """Tests for ZAIService class."""

    # Valid test content that meets minimum length requirements
    VALID_RESUME = """
    John Doe
    Software Engineer with 5+ years of experience

    Experience:
    - Developed RESTful APIs using Python and FastAPI
    - Worked with PostgreSQL databases
    - Implemented CI/CD pipelines
    - Collaborated with cross-functional teams

    Skills: Python, FastAPI, PostgreSQL, Docker, Kubernetes
    """

    VALID_JD = """
    We are looking for a Senior Software Engineer with experience in:
    - Python development
    - FastAPI framework
    - Database management with PostgreSQL
    - Cloud infrastructure
    - Strong problem-solving skills
    """

    @pytest.mark.asyncio
    async def test_optimize_resume_success(self):
        """Test successful resume optimization."""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Optimized resume content here"
        mock_response.usage.total_tokens = 1500

        with patch.object(zai_service.client.chat.completions, "create", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_response

            content, tokens = await zai_service.optimize_resume(
                resume_content=self.VALID_RESUME,
                job_description=self.VALID_JD,
                job_title="Software Engineer",
            )

            assert content == "Optimized resume content here"
            assert tokens == 1500
            mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_optimize_resume_success_without_job_title(self):
        """Test resume optimization without job title."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Optimized resume"
        mock_response.usage.total_tokens = 1200

        with patch.object(zai_service.client.chat.completions, "create", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_response

            content, tokens = await zai_service.optimize_resume(
                resume_content=self.VALID_RESUME,
                job_description=self.VALID_JD,
            )

            assert content == "Optimized resume"
            assert tokens == 1200

    @pytest.mark.asyncio
    async def test_optimize_resume_short_resume_content(self):
        """Test that short resume content raises an error."""
        with pytest.raises(LLMAPIError, match="too short"):
            await zai_service.optimize_resume(
                resume_content="Short",
                job_description=self.VALID_JD,
            )

    @pytest.mark.asyncio
    async def test_optimize_resume_empty_resume_content(self):
        """Test that empty resume content raises an error."""
        with pytest.raises(LLMAPIError, match="too short"):
            await zai_service.optimize_resume(
                resume_content="   ",
                job_description=self.VALID_JD,
            )

    @pytest.mark.asyncio
    async def test_optimize_resume_short_job_description(self):
        """Test that short job description raises an error."""
        with pytest.raises(LLMAPIError, match="too short"):
            await zai_service.optimize_resume(
                resume_content=self.VALID_RESUME,
                job_description="Short",
            )

    @pytest.mark.asyncio
    async def test_optimize_resume_rate_limit_error(self):
        """Test rate limit error handling."""
        with patch.object(
            zai_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
        ) as mock_create:
            # Use a generic exception that includes rate limit info
            mock_create.side_effect = Exception("Rate limit error: 429")

            with pytest.raises(RateLimitError, match="rate limit"):
                await zai_service.optimize_resume(
                    resume_content=self.VALID_RESUME,
                    job_description=self.VALID_JD,
                )

    @pytest.mark.asyncio
    async def test_optimize_resume_timeout(self):
        """Test timeout handling."""
        import asyncio

        with patch.object(
            zai_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
        ) as mock_create:
            mock_create.side_effect = asyncio.TimeoutError()

            with pytest.raises(LLMTimeoutError, match="timed out"):
                await zai_service.optimize_resume(
                    resume_content=self.VALID_RESUME,
                    job_description=self.VALID_JD,
                )

    @pytest.mark.asyncio
    async def test_optimize_resume_connection_error(self):
        """Test connection error handling."""
        with patch.object(
            zai_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
        ) as mock_create:
            mock_create.side_effect = Exception("connection refused: unable to reach host")

            with pytest.raises(LLMConnectionError, match="connect"):
                await zai_service.optimize_resume(
                    resume_content=self.VALID_RESUME,
                    job_description=self.VALID_JD,
                )

    @pytest.mark.asyncio
    async def test_optimize_resume_network_error(self):
        """Test network error handling."""
        with patch.object(
            zai_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
        ) as mock_create:
            mock_create.side_effect = Exception("network unreachable")

            with pytest.raises(LLMConnectionError, match="connect"):
                await zai_service.optimize_resume(
                    resume_content=self.VALID_RESUME,
                    job_description=self.VALID_JD,
                )

    @pytest.mark.asyncio
    async def test_optimize_resume_generic_api_error(self):
        """Test generic API error handling."""
        with patch.object(
            zai_service.client.chat.completions,
            "create",
            new_callable=AsyncMock,
        ) as mock_create:
            mock_create.side_effect = Exception("Some other error")

            with pytest.raises(LLMAPIError, match="Unexpected error"):
                await zai_service.optimize_resume(
                    resume_content=self.VALID_RESUME,
                    job_description=self.VALID_JD,
                )

    @pytest.mark.asyncio
    async def test_health_check_success(self):
        """Test health check returns True on success."""
        mock_response = MagicMock()

        with patch.object(zai_service.client.chat.completions, "create", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_response

            result = await zai_service.health_check()
            assert result is True

    @pytest.mark.asyncio
    async def test_health_check_failure(self):
        """Test health check returns False on failure."""
        with patch.object(zai_service.client.chat.completions, "create", new_callable=AsyncMock) as mock_create:
            mock_create.side_effect = Exception("API down")

            result = await zai_service.health_check()
            assert result is False

    @pytest.mark.asyncio
    async def test_optimize_resume_uses_correct_parameters(self):
        """Test that optimize_resume calls the API with correct parameters."""
        from app.core.config import settings

        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Optimized"
        mock_response.usage.total_tokens = 1000

        with patch.object(zai_service.client.chat.completions, "create", new_callable=AsyncMock) as mock_create:
            mock_create.return_value = mock_response

            await zai_service.optimize_resume(
                resume_content=self.VALID_RESUME,
                job_description=self.VALID_JD,
                job_title="Senior Developer",
            )

            # Verify the call was made with correct parameters
            call_args = mock_create.call_args
            assert call_args.kwargs["model"] == settings.AI_MODEL
            assert call_args.kwargs["temperature"] == settings.AI_TEMPERATURE
            assert call_args.kwargs["max_tokens"] == settings.AI_MAX_TOKENS
            assert len(call_args.kwargs["messages"]) == 2  # system + user
            assert call_args.kwargs["messages"][0]["role"] == "system"
            assert call_args.kwargs["messages"][1]["role"] == "user"
