# Journal operations

Run Python 3.9+ with the absolute path to scripts/work.py from the family project directory. Each example line below gives arguments to that script. Substitute real IDs and filenames. Use `--help` to check the installed version. Read [the data contract](../docs/CONTRACT.md) when editing a new record type.

Use short opaque IDs made of ASCII letters, digits, dots, hyphens and underscores. IDs are case-sensitive. Preserve full original values and spellings in UTF-8 record fields. Supply sensitive input through protected local UTF-8 files relative to the project or stdin using `-` for JSON input. Avoid names or private queries in terminal arguments. Remove temporary working copies deliberately after verifying the result. Do not edit database tables directly.

## Begin

After preflight, edit genealogy-journal/INTAKE.md as the interview progresses. Before the first session use `draft FILE` with the mixed object below, or `draft - --lang he` for stdin. This saves records and refreshes private reference.html in one command. Send only additions or full replacements with current _rev and a fresh change_reason for edits. No public flags. If no facts are available yet, keep notes in INTAKE.md. Save supplied originals locally with permission. Defer formal imports until launch. A changed draft needs new approval.

Confirm only after the user has approved the summarized scope. Use --user-ready only after explicit permission to launch the reviewed plan. It records the agent’s attestation. The program cannot verify a conversation. During an active session use `confirm --user-ready` only after renewed permission for a changed scope. Any change to that file requires renewed confirmation. If an active session exists, inspect pending work instead of starting a second one.

```
draft initial.json
resume
```

Wait for explicit launch, then run the following for the default pace.

```
confirm
start --user-ready --mode independent
html
next
```

After launch, follow the [research card](resume.md) for local checks and source selection.

The three modes are guided, independent and persistent. A start can have an offset-aware ISO deadline via --deadline and a plain text research question via --focus FILE. A persistent setting records intent. It cannot change the host runtime.

## Local edits

When a confirmed project is closed, use `put` or `load` for family memories and cite testimony as such. Local `preserve`, `merge`, `split`, `review` and `correct` also work. Rebuild with `html` and verify with `html --check`. These operations leave the session closed. External searches, task reservations and formal imports still require an authorized session. Before the first launch use `draft` instead.

At a deadline stop new work. Settle an existing ticket with its current owner and revision using `complete`. Include only sources cited in the observations and claims or relationships supported by those sources. Keep additional material for later review. Finish the session.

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

