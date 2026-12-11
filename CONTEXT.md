# Talent Hive

An AI-powered Telegram job board that connects employers and job seekers via a Telegram bot. Uses AI (through a provider-agnostic abstraction) to generate cover letters and refine job descriptions, and builds resumes through structured Q&A in the bot.

## Language

**Company**:
An organization that offers jobs. Owned by an owner or represented by recruiters.
_Avoid_: Organization, business

**Employer**:
A person who represents a company as either its owner or a recruiter, and publishes jobs on its behalf.
_Avoid_: Recruiter (as a standalone concept), company

**Job Seeker**:
A person who applies to jobs.
_Avoid_: Candidate, applicant

**Job**:
A vacancy created by an employer for a company, with a title, description, requirements, and status (`draft`, `published`, `expired`, `closed`, `archived`).
_Avoid_: Vacancy, job posting, position

**Application**:
A job seeker's submission to a specific job, tracking that seeker's progress through review (`submitted`, `under_review`, `shortlisted`, `accepted`, `rejected`, `withdrawn`), optionally carrying the cover letter submitted with it.
_Avoid_: Submission, applicant

**Owner**:
A company's creator, who manages the company and its recruiters.
_Avoid_: Admin, founder

**Recruiter**:
A person added by an owner to publish jobs for a company.
_Avoid_: Hiring manager (as a role)

**Artifact**:
A document that is either AI-generated, user-written, or user-uploaded. Covers cover letters and job descriptions.
_Avoid_: Document, file

**Cover letter**:
An Artifact addressed to an Employer about a specific Job, generated from a Job Seeker's Resume and optional Cover-letter Preferences, or written by the Job Seeker. It exists independently of applying and may be attached to an Application for that Job.
_Avoid_: Letter, motivation letter, cover note

**Resume**:
A Job Seeker's structured account of their professional background — contact details, summary, work experience, education, skills, projects, certifications, and links. A Job Seeker has exactly one, built and edited in the bot, and it is the source for generated cover letters.
_Avoid_: Seeker Profile, CV

**Rendered Resume**:
The document form of a Resume, produced from its sections and delivered to the Job Seeker. It is a view of the Resume, not an Artifact.
_Avoid_: CV, Resume document

**Refinement Goals**:
The specific aspects an employer asks the AI to focus on when refining a job description: clarity, inclusivity, and skills emphasis, plus a length target (shorter / keep / longer).
_Avoid_: Tone, style options

**Cover-letter Preferences**:
Optional free-text guidance a Job Seeker supplies when generating a cover letter, such as an emphasis or voice to use. It is an input to AI generation, not a persisted domain object.
_Avoid_: Tone

## AI Artifact Origins

- **ai_generated**: produced by an LLM provider
- **user_written**: typed by the user in chat
- **user_uploaded**: a file the user provided

