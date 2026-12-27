# Journal operations

Run Python 3.9+ with the absolute path to scripts/work.py from the family project directory. Each example line below gives arguments to that script. Substitute real IDs and filenames. Use `--help` to check the installed version. Read [the data contract](../docs/CONTRACT.md) when editing a new record type.

Use short opaque IDs made of ASCII letters, digits, dots, hyphens and underscores. IDs are case-sensitive. Preserve full original values and spellings in UTF-8 record fields. Supply sensitive input through protected local UTF-8 files relative to the project or stdin using `-` for JSON input. Avoid names or private queries in terminal arguments. Remove temporary working copies deliberately after verifying the result. Do not edit database tables directly.

## Begin

After preflight, edit genealogy-journal/INTAKE.md as the interview progresses. Confirm only after the user has approved the summarized scope. Any change to that file requires renewed confirmation. If an active session exists, inspect pending work instead of starting a second one.

```
status
confirm
start --mode independent
load initial.json
html
next
```

The three modes are guided, independent and persistent. A start can have an offset-aware ISO deadline via --deadline and a plain text research question via --focus FILE. A persistent setting records intent. It cannot change the host runtime.

The following input illustrates a new project. Use it only as a structural example. Include memories and relationships only when supplied. Mark living status false only when known. Link every summary date to a cited claim. Save originals under genealogy-journal/Research/ when authorized. Attachment fields use paths like Research/item01.jpg relative to the journal.

```json
{
  "people": [{"id":"P1","name":"Ancestor A"}],
  "sources": [{"id":"S1","kind":"testimony","title":"First interview","locator":"Interview round 1, answer 2"}],
  "claims": [{"id":"C1","person":"P1","text":"The family remembers a move before marriage.","status":"testimony","sources":["S1"]}],
  "archives": [{"id":"A1","title":"Marriage register, volume 1","years":"1900–1905","access":"Local copy"}],
  "leads": [{"id":"L1","title":"Identify the marriage place","next":"Inspect the register","person":"P1","priority":2,"depends":["claims:C1"]}]
}
```

Use `load FILE` for new records only. Use `put TYPE FILE` for a full object or list of complete objects. Fetch and preserve fields during updates. Include a change_reason when changing people, sources, claims or relations. Use original IDs in a depends list, for example `["claims:C1","events:E1"]`, to support re-evaluation. For parent links set a to the parent and b to the child. Give sources and reasoning for each link. For derivative sources set origin to the shared original ID.

## Resume and select

```
status
get leads L1
get tasks --limit 5
history claims C1
find A1
next
claim L1
```

Use find only for non-sensitive arguments. Pass a private search term via stdin with `find -`. Inspect a known pending task by ID. Use the same explicit worker name on claim, reserve and release for authorized parallel work. Higher lead priority comes first. Optional integer scores for value and discrimination count twice, accessibility and reliability once and effort negatively. Use a consistent scale within the project. Explain important choices and preserve user overrides. Compare candidates in hypotheses and maintain project guidance, interview references and a watchlist in notes with the appropriate kind.

## Record a search

A task is a coordination record. The agent performs the actual lookup after reserving work. Track asset retrieval in source metadata, visual checks in notes and text in the source transcription field. Only claim search coverage when the specified question was actually checked.

```
coverage L1 A1 --side page
reserve L1 range.json
progress TICKET first.json
record TICKET last.json
coverage L1 A1 --side page
release L1
```

Substitute the returned task ID for TICKET. Keep the event ID for each observation. Example files in order follow. Replace TASK_REV_FROM_PROGRESS with the task_rev returned by the preceding progress command.

```json
{"query":"Check both surname variants in the marriage register","source":"A1","side":"page","start":1,"end":5,"step":1}
```

```json
{"through":3,"outcome":"no-match","result":"Images 1–3 checked in the spouses columns for both recorded spellings."}
```

```json
{"task_rev":"TASK_REV_FROM_PROGRESS","through":5,"outcome":"unreadable","result":"Images 4–5 obscured. Seek a duplicate."}
```

