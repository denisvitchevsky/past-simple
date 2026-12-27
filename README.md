# Past Simple

**Genealogy research for AI agents**

Trace relatives with your AI agent. Begin with a family recollection or a record you already have. Build a private, sourced family tree and pick up the search where you left off.

> Start a genealogy project in a new private folder. I want to find my grandmother’s parents. I have a wedding photograph and two possible spellings of her surname. Ask me what you need before searching.

The agent interviews you, reads available sources and explains the evidence. Python and SQLite keep the journal, record which pages were examined for each question and generate local files. The core needs Python 3.9 or later with SQLite. You can browse the generated HTML offline.

## Get started

1. Give a trusted agent this skill folder or its reviewed archive. Keep the entire directory together. Ask it to read [SKILL.md](SKILL.md) and install the skill using its normal local workflow.
2. Open a new private folder for the family, outside the skill and any shared repository. Tell the agent whom to start with. No terminal knowledge is required.
3. Review the draft tree as it grows. The agent will recommend when to begin. Choose **Start research**, **Keep adding details** or **Save for later**. Expect up to three short rounds, or one with quick start. Extra questions are opt-in.

**Privacy first.** The local journal contains personal information. Your AI provider may receive prompts and files. Keep original documents and backups private. Review [privacy and sharing](docs/PRIVACY.md) before providing records.

## What to expect

- Search stored records first and use targeted archive queries before interactive browsing.
- Compare candidate relatives, distinguish testimony from archival evidence, and keep uncertain links visible.
- Resume a search, revisit a damaged page, explain a conclusion or audit the tree.
- Explore a local reference, track open questions and export your work.

Research quality depends on the sources and tools available. An AI reading can be wrong. Verify significant conclusions against the underlying records. A saved project does not schedule work. Use free sources and permitted subscriptions only. Provider usage controls remain external.

## Guides

- [Five-minute start, installation and recovery](docs/USAGE.md)
- [Resume a search](references/resume.md) and [reuse local evidence](references/retrieval.md)
- [Research methods](references/research.md) and [host options](references/hosts.md)
- [Responsible archive requests](references/archive-requests.md)
- [Journal reference](references/journal.md) and [exchange guide](docs/EXCHANGE.md)
- [Design decisions](docs/SPECIFICATION.md) and [contributing](CONTRIBUTING.md)

The specification includes planned features. Check the installed commands and [release notes](CHANGELOG.md) before relying on a particular integration.

Created and maintained by Denis Vitchevsky. [MIT license](LICENSE). The genealogy interview adapts [Matt Pocock’s grill-me](https://github.com/mattpocock/skills) under its [original MIT license](assets/grill-me/LICENSE).
