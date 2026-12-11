# Resume is the canonical seeker object

**Status:** Accepted. Partially supersedes ADR 0003.

The Job Seeker's structured background is a **Resume**, not a Seeker Profile: one per seeker, built and edited in the bot through structured Q&A, and the single source of truth for both cover-letter generation and the resume deliverable. A **Rendered Resume** is a deterministic projection of the Resume's sections, produced on demand and never persisted; AI-generated resumes are a future extension, not part of the first slice. A Resume is complete when it has a name, an email, at least one skill, and at least one of experience, education, or projects; completeness gates cover-letter generation, whose prompt sees a contact-free professional projection (name for the signature only, no email/phone/location/links).

## Consequences

- Postgres stores the aggregate in `resumes` (scalars plus typed `jsonb` section columns), replacing `seeker_profiles`; `PK(seeker_id)` enforces one per seeker. The `one_resume_per_owner_idx` partial unique index on `artifacts` is dropped, and the `resume` artifact type is reserved for future AI-tailored renders.
- The `SeekerProfile` domain entity, `store.profiles` repository, profile commands, and prompt vocabulary become Resume (`store.resumes`); this rework is deferred to a follow-up implementation ticket.
- Because the Rendered Resume is not persisted, `/artifacts` never contains resumes; it remains the history for cover letters, job descriptions, and uploads.
- No data migration is defined: the project is pre-spec and dev databases are disposable.
