<h1 align="center">Past Simple</h1>

<p align="center">
  <strong>A genealogy skill for AI agents</strong><br>
  Start a family tree or pick up one you already have.<br>
  Check a relationship, trace a move, or explore one branch at a time.
</p>

<p align="center">
  <a href="https://github.com/denisvitchevsky/past-simple/actions/workflows/tests.yml"><img alt="Past Simple checks" src="https://github.com/denisvitchevsky/past-simple/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/denisvitchevsky/past-simple/releases/tag/v0.1.0"><img alt="Stable release 0.1.0" src="https://img.shields.io/badge/release-0.1.0-a3195b"></a>
  <a href="docs/USAGE.md"><img alt="Python 3.9 or newer" src="https://img.shields.io/badge/Python-3.9%2B-176b91"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-36742f"></a>
</p>

<p align="center">
  <a href="#get-started">Get started</a> ·
  <a href="docs/USAGE.md">User guide</a> ·
  <a href="docs/PRIVACY.md">Privacy</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="https://github.com/denisvitchevsky/past-simple/releases">What’s new</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/preview/viewer-dark.jpg">
  <img width="100%" src=".github/preview/viewer-light.jpg" alt="Lena Bell’s family tree and timeline. Solid lines connect her to her documented parents. A dashed line marks May as a possible sister based on family testimony.">
</picture>

**Was Aunt May really Lena’s sister?** In this fictional example, Lena’s birth register names both parents. Her daughter remembered an “Aunt May.” The dashed line keeps that possibility visible while you look for a record naming May’s parents.

## Get started

### 1. Install Past Simple

Copy this into your AI agent’s chat. The release ZIP includes the skill, guides and viewer. Tests and repository previews stay on GitHub.

```text
Download https://github.com/denisvitchevsky/past-simple/releases/download/v0.1.0/past-simple-0.1.0.zip
Review SKILL.md and the scripts, install the past-simple folder and check you can
read local files and run Python 3.9 or newer with SQLite.
```

<details>
<summary>Prefer to install it yourself?</summary>

