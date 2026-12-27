# Contributing

Read [the decision record](docs/SPECIFICATION.md) first. Explain which genealogical task improves and which risks change. Keep deterministic operations in small, testable Python utilities. Reuse the host's tools for browsing, image reading, scheduling and authorized coordination. Keep the skill entry point short and link specialized procedures on demand.

For security flaws and accidental disclosures, use [private reporting](SECURITY.md). Keep real family material out of issues, pull requests and commit history.

## Before submitting

- Reproduce the issue with invented data in a temporary location. Isolate host settings. Use a minimal fixture, never real names from family projects, archive scans, DNA material, conversations or private paths. Do not include a populated demo tree.
- Add a regression test that verifies observable behavior. Exercise failure and resume paths, source attribution and privacy boundaries. Run the suite from the repository root with `python3 -m unittest discover -s tests` or the equivalent Python launcher.
- Update instructions and examples with any behavior changes. Document format losses and migration and rollback procedures. Preserve third-party notices, including the interview license.
- Report the environment actually tested and any gaps. Check staged files for private data and local paths. Avoid posting private data even when reporting a bug.

## Release checklist

1. Use semantic versions and update the changelog. Record affected schema and export format versions. Preserve the reasons behind superseded decisions.
2. Stage a clean installation on macOS, Windows and Linux. Exercise a private project in a path containing spaces and non-Latin characters. Test interrupted operations, concurrent work, correction propagation, reversible identity decisions, archival coverage, privacy, multilingual output, HTML navigation, exchange, backup and restore. Test upgrades on disposable copies only.
3. For substantial releases, seek authorized independent full-package reviews by multiple models. Reconcile findings, map regressions to tests and rerun the affected workflows. Keep reviewer transcripts and private projects out of the package.
4. Build from reviewed files. Extract and test the packaged copy. Verify version metadata, links, notices and absence of identifiers, local settings or family data. Record the compatibility evidence. Tag approved releases. Publishing requires separate maintainer approval.

## GitHub presentation

When cutting a release, update the README badge, install prompt, Git tag and ZIP links together. Verify the asset extracts into `past-simple/` and publish its checksum. Keep any preview screenshots fictional.

For a public repository, enable [private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository) under **Settings → Advanced Security**. Verify the report button and privacy warning without submitting a test report. Upload [the social card](.github/preview/social.png) under **Settings → General → Social preview** using [GitHub’s preview instructions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview).
