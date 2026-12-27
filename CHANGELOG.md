# Changelog

## 0.1.0-rc.18 · 28 December 2026

Shorter intake and resume instructions, paged strategy history, fewer file reads and lower history memory use. Verify HTML after closing. Reject duplicate scans as independent collections. Preview and clear stale observation references during redaction. Existing schema 2 journals need no migration. Run `audit` to check previously exhausted leads for duplicate sources and run `check` for missing observations.

## 0.1.0-rc.17 · 28 December 2026

Repair ticket review and local edits after closing a session. Allow cited evidence on pending tickets after expiry. Improve short-name screening, reject Git workspaces at setup and clarify the import contract. Keep ten automatic snapshots per project and avoid redundant review revisions. Existing schema 2 journals need no migration. Upgrade all workers together.

## 0.1.0-rc.16 · 28 December 2026

Add Claude Code setup and recovery, an offline workspace check and guidance for hosted environments. Validate the packaged skill with Claude Code in CI and check the bundled grill-me attribution. Existing journals need no migration.

## 0.1.0-rc.15 · 27 December 2026

Separate a retired search strategy from an exhausted question. Require a cited six-part assessment, including a nickname check for name searches, and a reopening condition. Checklists appear in the private Research view. Existing schema 2 journals need no migration. Reopen and assess legacy exhausted leads before relying on them. Plain review no longer resets the inconclusive streak. Upgrade all workers before continuing a project.

## 0.1.0-rc.14 · 27 December 2026

First packaged GitHub prerelease. Add illustrated setup, a pinned installation path, FAQ, security policy and privacy checks for issue reports. The viewer and journal are unchanged from RC13. Schema 2 requires no migration from RC13.

## 0.1.0-rc.13 · 27 December 2026

Remember private display settings per project, verify generated HTML with `html --check`, and test byte reproducibility in CI. Existing projects can set their preferred options on first rebuild. No schema migration is needed.

## 0.1.0-rc.12 · 27 December 2026

Add What’s new to private family references, with session groups, local reading progress, profile indicators and recently added document sorting. Fix Windows UTF-8 testing and Python 3.9 CI setup.

## 0.1.0-rc.11 · 27 December 2026

Add private document galleries, multi-page scan reader, research-only files, optional PDF previews and digest-based preservation. Schema 2 is unchanged. Back up before adding secondary attachments and use this version for integrity checks.

## 0.1.0-rc.10 · 27 December 2026

Refresh the family viewer with a light default, optional dark theme, monogram cards, flexible names and dates, and a life timeline. Use documented shared parents to label siblings in the view. Keep underlying records and citations unchanged.

## 0.1.0-rc.9 · 27 December 2026

Add a private Research shortcut with a return to the same tree position and optional evidence index. Prefer isolated headless retrieval before asking for a visible browser.

## 0.1.0-rc.8 · 27 December 2026

Selecting a visible person updates the profile in place. Explicit centering changes the tree. Added trackpad pinch handling and same-tab source links. Keep generated references closed and reuse one authorized browser tab for research.

## 0.1.0-rc.7 · 27 December 2026

Explain private tree entries, online searches and permitted access separately. Draft requests only. The user handles all outreach.

## 0.1.0-rc.6 · 27 December 2026

Use a brief, project-specific invitation for family memories. Keep the detailed intake checklist private.

## 0.1.0-rc.5 · 27 December 2026

The interview follows the user’s language and welcomes mixed scripts. Viewer localization is a separate choice.

## 0.1.0-rc.4 · 27 December 2026

Up to three interview rounds per project, optional one-round quick start, private draft tree and agent-led readiness review. New sessions require explicit launch via `start --user-ready`. Already active sessions retain their existing scope. Optional questions are saved for a checkpoint. Schema 2 is unchanged.


## 0.1.0-rc.3 · 27 December 2026

Local candidate for verification. Back up the private journal before upgrading. Publication remains pending. Schema 2 is unchanged. On a restored RC2 copy run `refresh --recount` once to recompute earlier checkpoint streaks by completed search. Inspect open tickets before resuming.

- Begin with a short research card and load specialist instructions as needed. Resume from a bounded view of scope, outstanding work, open asset claims and review warnings. QUEUE.json uses IDs for ready membership.
- Page through local matches by term with original excerpts, exact counts and optional accent suggestions. Use compact coverage ranges, batched reservations and completions, and one retrieval owner per archive item.
- Count inconclusive completed searches separately from intermediate checkpoints. Reassess long tasks without dropping observations. Review affected leads before resuming.
- Focus private printouts on one person or a descendant branch. Print scope does not redact private data.

## 0.1.0-rc.2 · 27 December 2026

Private candidate for adversarial retesting. Same SQLite schema and viewer format. Publication pending.

- Check decoded public text, protect merged identities, preserve file digests during transfer and verify citation links during recovery.
- Protect partner-specific claims against reassignment. Group GEDCOM siblings and flag possible duplicate imports.
- Require event revisions and worker identity. Recheck derivative sources and relevant leads. Avoid scanning the whole journal on every inserted fact.
- Extend redaction previews to include saved session focus. Refuse private exports in Git worktrees.
- See the journal and exchange guides for revised command requirements. Back up privately before upgrading. Use the earlier matching build to repair missing references if validation fails.

## 0.1.0-rc.1 · 27 December 2026

Local release candidate. Publication is pending approval.

- Added a bundled genealogy interview, revision-checked SQLite journal, question-specific archive coverage and bounded local text search.
- Added evidence checks, sensitivity guidance, independent verification, scoped persistent research and source-linked multilingual HTML.
- Added portable backups, recovery checks, JSON, CSV, GEDCOM subset exchange and optional Chromium PDF printing.
- Removed accounting and sending features from the design. Resource controls remain external.
- Prepared a three-platform CI matrix. Tests run locally on macOS. Windows and Linux validation is pending. Use only with backed-up data.

SQLite schema 2. HTML format 1. Existing personal JSON projects need reviewed mapping into a new project. Do not install over a working research directory.
