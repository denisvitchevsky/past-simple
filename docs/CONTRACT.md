# Data and commands
Run Python 3.9+ with absolute scripts/work.py path from the private project directory. preflight.py [--install] initializes genealogy-journal/, provides INTAKE.md and Research/ directory. No other installations required. Each command uses positional args then options. Single CLI. All sensitive input in UTF-8 files relative to project, use '-' for stdin.
- draft FILE [--lang en|ru|he] (private mixed upserts before first session), confirm [--user-ready] (scope approval, flag required to reauthorize changed active intake), start --user-ready [--mode guided|independent|persistent] [--deadline ISO] [--focus file], finish, status, refresh, audit, check, snapshot, recover FILE, migrate, history TYPE ID
- put TYPE FILE (single object or array upsert with id), load FILE (dict of lists, insert-only), get TYPE [ID] [--limit N], find TERM, next, merge ID INTO, split ID, redact TYPE ID --confirm (preview without flag)
- claim LEAD [--worker NAME], release LEAD, review LEAD FILE, reserve LEAD FILE [--worker NAME], progress TICKET FILE, record TICKET FILE, correct EVENT_ID FILE, coverage LEAD SOURCE [--side page|front|back], reopen LEAD
- html [--lang en|ru|he] [--maps] [--context] [--public], share-check FILE, export FORMAT FILE, import FORMAT FILE, backup FILE, restore FILE DIRECTORY. Formats json, csv, gedcom, pdf (export only). Attachments under genealogy-journal/Research/.
Data is a dict of arrays of objects, all string IDs unique within a type. Types are plural as below. Additional fields retained. All fields after id optional unless *.
- people id name* aliases (array of strings) living (boolean, unknown treated as living) birth death (ISO or year summaries) photo (relative Research/ path)
- sources id title* kind* (testimony, original, index, tree, other) locator* url path (relative Research/ path) accessed transcription translation origin (shared underlying ID)
- claims id person* text* status* sources* (array of IDs) reasoning date place lat lon kind (birth,death,occupation,residence,context,etc) conflicts (text)
- relations id a* b* kind* (parent,adoptive,partner,guardian,other. a is parent of b) status* sources* reasoning
- leads id title* next* state (ready,active,blocked,exhausted,resolved,review) priority (integer higher first) dependency (text) sources (list) reason person
- hypotheses id title* lead evidence contrary next
- archives id title* years gaps access jurisdiction languages url
- events id lead source side start end step outcome result sources (list) ticket
- tasks id lead query worker source side start end step state cursor
- notes id title* text* kind (interview,question,watch,guide,context,other)
Common optional public (boolean, explicitly approved for sanitized export), translations (dict keyed by language of translated field dicts). Status = documented, established, probable, possible, testimony, disputed, excluded. Sources required for claims/relations. reasoning required for established and for all relationships. No checks on import by exchange, core validates. Public view built by core with allowlisted people marked living=false, safe fields only, no metadata, private links, photos, translations or dashboard. Render module must not create external requests. Data passed already sanitized for public. Private HTML relative to genealogy-journal/ and may use Research/ paths. Top level 'meta' dict optional.
Reserve JSON query* plus optional source (archives ID), side (default page), start/end/step integers inclusive, repeat (justification). Record/progress JSON outcome* (candidate,evidence,no-match,unreadable,missing,inaccessible,cancelled,other), result*, through integer for ranges, sources array required on candidate/evidence. Correct JSON replaces outcome/result/sources of event.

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

Candidate 2 adds --worker NAME on progress and record, and requires the event _rev when correcting. Command import gedcom FILE accepts --allow-overlap for explicitly reviewed duplicates. A marriage claim can reference a partner relation via family_relation. The journal stores the matching ordered family_pair. A source origin refers to an existing sources ID. Preserve these values and the incoming sha256 during transfer.

Each observation returns task_rev for the next checkpoint on the same ticket. An untouched ticket accepts a first observation without it. Further submissions require that revision. Event corrections use the event _rev instead.
