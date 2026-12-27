# Moving a private project

Use a verified ZIP to transfer the project between computers. Keep the original until the restored copy passes checks. A ZIP includes family information, earlier versions of records, and private evidence. **It is unencrypted.** Keep it off public repositories and transfer it only through a trusted private channel.

## Backup and restore

Run these arguments with the installed skill's absolute `scripts/work.py` path in the project folder. Paths are relative to that folder. Choose unused destinations. Stop research workers and finish external edits first so the database and files describe the same moment.

1. Run `backup private-backup.zip`. The skill takes a consistent SQLite snapshot and includes `INTAKE.md` and regular files under `Research/`. Keep originals there using relative paths. Keep secrets, local environment settings, browser data and private keys outside this folder. Filename checks cannot detect credentials inside a document.
2. Move the ZIP to a new private location with a matching version of the skill. Use a trusted backup only. Verification detects damage and does not authenticate who created a file.
3. Restore into a fresh directory using `restore private-backup.zip recovered`. Check the printed destination and work from the recovered project. Run `check`, `status`, `refresh` and `html`. Verify evidence links, project scope, pending tasks and permissions before resuming.
4. If any step fails, keep the original and try another verified backup. Never overwrite a working project or splice an older database into a live session.

Backup and restore check every member's SHA-256 digest, SQLite integrity and expected schema. The archive omits disposable snapshots, rendered references, queues and host settings. Restore rebuilds the private directory structure. Generated views are reproducible from the journal. Linked files, hidden evidence files, unsafe or ambiguous paths, and oversized archives are refused. The limits are 50,000 archive entries and 8 GiB expanded. Use portable names. Backup verification needs temporary disk space for a second copy.

## Data exchange

All ordinary exports may include living people, private notes, transcriptions and references. Use the separate reviewed HTML sharing workflow for publication. Exchange files do not transfer permission to disclose imported records. Active and exhausted leads require review after import. Assessments depend on omitted observations, so imports discard them. Use a verified backup to retain the full checklist and history. Imported workers cannot resume tasks from another journal. Inspect imports in an isolated project before combining data. Import never replaces a record with the same identifier.

| Arguments | What transfers | Main limitations |
|---|---|---|
| `export json family.json`, `import json family.json` | UTF-8 arrays of people, claims, relationships, sources, archives, notes, hypotheses and leads | No procedural history, file contents or session state |
| `export csv family.csv`, `import csv family.csv` | Same records as JSON in a long table with one JSON field per row | Use the supplied header. Record and field prefixes protect spreadsheet labels. Spreadsheet reformatting can change data |
| `export gedcom tree.ged`, `import gedcom tree.ged` | UTF-8 genealogical subset with source references | See below |
| `export pdf reference.pdf` | Private print view through an installed Chromium-based browser with a disposable profile | Static with no interactive controls. The temporary render omits external media and relative images. Check names and page breaks. Alternatively print the local HTML reference to PDF |

For CSV, record identifiers start with a literal hash and field names with a period. Preserve these prefixes, JSON quoting and the original data types. Transfer referenced media separately under the same relative paths when exchanging records through JSON or CSV. For a full project use a ZIP.

## Print options

For the full private edition, use `html` and `export pdf full.pdf` with the default full scope. For a focused private printout, use the relevant person ID in these examples.

```
html --focus P1 --scope branch --lang ru
export pdf one-person.pdf --focus P1 --scope person --compact --lang he
```

The focus selects the initial person. Print scope can include everyone (full), only that person (person) or that person and descendants (branch). Compact printing skips media and transcripts. Check citations in the appendix, name direction and pagination. Keep a separate complete backup. **Scope controls printing only.** The private HTML can still contain the entire project. Never use compact mode or a branch filter as redaction. Generate a separate reviewed sharing candidate with `html --public` and follow [the privacy checklist](PRIVACY.md).

## GEDCOM scope

