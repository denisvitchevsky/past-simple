# Research card

Use the existing `resume` result. Check phase, approval, scope, deadline, pending counts and flags. Read missing restrictions from INTAKE.md. Request more rows only when needed. Continue the original worker, ticket, cursor and revision. Never replay pending work or restart an active session. Use `start --user-ready` only for an explicitly approved launch.

Work through authorized alternatives. Save optional questions as private notes (kind question, title, text with reason, state open). Deduplicate, batch at checkpoints and resolve answered or skipped notes. Interrupt only for permissions, sensitive decisions, agreed pauses or blockers across all routes.

Run work.py from the private project with UTF-8 files or stdin.

1. Check `lookup -` with `{"terms":["surname","variant"],"limit":8,"files":true}`, verify original lines and inspect `coverage L1 A1 --runs`. Treat spelling suggestions as leads.
   For relevant places or migrations consult [former USSR and neighboring archives](regions/former-ussr.md). For Jewish records, Holocaust testimony or memorial books consult [specialist guidance](regions/jewish.md). For local OCR or image batches use [scan checks](scans.md). Load only relevant guides. Return to this workflow.
2. Reserve with `begin L1 plan.json` using `{"request_id":"R1","query":"Inspect index"}`. [Coordinate retrieval](retrieval.md#coordinate-acquisition). Prefer direct sources, permitted Firecrawl, then isolated headless browsing. Ask before visible browsing and reuse one dedicated tab. [Preserve permitted originals](retrieval.md#keep-the-original) once with provenance.
3. Batch `complete TICKET result.json` using `{"request_id":"R2","task_rev":"CURRENT","observations":[{"outcome":"no-match","result":"Exact bounds"}]}`. Include new evidence under records. Unique IDs per operation. Retry identical submissions only. [Ranges and recovery](journal.md)
4. Follow the journal’s `review` and `reassess` flags. Use [the assessment rules](exhaustion.md) before changing methods or declaring exhaustion. Distinguish gaps from unchecked material and failed methods from exhausted questions.
5. Checkpoint discoveries. When closing, settle then `finish`. Build and verify HTML afterward.