Group new records into one insert-only `load FILE`. Use `put TYPE FILE` for an array of complete objects of one type. Fetch and preserve fields during updates. Include a change_reason when changing people, sources, claims or relations. Use original IDs in a depends list, for example `["claims:C1","events:E1"]`, to support re-evaluation. For parent links set a to the parent and b to the child. Give sources and reasoning for each link. For derivative sources set origin to the shared original ID. For distinct records repeating one account use the same independence_group such as G1. See [evidence assessment](research.md#evaluate-a-conclusion).

## Batch a lookup

Use [the short card](resume.md) first. Keep --worker NAME consistent across work operations. For a new ready lead, `begin L1 plan.json` claims and reserves in one step. Use @next instead of L1 only when the top actionable lead is within the approved scope. Verify the returned lead before searching. Higher priority wins, then score. Integer value and discrimination count twice, accessibility and reliability once, and effort negatively.

A plan is a reservation with an additional unique request_id. Keep the ticket and task_rev. [Coordinate acquisition](retrieval.md#coordinate-acquisition) before external work. To save multiple new records across types use one `load FILE`. For several complete records of the same type use a single `put TYPE FILE` array with current revisions on edited rows.

To settle and release atomically use `complete TICKET batch.json`. Replace CURRENT with the most recent task_rev. For a non-ranged task the input can look like this.

```json
{
  "request_id":"operation2",
  "task_rev":"CURRENT",
  "records":{"sources":[{"id":"S2","kind":"index","title":"Register index","locator":"Entry 12"}]},
  "observations":[{"outcome":"candidate","result":"Index points to entry 12. Inspect the original.","sources":["S2"]}],
  "release":true
}
```

Records are optional and insert-only. Release defaults to true. Verify the returned events before citing them. If the process fails before displaying a response, inspect `resume` and retry begin or complete only with an identical payload and the same request ID. Never repeat an external lookup merely because the local output was interrupted.

## Step through a range

For explicit control use claim, reserve, progress, record and release. If begin already returned a ticket, skip claim and reserve. The separate reserve input below omits request_id. Keep the same worker identity, including on progress and record. Confirm any earlier gaps before revisiting. For a long task save progress as each batch is inspected.

```
claim L1
coverage L1 A1 --side page --runs
reserve L1 range.json
progress TICKET first.json
record TICKET last.json
coverage L1 A1 --side page --runs
release L1
```

Substitute the returned task ID for TICKET. After interruption use `get tasks TICKET` to reconcile the cursor and current _rev before resuming. Keep the event ID for each observation. Example files in order follow. Replace TASK_REV_FROM_PROGRESS with the task_rev returned by the preceding progress command.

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
- Use the [assessment rules](exhaustion.md) for `review` and `reassess` signals. Settle pending work before `assess L1 FILE`. Use `review L1 FILE` with a plain text rationale only for evidence or import review flags. It cannot reset the search counter. Use `reopen L1` when the blocker clears or new evidence appears.

## Revise and deliver

After a dependency changes, settle open tickets and check affected records. Run `review LEAD FILE` with the rationale for the lead and its closed tickets, including older tickets flagged after a previous review. This leaves observations and dependent claims flagged for individual review.

Use `correct EVENT_ID FILE` to revise an observation with outcome, result, sources where needed and change_reason. Inspect previous versions with history. Check related claims, dependent leads, publication flags and any change in coverage. Re-evaluate conclusions before clearing review flags.

Use `merge ID INTO` only after documenting the identity argument. The display groups people while original records retain their IDs. Use `split ID` to reverse the grouping. For intentional permanent removal preview `redact TYPE ID` and follow [privacy rules](../docs/PRIVACY.md) before any --confirm.

```
audit --limit 20
check
finish
html
html --check
```

Settle pending tickets before closing. Skip `finish` for an interim delivery or an already closed session. Closing releases claims and refreshes the queue, so always build and verify after closing. Use `refresh` separately only for recovery.

The viewer controls support en, ru or he. Keep interview and record languages independent of this setting. If the preferred interface is unavailable, explain that limitation at export and agree on a fallback. Private options persist. Enable --maps and --context only when requested. Use --once for temporary settings. Never edit generated HTML. See [repeatable builds](../docs/USAGE.md#repeatable-html-builds). A sharing candidate requires explicit public flags on approved records and living=false for people. Approve fields via put after inspection. Imported public flags are discarded. Generate with `html --public`, run `share-check genealogy-journal/sharing-candidate.html`, then inspect offline. Never send. For backups, imports or exchange losses see [exchange](../docs/EXCHANGE.md). For corruption or interrupted setup see [recovery](../docs/USAGE.md#backup-and-recovery). End with a concise update and the first useful unresolved check.

A limited audit is a triage view. Run the full audit before reporting complete coverage. See [print options](../docs/EXCHANGE.md#print-options).

## Revisions

Fetch the latest object before editing it. Copy its exact `_rev` into a full replacement and include a fresh `change_reason` for each evidence edit. Stale edits fail. Retain all fields that should survive. For a verified replacement file, supply `replace_digest` with its previously registered SHA-256 after checking the change. A changed record loses existing sharing approval. Changing the intake revokes approvals on reconfirmation. Review dependent findings explicitly, recording a reason when removing a review flag. Approve a source before its claims and a person before linked relationships.

## Dependency checks

- Keep the worker ID consistent across claim, reserve, progress, record, review and release. Use --worker NAME on each of these commands. An observation returns an event ID, a dependency reference, its event revision (_rev) and the next task revision (task_rev). On a new ticket the first observation may omit task_rev. Every subsequent progress or record must echo the latest task_rev. If interrupted use get tasks TICKET and copy its _rev to task_rev after checking the cursor and recorded observations. Copy the dependency into depends on conclusions drawn from that reading. Citing the same book alone does not identify a specific observation.
- Split ranges by outcome. Record a one-image discovery separately from the surrounding checks. Supply a nonempty text reason for a repeat. Use a task revision for checkpoints and an event revision for corrections.
- To correct a reading, fetch `get events ID` first and include the current `_rev` in the correction object. Reconcile intervening edits before retrying. The correction recalculates the inconclusive streak and flags explicitly dependent conclusions. Check other claims from the same source manually.
- Use origin for a registered upstream source ID. Use typed depends links for other dependencies. A correction propagates through derivative sources. A new fact by itself does not reopen every question for the person. Review new clues and use reopen deliberately when a blocker clears.
- A partner-specific claim carries family_relation and an ordered family_pair. Create the partner relationship first. Once linked, do not repurpose the relation ID. Correct the evidence explicitly or create a different relationship.
- After restoring a project, review inherited permissions, active sessions and open work. Inspect the confirmation summary with the user. A command cannot establish informed consent.

- A record with missing dependencies remains under review until the missing material has been checked. Restore the evidence, update depends, clear missing_dependencies and review_needed, and document why. Resolve upstream review flags first. Review imported claims before publishing.