- Use an archive ID for source in a range. Evidence citations in sources refer to registered source IDs. A non-ranged reservation needs a query only. Omit through for non-ranged observations.
- Positions are inclusive and must align with the step. Side defaults to page. Use front and back consistently for separate views. Split batches by outcome. Different questions need distinct leads even for the same image. Explain any repeated work in the repeat field.
- Use progress for an intermediate observation. Use record for the last observation or to close early. Candidate and evidence outcomes require sources. Missing, inaccessible and unreadable are gaps. Track them separately from the next permitted position of an open task. For a cancellation close with outcome cancelled and a result explaining why. Omit through. Never infer a no-match for the unseen remainder.
- After three inconclusive observations, reassess before reserving more work. State the revised approach using `review L1 FILE` with a plain text reason or park the lead. Settle all tasks before releasing a lead. Use put to mark a released lead blocked with a dependency, exhausted with a reason or resolved with a reason and source citations. Use `reopen L1` when the evidence changes.

## Revise and deliver

Use `correct EVENT_ID FILE` to revise an observation with outcome, result, sources where needed and change_reason. Inspect previous versions with history. Check related claims, dependent leads, publication flags and any change in coverage. Re-evaluate conclusions before clearing review flags.

Use `merge ID INTO` only after documenting the identity argument. The display groups people while original records retain their IDs. Use `split ID` to reverse the grouping. For intentional permanent removal preview `redact TYPE ID` and follow [privacy rules](../docs/PRIVACY.md) before any --confirm.

```
audit
check
refresh
html --lang en
finish
```

Choose en, ru or he for the viewer. Add --maps and --context only for selected features. A sharing candidate requires explicit public flags on approved records and living=false for people. Approve fields via put after inspection. Imported public flags are discarded. Generate with `html --public`, run `share-check genealogy-journal/sharing-candidate.html`, then inspect offline. Never send. For backups, imports or exchange losses see [exchange](../docs/EXCHANGE.md). For corruption or interrupted setup see [recovery](../docs/USAGE.md#backup-and-recovery). End with a concise update and the first useful unresolved check.

## Reducing retrieval work

Before opening a site, use `find -` with a literal term on stdin to check IDs and search history. Use `lookup -` with a JSON object on stdin to retrieve short normalized excerpts, matching line numbers and a count from source titles, locators, translations and transcriptions. For example, `{"terms":["register","registre"],"limit":6,"files":true}` also checks registered UTF-8 text, Markdown, CSV and TSV files against their saved checksums. Supply `source` to restrict it to one ID. Do not treat a text search as visual inspection. Look up the cited lines in the original for exact spellings and context.

## Revisions

Fetch the latest object before editing it. Copy its exact `_rev` into a full replacement and include a fresh `change_reason` for each evidence edit. Stale edits fail. Retain all fields that should survive. For a verified replacement file, supply `replace_digest` with its previously registered SHA-256 after checking the change. A changed record loses existing sharing approval. Changing the intake revokes approvals on reconfirmation. Review dependent findings explicitly, recording a reason when removing a review flag. Approve a source before its claims and a person before linked relationships.

## Changes in 0.1.0-rc.2

- Keep the worker ID consistent across claim, reserve, progress, record, review and release. Use --worker NAME on each of these commands. An observation returns an event ID, a dependency reference, its event revision (_rev) and the next task revision (task_rev). On a new ticket the first observation may omit task_rev. Every subsequent progress or record must echo the latest task_rev. If interrupted use get tasks TICKET and copy its _rev to task_rev after checking the cursor and recorded observations. Copy the dependency into depends on conclusions drawn from that reading. Citing the same book alone does not identify a specific observation.
- Split ranges by outcome. Record a one-image discovery separately from the surrounding checks. Supply a nonempty text reason for a repeat. Three inconclusive observations require review before the next reservation, even if they share a task.
- To correct a reading, fetch `get events ID` first and include the current `_rev` in the correction object. Reconcile intervening edits before retrying. The correction recalculates the inconclusive streak and flags explicitly dependent conclusions. Check other claims from the same source manually.
- Use origin for a registered upstream source ID. Use typed depends links for other dependencies. A correction propagates through derivative sources. A new fact by itself does not reopen every question for the person. Review new clues and use reopen deliberately when a blocker clears.
- A partner-specific claim carries family_relation and an ordered family_pair. Create the partner relationship first. Once linked, do not repurpose the relation ID. Correct the evidence explicitly or create a different relationship.
- After restoring a project, review inherited permissions, active sessions and open work. Inspect the confirmation summary with the user. A command cannot establish informed consent.

- A record with missing dependencies remains under review until the missing material has been checked. Restore the evidence, update depends, clear missing_dependencies and review_needed, and document why. Resolve upstream review flags first. Review imported claims before publishing.
