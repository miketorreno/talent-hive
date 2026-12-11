# Cover letters are standalone artifacts; applications snapshot them

**Status:** Accepted.

A cover letter is an AI-generated Artifact addressed to a specific Job, produced by its own flow independently of applying. The Job Seeker may optionally apply with it; that creates an Application with a copy of the letter text in `Application.cover_letter`. Applications never reference Artifacts, and Artifacts carry no Job reference. This keeps the letter usable outside the bot, avoids extending the Artifact model (#10), and makes the employer-visible submission an immutable snapshot: regenerating later creates a new Artifact and never rewrites a submitted letter.

## Considered options

- **Apply-first flow**: generate only inside an application. Rejected: it couples a document with standalone value to the apply action and adds friction to the simple path.
- **Application references the Artifact**: rejected for the slice; it is a schema change and makes employer review depend on Artifact retention.
- **Both snapshot and reference**: better provenance, deferred alongside job provenance as its own decision.
- **Store a job header in the letter text**: rejected; it pollutes the document that gets submitted.

## Consequences

- A Job Seeker may hold several cover letters for the same Job; `/artifacts` is the history and Regenerate never overwrites.
- Only the freshly generated letter offers Apply; retro-attaching an older Artifact to an Application is not in the slice.
- `/artifacts` cannot show which Job an AI-generated letter targets until Artifact-to-Job provenance gets its own decision.
