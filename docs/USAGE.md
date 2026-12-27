# Using Past Simple

## Five-minute start

Follow the [installation steps](https://github.com/denisvitchevsky/past-simple#get-started) or give your agent the path to an existing copy of `SKILL.md`. Start a new session in a separate private folder for each family. You can work in any language and keep names in their original spelling.

> Use past-simple here. Start with my grandfather’s birthplace. I can describe the village but I don’t know its modern name. Work only from my recollections for now.

You can give approximate answers, skip questions and correct earlier statements. Initials are fine. The agent should summarize the research question, family sketch and privacy choices, then wait for confirmation. The private draft tree updates during the interview. When the remaining questions need records, the agent recommends a plan. Choose **Start research**, **Keep adding details** or **Save for later** in chat. Expect up to three rounds across all branches, or one for quick start. More rounds are optional. Both routes wait for your explicit launch. During research the agent groups optional questions for a stopping point. If two people were confused, describe the difference in your own words.

> That address came from my aunt. She was unsure of the year. Keep her exact wording and show the competing dates separately.

> Resume the last search. Which pages did we actually read, and what record would help distinguish the two candidates?

> Audit the link to my great-grandmother. Show the strongest source, any conflicting readings and what would change your conclusion.

A direct question can be answered without creating a journal. For archival research the agent needs access to the selected sources. Many hosts can read private files remotely. Read [privacy choices](PRIVACY.md) before supplying documents. A project saved on disk is idle until an agent works on it.

After launch the agent can use authorized direct access, Firecrawl or isolated headless browsing when available. It asks before opening a visible research tab. Headless sessions do not inherit your browser logins.

## Picking up a search

Ask the agent to use the [research card](../references/resume.md). For example, “Resume my last open question. Check the alternate spelling in saved transcriptions before searching externally. Show me the strongest contradictory evidence.” The agent can read the confirmed scope excerpt and active task, then request the specific record it needs. If a worker already fetched a permitted image, a second question can reuse that image while preserving its own search history.

## Manual installation

Extract a trusted copy into a folder named `past-simple` containing `SKILL.md`, `scripts`, `references`, `assets` and the included notices and guides. Keep the tree intact. Use the host’s documented skills directory or pass the absolute path to SKILL.md directly. For Codex an example user-level location is `~/.agents/skills/past-simple/`. If the host has not discovered it, reopen the session or refer to the file directly. See [host notes](../references/hosts.md). The genealogy interview is included. No separate grill-me installation is needed.

For [Claude Code](../references/hosts.md#claude), verify `~/.claude/skills/past-simple/SKILL.md` exists. From your private project folder you can test Python, SQLite writes and hard links before creating a journal.

```sh
python3 "$HOME/.claude/skills/past-simple/scripts/preflight.py" --check-host --host claude-code
```

This removes its temporary files and makes no network requests. Verify storage durability and privacy separately. Launch `/past-simple` in Claude Code when ready.

To update, close active workers and replace the installed skill folder with the extracted release. Keep the private project folder separate. If you customized the skill, save those changes before replacing it.

The core uses Python 3.9 or newer with SQLite. Prefer a currently maintained Python release. If absent, ask the agent to use an authorized package manager or install Python from [python.org](https://www.python.org/downloads/). Verify the selected interpreter can import sqlite3. No pip installation is needed for the core. Optional tools for OCR, PDF extraction or browser rendering can be installed when the task calls for them and the host permits it. Detecting a program on the system does not mean the agent has used it.

From the new private project directory, run the following, substituting the real skill location. These commands prepare the workspace. They do not start research.

**macOS or Linux**

```sh
python3 -c "import sqlite3, sys; print(sys.version, sqlite3.sqlite_version)"
python3 "/path/to/past-simple/scripts/preflight.py" --install
python3 "/path/to/past-simple/scripts/work.py" --help
```

**Windows PowerShell**

```powershell
py -3 -c "import sqlite3, sys; print(sys.version, sqlite3.sqlite_version)"
py -3 "C:\Tools\past-simple\scripts\preflight.py" --install
py -3 "C:\Tools\past-simple\scripts\work.py" --help
```

Setup and the workspace check refuse Git worktrees, including nested folders. Move an existing project intact outside Git before backup or export. Check cloud sync settings yourself because setup cannot reliably detect them.

The preflight creates `genealogy-journal/` in the current directory. It reports INTERVIEW or RESUME. Hand control back to the agent to follow [intake](../references/intake.md) or [the journal guide](../references/journal.md). If local execution is unavailable, keep a private draft of answers and ask for a research plan. No database or interactive reference exists until setup succeeds.

## Exploring the results

Ask the agent to regenerate the HTML after updating the project. The agent saves `genealogy-journal/reference.html` without opening a browser. Open it yourself and refresh the same tab after updates. Select a card to change the profile while keeping the tree in place. Use + to reveal relatives or Center tree here to change the layout. Pinch over the tree to zoom, or use the zoom buttons. Ordinary scrolling still pans. Source links follow the current tab unless you choose otherwise. Keep the private file with its Research folder for linked documents. Choose Research beside the tree controls to review unfinished work. Family tree returns to your place. If the project has its own evidence.html beside the tree, the private dashboard also links to that index. Ask for a separate sanitized sharing candidate before distributing any result.

You can use any language, script or mixture in the interview and family records. The viewer currently offers English, Russian and Hebrew for interface controls. Record translations must be supplied separately. Preserve original spellings and reading uncertainty. Maps and historical context are opt-in and require relevant data. For a person or a branch, see [print options](EXCHANGE.md#print-options). A location in an old record may have a different modern name. Ask which date and place the agent used. A link in a source can require online access.

## Backup and recovery

Use [exchange procedures](EXCHANGE.md) for portable backups, restore and format limits. In this section each command fragment follows the quoted absolute path to scripts/work.py with the appropriate Python launcher. Use project-relative file names. Stop other writers first. Use trusted backups from the same project.

- **Routine backup.** Use `backup before-update.zip` with a fresh filename and verify a restore in a new folder. For example, run `restore before-update.zip trial` to create a new trial/ folder with its own genealogy-journal/. Verify the restored project from inside trial/ using check and status. Keep the ZIP private. It contains the database, intake and managed Research files. Preserve originals stored elsewhere separately. Keep at least one verified copy outside the working folder.
- **Before changing the database.** Use `snapshot` and keep the returned location. The journal keeps the ten newest verified automatic snapshots for this project. Manual snapshots, migration copies and older unmarked files are outside rotation. Redaction still removes snapshots. Distinct record revisions are retained for provenance and former-name checks. Repeated flags without a change do not add revisions. Snapshots contain only SQLite data. They cannot recover the interview or scanned documents.
- **Interrupted work.** Use `resume` and inspect open tasks before retrying a command. When the database passes `check`, rebuild derived files with `refresh` and regenerate the HTML. Never infer that a transaction failed from garbled terminal output.
- **Missing or changed interview.** Preserve the current files. Restore the agreed INTAKE.md from a matching backup, or reconstruct and reconfirm the scope with the user before any new research. Do not authorize work from a blank draft.
- **Damaged database.** Stop all workers. Preserve a complete copy of the folder including any SQLite sidecars. Prefer a verified full backup restored separately. For database-only recovery, identify the newest valid snapshot in this project’s genealogy-journal/snapshots/ directory and work in an isolated copy. Run `recover FILE` with the snapshot path. Check `check` and `status`, reconcile newer changes and outstanding work, then regenerate the outputs. Retain the original until the result has been verified. Never delete database sidecars to force a restore.
- **Moving or updating.** Update the skill only on request. Review the changelog and schema versions, make a verified backup, stage the new skill separately and test an isolated restore first. Follow release-specific migration instructions. Compare record counts, source links, the interview, open leads and a generated HTML file. If unsupported, keep the matching older release. A legacy JSON journal requires a reviewed import into a new project. Do not initialize over it.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Skill missing | Check for a nested ZIP folder and locate SKILL.md directly. Ensure its sibling folders were extracted. |
| Wrong project or missing journal | Verify the current directory before setup. Run from the family folder, outside the skill and the journal itself. |
| Python missing or wrong version | Check the interpreter path and version. Try the system's Python 3 launcher or install a supported interpreter. |
| Access denied or linked path rejected | Use a private, writable local directory with real files. Check host workspace permissions. |
| OCR or search unavailable | Use authorized manual transcription or supplied extracts. Save the limitation with the lead. |
| Browser opens a blank tree | Check whether people exist, the viewer is current and local JavaScript is enabled. A public copy excludes unapproved people. |
| Source link unavailable | Verify its recorded locator, access conditions and relative Research path. Keep unavailable pages recorded as gaps. |
| Archive unavailable through subscription | Follow the provider’s rules. Ask for an authorized extract if needed. Never share login details. |

## Documents and photos

In your private tree, open a thumbnail or choose **View all** on a profile. The collection also has a **Documents & photos** tab. Filter by person, year, place, archive, type or review status. Search captions, titles, locators and readings. A related record may concern a relative or a tentative link. Check the cited claims in the reader.

Use the arrows to change pages, pinch or use + and − to zoom, drag to pan, rotate a scan, or choose Fit to reset. Escape closes the reader. The original PDF opens separately in the same tab using your browser’s PDF support. Keep Research/ beside the HTML. A large book may have only selected page previews. Under Research, open **Research files** for supporting material kept out of family galleries. The separate sharing candidate excludes the private document collection.

## What’s new

Open **What’s new** in the private reference after rebuilding. Choose a category or **Since your last visit**. Select a name for its profile, expand a finding for its evidence, or open a scan. In **Documents & photos**, change **Default order** to **Recently added**.

The first visit sets a baseline. Later openings compare against the last load. **Unread** keeps accumulating until **Mark all as read**, including when you view one person. Browser storage is local to the browser profile and can depend on the file location. When unavailable, use the dated list instead.

The feed groups records by UTC date and session when available. It shows each addition with current evidence and the latest substantive revision per record, including its recorded reason when available. Review flags alone stay out of the feed. Document dates use first journal attachment, falling back to source creation for older records. Changes made only to the optional gallery catalog have no journal timestamp.

## Repeatable HTML builds

Run these subcommands with the absolute path to `scripts/work.py` from the private project folder. The first example saves an initial focus and language for subsequent builds.

```text
html --focus P1 --lang ru --scope branch --compact
html
html --check
```

- Private `html` and interview `draft` builds remember explicit display choices in the journal. Plain `html` reuses them. Projects without saved settings start in English with automatic focus, full print scope and optional features off. For older projects, explicitly set preferred options on the first build. In-page controls affect the current browser view only.
- Set `--lang en|ru|he`, `--focus ID` or `--no-focus`, `--scope full|person|branch`, and `--compact` or `--no-compact`. Private `html` also remembers explicit `--maps` and `--context` choices. Disable with `--no-maps` and `--no-context`. Print scope never redacts private data.
- `html --once --lang he` writes a temporary edition to the usual file and leaves saved preferences intact. Verify with `html --check --lang he`, then run `html` to return to the saved edition. `html --reset-view` restores defaults before applying any supplied flags.
- `html --check` compares the current private file byte for byte with a fresh render without writing either settings or HTML. A mismatch can mean changed journal data, updated code, different options, changed catalog or preview availability, a changed evidence index link, or a direct edit. Reconcile the inputs and regenerate. Never edit the output. Verify linked files separately with `check`.
- Sharing candidates and PDF exports have independent settings. Run `share-check` for the sharing candidate and review it manually. Private settings travel with database backups and snapshots. Restoring a snapshot also restores its preferences.
