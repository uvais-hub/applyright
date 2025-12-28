"""Anthropic Claude LLM service for resume optimization."""

import asyncio
import logging

from anthropic import AsyncAnthropic
from anthropic import APIError as AnthropicError
from anthropic import RateLimitError as AnthropicRateLimitError
from anthropic import APITimeoutError as AnthropicTimeoutError

from app.core.config import settings
from app.core.exceptions import (
    LLMConnectionError,
    LLMAPIError,
    LLMTimeoutError,
    RateLimitError,
)
from app.prompts import SYSTEM_PROMPT, build_optimization_prompt

logger = logging.getLogger(__name__)


class AnthropicService:
    """Service for interacting with Anthropic Claude API for resume optimization."""

    def __init__(self) -> None:
        """Initialize the Anthropic client."""
        self.client = AsyncAnthropic(
            api_key=settings.ZAI_API_KEY,
            base_url=settings.ZAI_BASE_URL,
        )

    async def optimize_resume(
        self,
        resume_content: str,
        job_description: str,
        job_title: str | None = None,
    ) -> tuple[str, int]:
        """
        Optimize a resume for a specific job description.

        Args:
            resume_content: The original resume text content
            job_description: The target job description
            job_title: Optional job title for context

        Returns:
            A tuple of (optimized_content, tokens_used)

        Raises:
            InvalidPromptError: If resume or job description is invalid
            RateLimitError: If API rate limit is exceeded
            LLMTimeoutError: If the request times out
            LLMConnectionError: If connection to API fails
            LLMAPIError: For other API errors
        """
        # Validate inputs
        if not resume_content or len(resume_content.strip()) < 50:
            raise LLMAPIError("Resume content is too short or empty")

        if not job_description or len(job_description.strip()) < 20:
            raise LLMAPIError("Job description is too short or empty")

        # Build the prompt
        prompt = build_optimization_prompt(resume_content, job_description, job_title)

        try:
            async with asyncio.timeout(settings.AI_TIMEOUT):
                logger.info(f"Calling Anthropic API for resume optimization (model: {settings.AI_MODEL})")

                response = await self.client.messages.create(
                    model=settings.AI_MODEL,
                    max_tokens=settings.AI_MAX_TOKENS,
                    temperature=settings.AI_TEMPERATURE,
                    system=SYSTEM_PROMPT,
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                )

                optimized_content = response.content[0].text
                tokens_used = response.usage.input_tokens + response.usage.output_tokens

                logger.info(f"Resume optimization successful, tokens used: {tokens_used}")

                return optimized_content, tokens_used

        except asyncio.TimeoutError as e:
            logger.error(f"Resume optimization timed out after {settings.AI_TIMEOUT}s")
            raise LLMTimeoutError(f"AI request timed out after {settings.AI_TIMEOUT} seconds") from e

        except AnthropicRateLimitError as e:
            logger.error(f"Anthropic API rate limit exceeded: {e}")
            raise RateLimitError("API rate limit exceeded. Please try again later.") from e

        except AnthropicTimeoutError as e:
            logger.error(f"Anthropic API timeout error: {e}")
            raise LLMTimeoutError("AI API request timed out") from e

        except AnthropicError as e:
            # Check for connection-related errors
            error_msg = str(e).lower()
            if "connection" in error_msg or "network" in error_msg:
                logger.error(f"Anthropic API connection error: {e}")
                raise LLMConnectionError(f"Failed to connect to AI service: {e}") from e
            logger.error(f"Anthropic API error: {e}")
            raise LLMAPIError(f"Resume optimization failed: {e}") from e

        except Exception as e:
            # Check for rate limit or connection errors in generic exceptions
            error_msg = str(e).lower()
            if "rate limit" in error_msg or "429" in error_msg:
                logger.error(f"Rate limit error detected: {e}")
                raise RateLimitError("API rate limit exceeded. Please try again later.") from e
            if "connection" in error_msg or "network" in error_msg:
                logger.error(f"Connection error detected: {e}")
                raise LLMConnectionError(f"Failed to connect to AI service: {e}") from e
            logger.exception(f"Unexpected error in resume optimization: {e}")
            raise LLMAPIError(f"Unexpected error during resume optimization: {e}") from e

    async def health_check(self) -> bool:
        """
        Check if the Anthropic API is accessible.

        Returns:
            True if API is accessible, False otherwise
        """
        try:
            async with asyncio.timeout(5):
                await self.client.messages.create(
                    model=settings.AI_MODEL,
                    max_tokens=5,
                    messages=[{"role": "user", "content": "Hello"}],
                )
                return True
        except Exception as e:
            logger.warning(f"Anthropic health check failed: {e}")
            return False


# Singleton instance
anthropic_service = AnthropicService()
