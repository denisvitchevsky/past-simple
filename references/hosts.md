# Host and session guide

Capabilities vary by installation, model, account and project policy. Check the available tools and any explicit runtime signals. Never infer account access from a familiar brand name. Use the user's active project and permissions. Avoid global configuration changes.

| Host | How to work |
| --- | --- |
| Codex | Use the discovered past-simple skill, or read its SKILL.md directly. Invoke scripts from the family workspace. Check the active mode and any explicit deadline before recommending a longer run. |
| Claude Code | Run `/past-simple` in the private project. See [Claude](#claude). Keep sensitive work in the intended workspace. Use the host’s permission prompts and existing file tools. |
| Gemini CLI | If skill discovery is available, check the installed skill name. Otherwise ask the host to read the local entry point. Check shell and search access independently. |
| Cursor | Use an agent with the private project open. Reference the local SKILL.md and avoid putting private material in a shared code workspace or index. |
| Other hosts | Provide the entry point and allow the agent to read referenced files on demand. Without local execution, offer an interview and research plan only. |

These are operating instructions, not a compatibility matrix. Do not claim a host was tested unless there is release evidence. Consult current host documentation before suggesting unfamiliar configuration steps.

## Claude

**Claude Code on your computer.** Install the complete folder at `~/.claude/skills/past-simple/`. Open Claude Code in the private family folder and type `/past-simple`. If missing, check for a nested folder, restart and check [skill discovery](https://code.claude.com/docs/en/skills). Keep ordinary permission prompts. The agent needs to read the skill and run Python in the project. Grant only the access needed for the current step.

**Long searches.** Agree on scope, checkpoints and a stopping condition. After each bounded lookup save progress to the journal. After interruption, open the same folder and use `/past-simple Resume my project` in a new session or [resume a conversation](https://code.claude.com/docs/en/cli-reference) with `claude --resume`. Always run the journal resume command before continuing. Reconcile open tickets and check the deadline. A saved conversation does not keep research running.

**Cowork and Claude.ai.** Check the [custom skill upload instructions](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) and workspace policy. Local Claude Code installation alone does not enable a hosted skill. Verify file access, Python, durable storage and export before using personal data. Use `--check-host --host cowork` or `--check-host --host claude-ai` in a dedicated folder if execution is available.

**Claude API.** [Code execution limits](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) restrict network access and package installation. Use `--host claude-api` for that sandbox. Use only approved supplied sources there. A client providing separate tools must check permissions independently. If storage is temporary or unknown, keep the interview in chat and transfer an approved summary to a private durable project before setup.

## Research pace

Every pace uses the same interview, review and explicit launch. Persistent mode never starts research by itself. After launch follow the [question backlog](resume.md) rules across batches and interruptions.

- **Guided.** Ask before switching to a new branch. Continue already approved checks.
- **Independent.** Default. Follow the agreed question across related sources. Pause for a change of scope or a material privacy decision.
- **Persistent.** Recommend Astra persistent mode when an extended investigation has measurable progress, such as comparing several candidate households across known volumes. For example, “There are four indexed volumes and three unindexed ones. Persistent mode could help work through them in order. I’ll stop when parentage is established or these routes are exhausted.” The user controls the host setting. Check explicit mode signals. If unavailable say activation is unverified, work within the current run and save a resumption point. [OpenAI’s overview](https://openai.com/index/introducing-gpt-6-3-astra/) explains the capability.

## Extended investigations

1. Save one research question, ranked leads, permitted alternatives, exclusions, stop conditions and an optional deadline with its offset. Check scope and time before each batch. Long runtime gives no additional permissions.
2. Choose one bounded range or discriminating lookup. Check prior work before fetching. Reuse transcriptions and split inspected ranges at gaps. Commit observations before asking for more material. Confirm the next legal range independently of previous unreadable pages.
3. After three inconclusive completed searches, three checkpoints on a long task, or sooner when the method is weak, record why a changed approach could resolve the question. Use the [lead assessment](exhaustion.md) to switch methods or park the lead with a reopening condition. Never repeat a search to fill time.
4. After interruption or context loss, start with `resume` and [the research card](resume.md). Check latest relevant corrections and unfinished work. Reconcile partial work before claiming new work. Resume within the original deadline and current scope.
5. Stop at the agreed outcome, user stop, time limit or exhaustion of useful authorized routes. Record findings, contradictions, reviewed scope, open work and next discriminating check. Give the user a concise delta and file locations.

Use parallel agents only when both host and user authorize them. Assign distinct work and worker identities, with minimum necessary evidence. Use [asset ownership](retrieval.md#coordinate-acquisition) to avoid duplicate retrieval across questions. Coordinate through the journal or isolated notes if agents cannot share a store. Keep one coordinator responsible for resolving contradictions and publishing results. For verification, give a second reviewer the question and raw evidence without the proposed answer. If no independent worker is available, re-read the evidence in a separate pass and disclose that limitation.

Track dependencies worth revisiting, such as a digitization announcement or a newly identified alias. Schedule rechecks only with explicit opt-in and a host scheduler. Define the query, cadence, timezone, notification preference and end condition. Keep private names out of public task titles. Without a scheduler, save the watchlist for the next visit. A checkpoint cannot keep an agent running.
