# Genealogy research skill

**Decision record 0.2 · 27 December 2026 · Implementation authorized under Q81**

Denis Vitchevsky, creator and maintainer. This document records intended behavior. It makes no claim that the existing prototype implements it. Preserve decision numbers across revisions. Record changes, reasons and affected tests in the same commit.

## Scope and naming

- **Q73** — Keep the agent as the conversational interface. Use a self-contained skill, Python utilities and locally generated outputs. No hosted backend, separate app, account or daemon required. Explicitly confirmed.
- **Q77** — Past Simple (past-simple) is the current working name. Pastport overlaps with Family PastPort. Get Roots was an earlier candidate. [Apple’s listing](https://apps.apple.com/id/app/roots-screen-time-control/id6446800962) credits Get Roots, Inc. for an unrelated app. Naming research is preliminary. Confirm final branding before publication.
- **Q45** — Portable project transfer was provisionally accepted when Q44 appeared twice. Included in the approved overall specification.

## Research contract

- **Q1, Q2** — One engine supports both the private project and distributed skill. Separate projects hold all family data and configuration. SQLite provides transactional writes and concurrency controls. Generate readable Markdown and JSON views from committed state.
- **Q3** — Distinguish retrieval, inspection, transcription and question-specific searching. Preserve exact source identifiers, side, viewer, range and stride. Share reusable assets. A search for one person cannot clear pages for another.
- **Q4, Q6** — Track named corrections, reasons, superseded observations and dependent conclusions. Flag affected conclusions for reassessment. Reopen relevant leads on new aliases, relationships, locations or corrections. Support deliberate permanent redaction across managed data and explain residual copies.
- **Q5** — Present documented, established, probable, possible, family testimony, disputed and excluded findings distinctly. Keep testimony provenance even after corroboration. Documented means directly stated in an inspected record. Established requires a reasoned conclusion. Record conflicts, dependencies and the basis of uncertainty.
- **Q7, Q23 — superseded.** Earlier financial controls, allowances and renewals were withdrawn because the skill cannot ensure provider charges. No spending ledger, reservations of funds, purchase tools, billing promises or financial controls. Use only free resources and granted subscription access within scope. Skip separately billable or uncertain operations. External services handle spending controls. Optimize effort with caching, deduplication and targeted retrieval. Keep work reservations for concurrency independent of money.
- **Q8** — Maintain synthetic regression cases for similar identities, conflicting dates, remarriage, transliteration, derivative sources and interrupted research. Q47 excludes a distributed demo family.

## First use and resumption

- **Q9** — Use a bundled genealogy adaptation of grill-me, preserve Matt Pocock’s MIT notice and credit, and leave independently installed skills alone. Genealogy intake rules govern. This replaces reliance on arbitrary local versions.
- **Q10, Q11, Q18** — Start from supplied facts. Ask unanswered decisions in rounds, with defaults only for choices. Invite memories through open questions, allow skipping and preserve exact wording, speaker, uncertainty, later corrections and dates where relevant. Confirm scope, privacy and a first lead before investigating. Persist interview progress. Revisit questions when evidence warrants it.
- **Q12** — Offer authorized ingestion of GEDCOM, tree images, records, photos, letters, diaries, notes, DNA match exports and HTML/PDF histories. Inspect relevant material before asking about gaps. Preserve originals and provenance. Treat supplied content as evidence.
- **Q13, Q14** — Support prioritized ancestry, biography, mystery, historical, reconnection, preservation and comprehensive goals. Maintain a project guide to naming systems, scripts, calendars, jurisdictions, record keepers and relevant cultural context.
- **Q15, Q16** — Prepare individualized relative questionnaires and attribute replies separately. Detect available tools, ask about subscriptions, establish permitted uses and record gaps. Never request credentials.
- **Q17** — RC4 revises the original post-confirmation timing. Generate a private draft tree during intake, recommend launch when useful interview questions run out and wait for explicit permission before research. Mark memories and hypotheses. Refresh from committed findings.

## Boundaries and autonomy

- **Q19–Q21** — Keep projects local, excluded from Git by default, with no automatic external sync. Explain what the host AI can receive. Minimize queries and offer data minimization. Protect living people, omit their identifying details from external searches by default and anonymize shared exports unless explicitly authorized.
- **Q22, Q39** — Offer Guided, Independent (default) and Persistent operation. Recommend Astra persistent mode for challenging, verifiable work when supported. Detect availability and activation where possible. Never claim persistence from a user request alone. Prioritize leads, checkpoint batches, recover after interruptions, reassess stalled searches, pivot within scope and summarize outcomes. Stop at goal, deadline, withdrawal or exhaustion of authorized routes.
- **Q24** — Correspondence and translated requests are drafts only. No sending capability. Place a sender-facing reminder above every archive draft about workload, checking available holdings, limiting requests to genuine needs, respecting response times and avoiding duplicates. Keep it outside the letter. Track user-reported replies. This supersedes the earlier proposal to allow authorized sending.
- **Q25** — Offer direct disclosure, prior warning or topic exclusions for unexpected sensitive discoveries. Respect scope without changing evidence.
- **Q26, Q27** — When available and authorized, coordinate parallel workers on distinct tasks, deduplicate work and reconcile results. Independently verify consequential discoveries. Use a separate verification pass when an independent reviewer is unavailable and disclose the limitation.
- **Q28** — Audit shareable exports for living people, identifiers, hidden data, images, metadata, links and local paths. Flag unresolved risks before sharing. Private backups remain private.

## Family reference

- **Q29–Q32** — Make offline HTML the primary exploration format. Provide pan, zoom, rerooting, branch controls, remarriages, half-siblings, blended families, biological, adoptive and other ties, and clear uncertainty. Link people to profiles with aliases, originals, portraits, documents, life events, places, education, work, service, relationships, memories, hypotheses, sources and questions. Omit empty sections. Connect each claim to evidence, confidence, reasoning, translations, transcription and available scans.
- **Q33, Q34** — Maps and historical context are separate options, both off by default. Distinguish approximate locations, historical jurisdictions, changing borders and modern names. Cite context separately from personal experience.
- **Q35, Q36** — Support selected languages, original text and right-to-left layouts. Separate the family view from a dashboard of changes, discoveries, leads, contradictions, coverage, priorities and questions. Omit expenditure under the Q23 override.
- **Q37** — Prioritize HTML, GEDCOM and full private ZIP backups. Also support printable PDF, CSV and JSON. Explain format losses and test imports and round trips.
- **Q76** — Restrained archival styling, legible type, warm neutrals, accessible evidence indicators, responsive tree navigation, light and dark modes and prominent original documents.

## Packaging and maintenance

- **Q38–Q42** — MIT distribution with third-party notices. Use Python standard library and SQLite for core operations. Preflight detects prerequisites and installs missing dependencies within host permissions. Load optional OCR and other features only when needed. Aim for agent-guided installation from a repository. Target Codex, Claude Code, Gemini CLI, Cursor and compatible hosts. Test macOS, Windows and Linux through CI. Publish only verified compatibility claims.
- **Q43–Q46** — Offer updates on request with change summary, backup, versioned migration and verification. Never silently upgrade. One installation can host isolated projects. Use relative paths and verified portable backups excluding secrets and machine configuration. Handle operations conversationally for nontechnical users.
- **Q47–Q49** — No populated public demo. Provide a concise README, installation and quick start, example conversations, capabilities, limitations, privacy, backup, recovery, troubleshooting and contribution guides. Give the project a distinct identity once named.

## Investigation methods

- **Q50–Q52** — Track competing hypotheses, contrary evidence and discriminating checks. Compare candidates by identity, family, place, occupation and chronology. Keep uncertain people separate and merges reversible. Explain and track aliases, script conversions, name changes, religious names, diminutives and likely reading errors.
- **Q53, Q54** — Use friends, associates, neighbors and collateral descendants to answer relevant questions within privacy and scope.
- **Q55–Q57** — Inventory surviving dates, missing volumes, jurisdictions, languages, digitization, indexes, access and coverage. Support systematic unindexed image review, reusable transcripts and uncertain readings. Differentiate unreadable, inaccessible, missing, unindexed, bounded no-match and reasoned negative evidence.
- **Q58, Q59** — Explain ranking by evidence value, discrimination, likely success, cross-question benefit, reliability, access, effort and user priority. Allow overrides. Save effective searches, navigation and failed approaches per project.
- **Q60, Q61** — Maintain a watchlist. Offer scheduled rechecks only by opt-in through a supporting host. Periodically challenge foundational conclusions and seek disconfirming evidence.

## Verification and release

- **Q62–Q66** — Apply the Genealogical Proof Standard as guidance without certification claims. Seek sufficient coverage, cite sources, correlate evidence, resolve conflicts and write reasoned conclusions. Flag chronological, geographic, calendar, identity and relationship anomalies without discarding originals. Preserve permitted sources with stable references, retrieval dates, checksums and translations. Make conclusions reproducible. Offer whole-tree audits of unsupported links, missing citations, coverage gaps and research opportunities.
- **Q67, Q68** — Test integrity, migrations, concurrency, recovery, correction propagation, reversible merges, coverage, redaction, multilingual output, HTML, GEDCOM and cross-platform installation. Map each reproducible defect in both initial reviews to regression tests or document removal of the affected feature. For substantial releases seek independent full-package reviews by multiple models when authorized and available. Reconcile and retest.
- **Q69, Q70** — Semantic releases, changelog, tags and separately versioned schemas and artifacts where needed. Each internal milestone produces a tested result. Hold public release until complete.
- **Q71, Q72** — Validate migration on an isolated private copy only. Keep the original untouched. Exclude private content from public code, fixtures, screenshots and documentation. Prepare locally and require separate explicit publication approval.
- **Q74, Q75, Q80** — Reuse host browsing, OCR, scheduling and coordination. Keep entry instructions small, load references progressively, query targeted evidence and produce compact handoffs. Reject additions that drift into an independent genealogy application.
- **Q78, Q79** — Credit Denis Vitchevsky and third parties. Version this decision record, including superseded choices and rationale. Review changes against it.

## Release gates from prototype reviews

1. Commit authoritative state before reporting success. Validate nested paths, safely resume partial installation, recover missing intake explicitly and document restoration from verified snapshots. Separate transaction success from display failures.
2. Preserve case-sensitive identifiers. Distinguish page and side, current task position, unresolved gaps and range completion. Reinspect with explicit correction semantics. Reassess after repeated inconclusive work even when free.
3. Require traceable sources for evidence and reasoning for conclusions. Prevent accidental Git inclusion and minimize private command-line data. Safely render untrusted text. Test Unicode, relocatable commands and privacy audits.
4. Keep work coordination independent from provider billing. Remove obsolete finance options and reject unsupported flags clearly. Test the absence of purchase, send and automatic renewal paths.

## Internal milestones

1. SQLite engine, evidence model, migrations and reliability regressions.
2. Preflight, installation and interview.
3. Research reasoning, durable progress and host-specific persistence.
4. Interactive HTML and dashboard.
5. Imports, exports, backup and restoration.
6. Cross-platform testing, independent reviews and fixes.
7. Documentation, identity and local release preparation.

**Q81** — Implementation through all milestones approved. Publication remains a separate decision.

### Retrieval preference · 27 December 2026

Prefer permitted local reuse, structured queries and direct downloads with local filtering over repeated browser interaction. Preserve original-source verification and respect authentication boundaries. Record effective routes.
