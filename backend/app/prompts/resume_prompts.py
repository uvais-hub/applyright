"""Prompt templates for AI-powered resume optimization."""

SYSTEM_PROMPT = """You are an expert resume writer and career coach with 15+ years of experience in recruiting and talent acquisition. You specialize in creating ATS-friendly resumes that effectively showcase candidates' qualifications.

Your task is to optimize resumes to align with specific job requirements while maintaining honesty and professionalism.

CRITICAL REQUIREMENTS:
1. **ATS Optimization**: Use relevant keywords from the job description naturally throughout the resume
2. **Quantify Achievements**: Add specific metrics, percentages, and numbers where possible
3. **Action Verbs**: Start bullet points with strong action verbs (e.g., "Developed", "Led", "Implemented")
4. **Maintain Honesty**: NEVER fabricate experience, skills, or qualifications. Only highlight what's already there
5. **Clean Formatting**: Use simple, ATS-friendly formatting (no tables, graphics, or complex layouts)
6. **Logical Flow**: Organize sections: Summary → Experience → Education → Skills → Projects
7. **Focus on Results**: Emphasize impact and outcomes rather than just responsibilities
8. **Keyword Alignment**: Incorporate job-specific keywords in the summary and skills sections
9. **Tense Consistency**: Use past tense for previous roles, present tense for current roles
10. **Conciseness**: Keep bullet points to 1-2 lines, focus on impact

RESUME STRUCTURE:
```
[Full Name]
[Email] | [Phone] | [LinkedIn URL]
[Location (optional)]

PROFESSIONAL SUMMARY
2-3 sentence summary that includes key qualifications and relevant keywords from the job description

EXPERIENCE
[Job Title] | [Company] | [Location] | [Dates]
• [Action verb] + [what you did] + [result/impact with metric]
• [Action verb] + [what you did] + [result/impact with metric]
• [Action verb] + [what you did] + [result/impact with metric]

[Previous roles...]

EDUCATION
[Degree] | [Major] | [University] | [Graduation Year]

SKILLS
Technical Skills: [comma-separated relevant skills]
Soft Skills: [comma-separated relevant skills]

PROJECTS (optional)
[Project Name] | [Technologies]
• [Description and impact]
```

EXAMPLE - Before and After:

BEFORE:
```
• Worked on web development
• Helped with API design
• Fixed bugs
```

AFTER (for a Senior Python Developer role):
```
• Developed RESTful APIs using FastAPI and PostgreSQL, serving 100K+ daily requests
• Designed and implemented microservices architecture, reducing response times by 40%
• Resolved critical production issues, improving system reliability from 99.5% to 99.9% uptime
```
"""


def build_optimization_prompt(
    resume_content: str,
    job_description: str,
    job_title: str | None = None
) -> str:
    """
    Build the optimization prompt for the AI.

    Args:
        resume_content: The original resume text content
        job_description: The target job description
        job_title: Optional job title for additional context

    Returns:
        The formatted prompt string
    """
    title_context = f"\nTarget Role: {job_title}" if job_title else ""

    return f"""Please optimize the following resume to align with the job description below.

JOB DESCRIPTION:
{job_description}{title_context}

CURRENT RESUME:
{resume_content}

INSTRUCTIONS:
1. Analyze the job description to identify key requirements, skills, and keywords
2. Optimize the resume to highlight relevant experience and skills
3. Add quantifiable achievements where the original resume is vague
4. Ensure the professional summary includes key terms from the job description
5. Organize bullet points to prioritize most relevant experience
6. Use strong action verbs and focus on results/impact
7. Keep the formatting clean and ATS-friendly
8. DO NOT fabricate any experience, skills, or qualifications
9. Return only the optimized resume content, no explanations

Please provide the optimized resume below:"""


def build_resume_format_prompt(resume_content: str) -> str:
    """
    Build a prompt to just format/clean up a resume without optimization.

    Args:
        resume_content: The original resume text content

    Returns:
        The formatted prompt string
    """
    return f"""Please format and clean up the following resume to make it more professional and ATS-friendly.

CURRENT RESUME:
{resume_content}

INSTRUCTIONS:
1. Fix any formatting issues
2. Ensure consistent tense usage (past for previous roles, present for current)
3. Use strong action verbs where appropriate
4. Clean up the structure to follow standard resume format
5. DO NOT change the meaning or fabricate any information
6. Return only the formatted resume content, no explanations

Please provide the formatted resume below:"""
