# Contributing to Past Simple

Start with the [user experience](README.md#get-started) and the [agent entry point](SKILL.md). Use invented families and temporary projects for development. Report [security and privacy issues](SECURITY.md) privately.

## How the code fits together

The agent interviews the user, interprets records and decides which authorized lead to follow. Python owns the journal, checks evidence links and generates the viewer. A family project lives outside the skill and outside Git. Run the two entry points from that private directory using their absolute paths.

1. `scripts/preflight.py --install` creates or checks `genealogy-journal/`. The agent saves the interview in `INTAKE.md` and uses `draft` to build the first private tree.
2. `scripts/work.py resume` reports the current phase. After explicit user approval, `confirm` records scope and `start --user-ready` opens research. The agent must obtain consent. The CLI cannot interpret a conversation.
3. `begin` reserves a search, `complete` records observations and `resume` recovers pending work. The SQLite journal stores evidence, revisions and session state. Original files live under `Research/`.
4. When closing, settle tasks and run `finish` before `html` and `html --check`. Rebuild generated pages from the journal. A sharing candidate goes through separate privacy checks and manual review.

### Where to make a change

| Concern | Owner | Tests in `tests/` |
| --- | --- | --- |
| Interview, tools, privacy and research practice | `SKILL.md` routes to specific procedures in `references/`. User guides and the [command contract](docs/CONTRACT.md) live in `docs/`. | `test_claude`, `test_sessions` |
| Commands and session lifecycle | `scripts/work.py` dispatches commands and refreshes handoffs. `workflow.py` coordinates retries, workers and acquisition. | `test_sessions`, `test_workflow` |
| Persistence and recovery | `store.py` owns SQLite transactions, revisions and snapshots. `backup.py` verifies portable backups. | `test_recovery`, `test_exchange` |
| Search and evidence | `lookup.py` finds local material. `research.py` manages evidence, identity, coverage and dependencies. `assessment.py` checks decisions to change methods or close questions. | `test_lookup`, `test_evidence`, `test_assessment` |
| Family and research views | `views.py` selects settings and builds pages. `history.py` and `media.py` enrich records. `render.py` embeds `assets/viewer.js` and `viewer.css`. | `test_build`, `test_viewer`, `test_media` |
| Privacy | `sharing.py` screens public copies. `redaction.py` previews and applies approved removals. | `test_privacy`, `test_assessment` |
| Import and export | `exchange.py` handles JSON, CSV and format dispatch. `gedcom.py` and `printing.py` handle family-tree transfer and PDF output. `managed_files.py` checks paths and safe file creation. | `test_transfer`, `test_exchange` |
| Distribution | `tools/package_skill.py` lists the shipped files. `agents/openai.yaml` provides optional interface metadata. | `test_package`, `test_claude` |

## Before submitting

- Reproduce the issue using a fictional case. Add a test for the observable behavior, including failure or recovery where relevant. Shared CLI fixtures live in `tests/project_case.py`.
- Run `python3 -m unittest discover -s tests -v` from the repository root. Linux CI runs the browser interaction tests separately.
- Keep instructions in one place and link to them where needed. Update the contract for command changes. Keep private records, credentials, host settings and local paths out of the repository.
- Keep the existing CLI and project formats compatible where possible. Document transfer losses, migrations and rollback. Test upgrades on disposable copies.

## Build a release

Use a clean checkout. Review new runtime files and add them to the package list. Keep the license and third-party notices. The installer excludes repository previews, tests, CI and contributor files.

```sh
python3 tools/package_skill.py ../past-simple.zip
```

Check the extracted ZIP in isolation and verify the published checksum. Update the badge, installation links and Git tag together. Put release notes on GitHub. Publish only with maintainer authorization.

## Regional research

Run the [offline research exercise](tests/cases/README.md) for reasoning changes. For source updates, review the pinned [upstream revision](assets/ex-ussr/NOTICE.md) and license, diff notes, links and classifications, remap every numbered route in scripts/sources.py and update the snapshot tag and digest. Keep previous tags distinct. Rebuild with python3 tools/import_catalogue.py PATH_TO_REVIEWED_CHECKOUT. Check resulting routes against expected titles. Never fetch updates at runtime. Test optional image creation with Pillow in an isolated environment.
