# Privacy and sharing

## Before an interview

A local database keeps project files on your device. The AI host can still send prompts, tool results or file contents to a provider. A synced directory can upload those files automatically. Review host settings before continuing. If material must stay on the device, use a verified local environment or work from a nonidentifying extract. Avoid pasting more than the question requires.

Keep each family in a separate folder you control. Use a location outside Git, shared drives, synced folders and public websites. Limit access to the intended account. The journal's ignore file cannot protect tracked files, work files outside the journal or a forced Git add. Treat snapshots, recovery copies, temporary files, logs, screenshots and unencrypted ZIP backups as sensitive.

## Working rules for the agent

- Default to deceased subjects in external searches. Treat unknown living status as living. People who may be alive can appear in the private tree. By default omit their names and identifying details from online queries, even when researching someone else. Use opaque record IDs. Minimize identifying details in queries, prompts, output, filenames and terminal history. Supply private input through a protected local file or stdin. Avoid sensitive CLI arguments. Do not use an external OCR, translation or storage service for private material without specific authorization.
- Use the narrowest relevant portion of a document. Avoid ingesting account identifiers, keys, session cookies, signed URLs or payment details. Never request credentials. Respect access terms and copying restrictions even when the user has a subscription. Skip separately billable or uncertain operations. The skill provides no billing controls or cost guarantee.
- For DNA match exports, confirm the exact scope before reading. Prefer a redacted extract with pseudonymous IDs, the reported relationship range and only the comparison fields needed. Do not ingest raw genotype files, upload genetic data, identify living matches through public searches or infer parentage from a match estimate alone.
- Agree on advance warning, direct disclosure or exclusions for sensitive findings. Respect exclusions and pause before revealing protected details, including in summaries and generated artifacts. Search existing catalogs, databases and scans. Draft correspondence locally for the user to send themselves. Never contact any person or organization, submit an inquiry or record request, post to a forum or publish through this workflow. This includes free requests and online forms.
- Verify the audience and minimum evidence before delegation. A second agent may use a different service. Share no sensitive records without appropriate authorization.

## Before handing over a copy

Use an explicit allowlist of approved fields and deceased people. Review source titles, relationship endpoints, narrative fragments and dates for indirect identification. Keep private reports, the database, backups, DNA material, research dashboard and original scans separate. Default to a fresh sanitized HTML export. Any new content invalidates the prior review.

1. Check the actual file, including hidden HTML, scripts, JSON, links, embedded data, local paths, filenames, attributes and translations. Inspect images and metadata, or exclude the images. Verify that loading the file needs no external requests.
2. Run the available share check. Search for known private names, aliases, identifiers and addresses locally without exposing them as command arguments. Review initials and one- or two-letter names manually, including former names. For several scripts with word breaks the automated check matches these as whole tokens, including punctuation-separated initials. It can miss names embedded inside longer strings. Inspect what the automated check might miss, including information about living relatives in a deceased person's profile.
3. Open the candidate offline and test navigation. If anything remains uncertain, keep it private and state what still needs review. A passing scan cannot establish consent or guarantee anonymity.

## Corrections and removal

Use corrections for ordinary research mistakes so previous readings can be reconstructed. For deliberate removal, preview the affected records and obtain specific authorization before irreversible action. Finish the research session before previewing removal. The redaction preview lists the chosen record, dependent items discovered in current and earlier revisions and every affected snapshot and generated HTML copy. It can include tasks, observations and conclusions. The command removes the listed items and their versions, then attempts to remove every listed file. This discards recovery points for unrelated research as well. Check the exact preview with the user before repeating the same command with --confirm. Review cleanup warnings and rerun checks afterwards.

Check Research/gallery.json, derivative page previews, staged files, the original interview, session focus, free text, attachment files, drafts, exports, old backups, logs and synced locations separately. Unstructured references cannot be reliably identified by the program. Do not claim complete erasure. Report residual data and obtain separate approval before removing any other copies.

## Additional safeguards

Resume excerpts and lookup hits can contain private information. Share only the necessary excerpts with authorized reviewers. Use opaque asset keys, recheck permissions and avoid recording search credentials. Print scope never removes private data from HTML.

Sharing checks examine decoded text including quoted names, historical names and aliases of protected people, and relative Research paths. The find command checks past as well as current entries. They cannot infer identity from abbreviations or detect every disclosure. A merge or split revokes both profiles' approvals. A group with any living or unknown member is excluded from sharing. JSON and CSV retain separate records and grouping information. These private files can reveal both identities.

Event redaction lists questions to reopen and ticket links to clear. Inspect both lists before confirming. Affected assessments and matching revisions are removed. Review remaining evidence before resuming a flagged lead. If `check` detects an earlier missing observation, preview `redact events ID` for that missing ID and seek specific authorization before clearing the surviving references.

Redaction previews include all saved session focus fields to be cleared, including unrelated sessions. The command removes these only on confirmation. The find command also checks saved session focus. See the preview before deciding. Store private projects outside Git. Ordinary exports and backups are refused within a Git worktree even if an ignore rule exists.

Historical-only matches are listed separately by revision in the preview. When a corrected record no longer refers to the subject, the matching old versions are removed and the current record is preserved. The journal takes a new post-redaction snapshot. This is logical removal from managed records. No guarantee of forensic erasure is made for temporary files, deleted disk pages, independent copies or earlier backups. Unicode comparisons ignore common formatting characters and accent marks, which can also cause false alarms.

Private references can show change reasons and session times. Sharing candidates exclude this history. The viewer stores only two revision numbers under a project-specific hashed key in browser local storage. Clearing site data resets reading progress. Readers sharing the same browser profile and file can share read state.
