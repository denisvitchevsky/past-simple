<h1 align="center">Past Simple</h1>

<p align="center">
  <strong>A genealogy skill for AI agents</strong><br>
  Build a private family tree, follow the evidence behind each connection,<br>
  and pick up the search where you left off.
</p>

<p align="center">
  <a href="#get-started">Get started</a> ·
  <a href="docs/USAGE.md">User guide</a> ·
  <a href="docs/PRIVACY.md">Privacy</a> ·
  <a href="CHANGELOG.md">What’s new</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/preview/viewer-dark.jpg">
  <img width="100%" src=".github/preview/viewer-light.jpg" alt="Lena Bell’s family tree and timeline. Solid lines connect her to her documented parents. A dashed line marks May as a possible sister based on family testimony.">
</picture>

**Was Aunt May really Lena’s sister?** In this fictional example, Lena’s birth register names both parents. Her daughter remembered an “Aunt May.” The dashed line keeps that possibility visible while you look for a record naming May’s parents.

## Get started

### 1. Install Past Simple

Copy this into your AI agent’s chat.

```text
Install the Past Simple skill from https://github.com/denisvitchevsky/past-simple
Review SKILL.md, install the complete skill folder, and check that you can
read local files and run Python 3.9 or newer with SQLite.
```

<details>
<summary>Prefer to install it yourself?</summary>

[Download the ZIP](https://github.com/denisvitchevsky/past-simple/archive/refs/heads/main.zip), extract it, and rename `past-simple-main` to `past-simple`. Move the whole folder into your agent’s skills directory.

For **Codex**, you can also install with Git from a terminal.

```sh
git clone https://github.com/denisvitchevsky/past-simple.git ~/.agents/skills/past-simple
```

The file `~/.agents/skills/past-simple/SKILL.md` should now exist. [Setup for other agents](references/hosts.md)

</details>

### 2. Start your family project

Open a new session in an empty, private folder outside Git and synced drives. Your agent may send files to its provider. [Review privacy options](docs/PRIVACY.md) before sharing personal records.

Start with whatever you remember, in any language. A name and a place are enough.

```text
Use past-simple to find out who my grandmother’s parents were.
She went by Lena, possibly Helena, and lived near Bristol around 1910.
Ask me what I remember and show me a draft tree before searching.
```

The agent asks up to three short rounds of questions by default. Review the draft, correct anything it misunderstood, then say **Start research** when you’re ready. You can also **Keep adding details** or **Save for later**.

## Explore the family archive

Open `genealogy-journal/reference.html` in your browser. The viewer works offline. Keep the adjacent `Research` folder with it so scans and documents stay linked.

| When you want to… | Open… |
| --- | --- |
| See how two people are connected | **Family tree** · Select a person and expand a relationship to inspect the evidence. |
| Read a record yourself | **Documents & photos** · Zoom into a scan and compare it with the transcription or translation, when available. |
| Find the next place to look | **Research** · Review conflicting readings, unanswered questions and archive pages already checked. |
| Catch up after a break | **What’s new** · Browse new people, documents and revised conclusions by session. |

The journal keeps the work between conversations. Open the same folder in a new session and try a follow-up like this.

> Resume the search for May. Which registers did we already check? What evidence would rule her out as Lena’s sister?

## Privacy and limits

- **You decide when to search.** The skill uses free sources and access you’ve authorized. It defaults to researching deceased people externally. It can draft an archive inquiry for you. It never contacts anyone, submits a request or makes a purchase. Provider usage limits and charges still apply.
- **Check important conclusions.** An agent can misread handwriting or confuse people with similar names. Open the cited record and compare dates, relatives and places.
- **Keep the working copy private.** Your AI provider may process files remotely. The private HTML can include living people, notes and research history. Generate and review a [separate sharing copy](docs/PRIVACY.md#before-handing-over-a-copy) before distributing anything.

## Guides

- [Installation and recovery](docs/USAGE.md) · [Backups, GEDCOM, CSV, JSON and PDF](docs/EXCHANGE.md)
- [Research methods](references/research.md) · [Reusing evidence](references/retrieval.md) · [Responsible archive requests](references/archive-requests.md)
- [Skill instructions](SKILL.md) · [Journal commands](references/journal.md) · [Reproducible builds](docs/USAGE.md#repeatable-html-builds) · [Contributing](CONTRIBUTING.md)

Created by Denis Vitchevsky · [MIT license](LICENSE)<br>
The interview adapts [Matt Pocock’s grill-me](https://github.com/mattpocock/skills) under its [original MIT license](assets/grill-me/LICENSE).
