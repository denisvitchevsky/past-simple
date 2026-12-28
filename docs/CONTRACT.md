# Data and commands
Run Python 3.9+ with absolute scripts/work.py path from the private project directory. Use `preflight.py --install` to initialize `genealogy-journal/` with `INTAKE.md` and `Research/`. Use `--check-host` for a workspace probe without opening a journal. Each command uses positional args then options. Single CLI. All sensitive input in UTF-8 files relative to project, use '-' for stdin.
- draft FILE [--lang en|ru|he] (private mixed upserts before first session), confirm [--user-ready] (scope approval, flag required to reauthorize changed active intake), start --user-ready [--mode guided|independent|persistent] [--deadline ISO] [--focus file], finish, status, refresh, audit, check, snapshot, recover FILE, migrate, history TYPE ID, strategies LEAD [--limit 5] [--offset 0] (newest distinct method excerpts, up to 50 per page, next_offset for continuation)
- put TYPE FILE (single object or array upsert with id), load FILE (dict of lists, insert-only), get TYPE [ID] [--limit N], find TERM, next, merge ID INTO, split ID, redact TYPE ID --confirm (preview without flag)
- claim LEAD [--worker NAME], release LEAD, review LEAD FILE, assess LEAD FILE [--worker NAME], reserve LEAD FILE [--worker NAME], progress TICKET FILE, record TICKET FILE, correct EVENT_ID FILE, coverage LEAD SOURCE [--side page|front|back], reopen LEAD
- html [--lang en|ru|he] [--maps] [--context] [--public], share-check FILE, export FORMAT FILE, import FORMAT FILE, backup FILE, restore FILE DIRECTORY. Formats json, csv, gedcom, pdf (export only). Attachments under genealogy-journal/Research/.
See [local edits and deadline settlement](../references/journal.md#local-edits) for commands permitted after closure or expiry. Lead review covers closed tickets. Observations and claims require separate review.

Data is a dict of arrays of objects, all string IDs unique within a type. Types are plural as below. Additional fields retained. All fields after id optional unless *.
- people id name* aliases (array of strings) living (boolean, unknown treated as living) birth death (ISO or year summaries) photo (relative Research/ path)
- sources id title* kind* (testimony, original, index, tree, other) locator* url path (relative Research/ path) accessed transcription translation origin (shared underlying ID) independence_group (optional opaque ID for a shared account)
- claims id person* text* status* sources* (array of IDs) reasoning date place lat lon kind (birth,death,occupation,residence,context,etc) conflicts (text)
- relations id a* b* kind* (parent,adoptive,partner,guardian,other. a is parent of b) status* sources* reasoning
- leads id title* next* state (ready,active,blocked,exhausted,resolved,review) priority (integer higher first) dependency (text) sources (list) reason person
- hypotheses id title* lead evidence contrary next
- archives id title* years gaps access jurisdiction languages url
- events id lead source side start end step outcome result sources (list) ticket
- tasks id lead query worker source side start end step state cursor
- notes id title* text* kind (interview,question,watch,guide,context,other)
Common optional public (boolean, explicitly approved for sanitized export), translations (dict keyed by language of translated field dicts). Status = documented, established, probable, possible, testimony, disputed, excluded. Sources required for claims/relations. reasoning required for established and for all relationships. No checks on import by exchange, core validates. Public view built by core with allowlisted people marked living=false, safe fields only, no metadata, private links, photos, translations or dashboard. Render module must not create external requests. Data passed already sanitized for public. Private HTML relative to genealogy-journal/ and may use Research/ paths. Omit top-level `meta`. Session and project metadata are private to the journal and cannot be imported.
Reserve JSON query* plus optional source (archives ID), side (default page), start/end/step integers inclusive, repeat (justification). Record/progress JSON outcome* (candidate,evidence,no-match,unreadable,missing,inaccessible,cancelled,other), result*, through integer for ranges, sources array required on candidate/evidence. Correct JSON replaces outcome/result/sources of event.

## Lead assessment

Use [assess](../references/exhaustion.md) for a method change or question checklist. Supply the current lead `_rev`. The journal owns `assessment`, `dry` and `review_through`. Direct exhaustion through put, draft and load is rejected. Older exhausted records without a checklist are flagged by resume, audit and private HTML. Reopen them explicitly. Plain review handles evidence or import flags only and preserves the inconclusive streak.

## Compact operations

- `resume [--limit N] [--queries]` returns a bounded view with a confirmed intake excerpt, session, deadline, pending tasks and revisions, outstanding acquisition counts, actionable leads, reviews and recent observations. Default limit 5, range 1–50. Check truncation and totals before inferring completeness. `coverage LEAD ARCHIVE --side page --runs` requests compact ranges. `audit --limit N` is a partial audit. The ready list in QUEUE.json contains IDs.
- `lookup FILE` accepts terms, source, files, limit, offset and accent_insensitive. Use the [retrieval guide](../references/retrieval.md) for paging, evidence checks and asset keys.
- `begin LEAD FILE` combines claim and reserve. LEAD may be @next. Include request_id alongside reservation fields. `complete TICKET FILE` accepts request_id, current task_rev, optional records in load format, a nonempty observations array and release (default true). Replay only the original operation, target, worker and input. A repeated receipt is no reason to fetch again.
- `asset TICKET FILE` coordinates acquisition for an open task. Supply archive, collection, edition, item, side, permission and version. Add source_id for registration or abandon=true to release an unfinished claim. Use the same --worker NAME for begin, asset, complete and all intermediate work.
- `html` and `export pdf FILE` accept --focus ID, --scope full|person|branch, --compact and --lang en|ru|he for private viewing and print. [Printing](EXCHANGE.md#print-options) never restricts the private dataset.

## Operational details

- Use `lookup FILE` for local snippets. See [the journal guide](../references/journal.md). Mark acquisition and inspection separately with notes keyed to the archive and page. Transcriptions live on sources. Only a scoped observation counts as a search.
- Each saved item has a generated `_rev` token required on replacement via put. Require a fresh change_reason for updates to people, sources, claims and relations. Use strings for dates. Use depends arrays of typed references such as `claims:C1`. The review command accepts the same --worker argument as claim. Dry counts persist across sessions.
- Optional claim fields for maps include modern_place, jurisdiction, approximate (default true) and boundary. Use a sourced polygon of 3–4000 [latitude, longitude] pairs. The offline chart uses a coordinate grid and supplied data only. Lines connect dated records and do not represent actual travel routes.
- Store records on disk only inside a private project. Format versions are SQLite 2 and HTML 1. The `migrate` command supports only the earlier SQLite 1 schema with the same four known tables. Stop workers, close sessions and verify a full backup first. Migration saves a schema 1 database copy and adds a version lookup index. Restore that older copy with matching tools. Legacy JSON is a separate input requiring explicit mapping.

Use `--worker NAME` on progress and record. Supply the current event `_rev` when correcting. Command import gedcom FILE accepts --allow-overlap for explicitly reviewed duplicates. A marriage claim can reference a partner relation via family_relation. The journal stores the matching ordered family_pair. A source origin refers to an existing sources ID. Preserve these values and the incoming sha256 during transfer.

Each observation returns task_rev for the next checkpoint on the same ticket. An untouched ticket accepts a first observation without it. Further submissions require that revision. Event corrections use the event _rev instead.

## Private documents

- `preserve FILE` uses a private staged file and a new source during authorized research. See [preservation](../references/retrieval.md#keep-the-original). Confirm the file and its license first. A recognized header is only a format check.
- Optional source fields include archive, document_type, date, place, reading, subjects (person IDs), gallery and examined (booleans), and attachments (ordered objects containing a Research/ path, optional caption and digest). Include a primary page in attachments to control its position. Missing digests are computed when saving. Equal page digests within one source share their captions. Existing sources can be reused without copying the files.
- The optional private Research/gallery.json maps existing source IDs to display overrides for archive, document_type, date, place, subjects, gallery, examined or pdf_pages. It changes no evidence. Keep it with the project. Recheck overrides if replacing a source or reusing an ID. Preserve the full backup for media and annotations.
- For PDFs use pdf_pages with one-based page numbers on the source or an excerpt referencing its origin. If permission allows, place page previews in Research/Previews/ named with the original PDF SHA-256, a hyphen, the page number and .jpg. On macOS with Swift installed use `swift /path/to/scripts/preview_pdf.swift INPUT.pdf PAGE OUTPUT.jpg` for each approved page. Other systems can use a trusted local PDF renderer. Keep the PDF for verification. Previews are derivatives. A missing preview falls back to an original link. The HTML never embeds a live PDF plugin.
- Subjects establish gallery associations. Without explicit subjects a documented or established person claim gives a direct citation. Links through relationships or weaker claims remain related. Dates and places may be taken from linked events when absent. The unexamined filter uses the explicit examined flag or, if absent, lack of readings and citations. None of these presentation choices proves identity.

## Rendering contract

Treat generated HTML as output only. Never patch it. Family data comes from the journal, approved local media and catalog. Change shared presentation in the renderer or assets and rebuild. [Private build options](USAGE.md#repeatable-html-builds) persist under `meta.private_view` in the project database. Private builds use UTF-8 with LF endings. The same journal snapshot, renderer, render dependencies, project files and effective options must produce identical bytes on repeated builds. The CI regression suite checks private and public output across processes with different Python hash seeds on every supported runner. This does not guarantee identical browser layout, browser-local reading state or identical historical records in independently researched projects.
