"""Build the install ZIP from the runtime files only. Run from a clean checkout."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
# Explicit membership keeps private material and development files out of releases.
FILES = """
LICENSE SKILL.md agents/openai.yaml
assets/ex-ussr/jurisdictions.tsv assets/ex-ussr/LICENSE assets/ex-ussr/catalogue.json assets/ex-ussr/NOTICE.md
references/regions/former-ussr.md references/regions/jewish.md references/scans.md
scripts/sources.py scripts/scan_montage.py scripts/htr_search.py
assets/viewer.js assets/viewer.css assets/grill-me/LICENSE assets/grill-me/interview.md
docs/CONTRACT.md docs/EXCHANGE.md docs/PRIVACY.md docs/USAGE.md
references/archive-requests.md references/exhaustion.md references/hosts.md
references/intake.md references/journal.md references/research.md
references/resume.md references/retrieval.md
scripts/assessment.py scripts/backup.py scripts/exchange.py scripts/gedcom.py
scripts/history.py scripts/lookup.py scripts/managed_files.py scripts/media.py
scripts/preflight.py scripts/preview_pdf.swift scripts/printing.py scripts/redaction.py
scripts/render.py scripts/research.py scripts/sharing.py scripts/store.py
scripts/views.py scripts/work.py scripts/workflow.py
""".split()


def package(destination):
    files = {}
    for name in sorted(FILES):
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f'Missing or linked runtime file: {name}')
        files[name] = path.read_bytes()
    with ZipFile(destination, 'x') as archive:
        for name, body in files.items():
            entry = ZipInfo('past-simple/' + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, body, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    package(parser.parse_args().destination)