[Download the release ZIP](https://github.com/denisvitchevsky/past-simple/releases/download/v0.1.0/past-simple-0.1.0.zip), extract it, and move the `past-simple` folder into your agent’s skills directory. The [release notes](https://github.com/denisvitchevsky/past-simple/releases/tag/v0.1.0) include a SHA-256 checksum.

For **Claude Code**, place the extracted folder at `~/.claude/skills/past-simple/`. Open Claude Code in your private family folder and type `/past-simple`. [Claude setup and recovery](references/hosts.md#claude)

For **Codex**, place the extracted folder at `~/.agents/skills/past-simple/`. To work on the skill itself, you can instead clone the full repository, including tests and previews.

```sh
git clone --branch v0.1.0 --depth 1 https://github.com/denisvitchevsky/past-simple.git ~/.agents/skills/past-simple
```

Check that `SKILL.md` sits directly inside `past-simple/`. [Setup for other agents](references/hosts.md)

</details>

### 2. Start your family project

Open a new session in an empty, private folder outside Git and synced drives. Your agent may send files to its provider. [Review privacy options](docs/PRIVACY.md) before sharing personal records.

Tell your agent what you want to find out, in any language. Pick one example below and adapt it, or just describe your project in your own words.

**I’m starting from scratch**

> Use Past Simple to help me start a family tree. I only know a few names and where my grandparents lived. Ask me what I remember.

**I already have a tree on a genealogy site**

> I have a tree on MyHeritage. Use Past Simple to continue my research. Help me bring over a copy and check which relationships on my dad’s side have sources.

If your site offers a family tree export, look for a GEDCOM file (`.ged`). Past Simple can [import supported records](docs/EXCHANGE.md#gedcom-scope) from a copy. Keep the original. You can also start with a screenshot of just the branch you’re interested in.

**I want to focus on one person**

> Use Past Simple to trace my grandmother’s life before she moved to Canada. I’m interested in where she lived and worked. Leave the rest of the tree alone for now.

**I want to check a family story**

> Use Past Simple to find out whether the man we called Uncle Joe was my grandfather’s brother or a close family friend.

**I have documents to sort through**

> Use Past Simple to compare these two marriage records. Could they be for the same couple? Work only from the files I provide.

The agent asks up to three short rounds of questions by default. Review the draft, correct anything it misunderstood, then say **Start research** when you’re ready. You can also **Keep adding details** or **Save for later**.

## Going deeper with persistent mode

A search for one birthplace can mean reading hundreds of unindexed pages, checking several spellings and comparing families with similar names. For work like this, we recommend [GPT‑6.3 Astra’s persistent mode in Codex](https://openai.com/index/introducing-gpt-6-3-astra/) or a similar option in your agent.

Enable it in your host, then give the agent a specific question and a stopping point when you’re ready to begin.

```text
Start research. Find my great-grandfather’s birthplace.
Compare records across the archives we agreed on. Try alternate spellings
and investigate conflicting evidence. Keep the family tree updated.
Stop when the evidence establishes his birthplace or you’ve exhausted
the available leads. Tell me what remains uncertain.
```

Past Simple records which pages the agent checked and where gaps remain. If a lead goes cold, the agent can try another source. After an interruption, it can use the journal to resume from the last checkpoint.

Long runs can use substantial AI and search resources. Check your provider limits and consider setting a deadline. [How extended investigations work](references/hosts.md#extended-investigations)

## Regional research

Much of Past Simple’s Eastern European research guidance comes from **[ex-USSR Kinship Research](https://github.com/DenisSergeevitch/ex-ussr-kinship-research)** by **Denis Shiryaev and contributors**. Their work shaped how Past Simple finds archives, traces changing jurisdictions, examines scans and weighs evidence. If you’re researching family in the former Soviet Union, we recommend exploring their project.

Past Simple can search a local catalogue of 580 archival and community leads. It includes starting points for all 15 former Soviet republics and more detailed guidance for places such as Pinsk, Kyiv and Lviv. The agent consults [regional guides](references/regions/former-ussr.md) and [Jewish genealogy resources](references/regions/jewish.md) when relevant. Catalogue entries are leads whose coverage and current access still need verification.

For [digitized collections](references/scans.md), it can search existing transcriptions for spelling variants and spot gaps in numbered scans offline. Creating optional contact sheets requires Pillow.

## Explore the family archive

Open `genealogy-journal/reference.html` in your browser. The viewer works offline. Keep the adjacent `Research` folder with it so scans and documents stay linked.

| When you want to… | Open… |
| --- | --- |
| See how two people are connected | **Family tree** · Select a person and expand a relationship to inspect the evidence. |
| Read a record yourself | **Documents & photos** · Zoom into a scan and compare it with the transcription or translation, when available. |
| Find the next place to look | **Research** · Review conflicting readings, unanswered questions and archive pages already checked. |
| Catch up after a break | **What’s new** · Browse new people, documents and revised conclusions by session. |

The journal keeps the work between conversations. Open the same folder in a new session and try a follow-up like this.

> Use Past Simple to pick up where we left off. What did we find last time, what have we already checked, and what should we try next?

## Privacy and limits

- **You decide when to search.** The skill uses free sources and access you’ve authorized. It defaults to researching deceased people externally. It can draft an archive inquiry for you. It never contacts anyone, submits a request or makes a purchase. Provider usage limits and charges still apply.
- **Check important conclusions.** An agent can misread handwriting or confuse people with similar names. Open the cited record and compare dates, relatives and places.
- **Keep the working copy private.** Your AI provider may process files remotely. The private HTML can include living people, notes and research history. Generate and review a [separate sharing copy](docs/PRIVACY.md#before-handing-over-a-copy) before distributing anything.

## FAQ

<details>
<summary><strong>When does a lead become a dead end?</strong></summary>

Three consecutive inconclusive searches on one lead trigger [a review](references/exhaustion.md). The agent can retire a spelling search and try a witness’s address instead. Before closing the question as exhausted, it must [account for six avenues](references/exhaustion.md), cite what it checked and say what would reopen the search. A promising avenue keeps the question open. If access is the only obstacle, the question stays blocked.

</details>

<details>
<summary><strong>Do I need persistent mode for Past Simple to remember my research?</strong></summary>

No. **Persistent research** lets a supported agent keep working on an approved question for longer. **Persistent memory** comes from the local journal, which saves findings, citations and unfinished work in ordinary sessions too. The journal cannot keep an agent running or schedule a search. To pick up later, open the same project folder and ask the agent to resume.

</details>

<details>
<summary><strong>What does it cost? Do I need an archive subscription?</strong></summary>

Past Simple is free under the MIT license. Start with your own records and free collections. You can authorize subscriptions you already have. Your AI host and search tools may charge for usage. Set limits with those providers.

</details>

<details>
<summary><strong>Which agents can I use?</strong></summary>

The full workflow needs an agent with local file access and Python 3.9+ with SQLite. The [host guide](references/hosts.md) covers Codex, Claude Code, Gemini CLI and Cursor. Access to websites and signed-in collections varies by host. The interview is bundled.

</details>

<details>
<summary><strong>Can I mix languages and spellings?</strong></summary>

Yes. Give names as you remember them, including nicknames, original scripts and alternative spellings. The agent keeps possible expansions of a nickname separate from documented aliases. The viewer menus are available in English, Russian and Hebrew.

</details>

<details>
<summary><strong>How do I know whether a match is right?</strong></summary>

Expand the event or relationship to inspect the citation and reasoning. A shared name alone is weak evidence. Ask the agent which dates, addresses or relatives conflict with the match and what would settle it. Check the original record when available.

</details>

<details>
<summary><strong>Can I work offline and share the tree?</strong></summary>

The local viewer works offline. Research may use online archives and your AI provider may process prompts or files remotely. Keep the working folder private. Ask the agent to make a separate sharing copy with approved records, then [review it](docs/PRIVACY.md#before-handing-over-a-copy) yourself.

</details>

## Get help

[Report a bug or suggest a feature](https://github.com/denisvitchevsky/past-simple/issues/new/choose) using invented examples only. Keep names, screenshots, files and logs from real projects out of GitHub issues. For accidental disclosure or security flaws, follow the [private reporting instructions](SECURITY.md).

## Guides

- [Installation and recovery](docs/USAGE.md) · [Backups, GEDCOM, CSV, JSON and PDF](docs/EXCHANGE.md)
- [Research methods](references/research.md) · [Reusing evidence](references/retrieval.md) · [Responsible archive requests](references/archive-requests.md)
- [Skill instructions](SKILL.md) · [Journal commands](references/journal.md) · [Reproducible builds](docs/USAGE.md#repeatable-html-builds) · [How the code fits together](CONTRIBUTING.md#how-the-code-fits-together) · [Contributing](CONTRIBUTING.md#before-submitting)

## Acknowledgments

- **Denis Shiryaev and contributors** created [ex-USSR Kinship Research](https://github.com/DenisSergeevitch/ex-ussr-kinship-research). Past Simple adapts their source catalogue, historical jurisdiction data, document tools and research methods. See [what we adapted](assets/ex-ussr/NOTICE.md) and the [original MIT license](assets/ex-ussr/LICENSE).
- **Matt Pocock** created [grill-me](https://github.com/mattpocock/skills). Past Simple adapts its interview approach to help families define a research question before searching. See the [original MIT license](assets/grill-me/LICENSE).

---

Created by Denis Vitchevsky · [MIT license](LICENSE)