This is a conservative subset of [FamilySearch GEDCOM 7](https://gedcom.io/specifications/FamilySearchGEDCOMv7.html). Verify interoperability with the intended destination before relying on it.

- Export writes individual names and aliases, source records, citations, documented or established birth, death and residence events, and notes including evidence status. Only documented or established parent, adoptive and partner ties become structural family links. Other ties stay in notes. Children with the same confirmed parent set and compatible original family identifiers share a family record. An explicit partnership is included when uniquely applicable. A shared child alone never produces a marriage event. HUSB and WIFE are technical pointer slots. Do not infer gender or marital status from placement. Some legacy readers do so.
- Import supports UTF-8 with an optional BOM. It reads common INDI, FAM and SOUR structures and selected individual events, including common older encodings of line continuations. It does not support every tag, attached media, custom extensions, all calendar systems or legacy encodings. Preserve the original tree. Review family pointers, surname delimiters, missing placeholders, complex adoption roles and dates. Rebuild source links and unrepresented events from the original where needed.
- Imported names, events and relationships start as possible. Source references inherited from a tree retain their common tree origin. Inspect originals before raising confidence. A summary date without evidence remains a note on export. GEDCOM round trips intentionally lose local IDs, exact confidence, project history and unrepresented fields.

### Mapping and review safeguards

- Incoming baptism, christening and family marriage events retain dates, places, notes and source page references when present. A shared family marriage creates a possible claim per participating adult. The `family_relation` field identifies the linked pair. Two co-parents with no explicit union are recorded as parent links alone, with an ambiguity notice. An adult-only family without marriage evidence can yield a possible partnership. Check the original before accepting either assertion.
- A documented or established marriage exports structurally only when linked to a documented or established partner relation through `family_relation` and the fixed `family_pair` list still matches both endpoints in order. A missing or stale pair cannot produce a marriage event. A claim or relationship marked `review_needed` goes into an explicitly uncertain note. Its earlier status cannot authorize a structural link or event.
- The first GEDCOM import note lists unmapped structures and counts. Inspect the raw notes with the matching record pointer. Unfamiliar individual or family structures with dates or places also create possible generic events. Header metadata, deeply nested fields and some cross-reference details may still be omitted. Keep the original file.
- Attachment registration records actual directory spelling. Portable matching tolerates equivalent Unicode composition and case when unique. Resolve ambiguous filenames before transfer. Use forward slashes under `Research/` and avoid secret-like filenames, symlinks, hard links, hidden entries and names reserved by Windows. The verifier checks registered hashes and required media.
- Automatic PDF export searches fixed system browser locations and ignores the working directory and PATH. It uses a temporary profile and restricted launch environment. For another browser, open the generated HTML and print locally.

### Transfer limitations

- Imported `gedcom_family` and `gedcom_role` preserve family grouping and original adult slots. An explicit M or F in the optional person field `sex` serves as a fallback. If placement is unresolved, slots are assigned deterministically and a note flags the ambiguity. No sex is inferred. Multiple unions with ambiguous parentage stay apart. More than two parents are represented as separate links. Inspect blended families and combined biological and adoptive links manually in the target reader. The automated tests cover a two-parent, two-child family in this skill, without independent third-party reader certification.
- Export a backup outside any Git working tree. Use descriptive portable names such as `Research/Letters/1912-05-29 letter.jpg`. Ordinary hyphenated labels such as `Secret-letter.pdf` are supported. Common operating-system metadata files are skipped. The backup reports the offending path for other disallowed names. Copy ordinary evidence to a permitted name and update its registration before retrying. Never disguise credentials to bypass a warning.

## Transfer checks in candidate 2

The importer checks supplied attachment digests against the existing local evidence before inserting anything. If the digest differs, obtain the matching file or re-evaluate the evidence separately. Claims and other records with missing event or task dependencies enter review. Use a full verified backup for a complete transfer. Names overlapping the current project block GEDCOM import by default. Inspect both trees in isolated folders. Use --allow-overlap only to intentionally add separate candidates. Matching uses normalized full names and aliases, so spelling changes may escape detection. No automatic identity merge occurs.

GEDCOM and PDF reflect the grouped identity view. JSON, CSV and backups retain distinct identities. Restoring a private ZIP requires a destination outside Git. Stop all workers before recovery.
