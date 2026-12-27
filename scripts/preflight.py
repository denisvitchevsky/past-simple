"""Offline setup. Python standard library only."""
import argparse
import os
import shutil
import sys
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit('Choose Python 3.9 or newer.')
from store import Journal, atomic, init, require, safe, sqlite3

DRAFT = """# Draft

## Research question, goals and boundaries

## People, original names and relationships

## Dated events and places

## Sources, testimony, uncertainties and conflicts

## Access, privacy, disclosure and autonomy

## Output and languages

## Remaining questions and next round
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install',action='store_true',help='Prepare local journal and bundled interview')
    args = parser.parse_args()
    base = Path(__file__).resolve().parents[1]
    cwd = Path.cwd().resolve()
    require(cwd != Path.home() and cwd != base and base not in cwd.parents, 'Choose a dedicated private project outside the skill.')
    if any((p/'.git').exists() for p in (cwd,*cwd.parents)):
        print('Git workspace detected. Prefer a private folder outside Git. Check tracked files and backup locations.')
    root = safe(cwd,'genealogy-journal')
    if root.exists() and (root/'SEARCH_HISTORY.json').exists() and not (root/'research.sqlite3').exists():
        sys.exit('Legacy project detected. Keep it intact. Use a separate project and reviewed import.')
    interview = base/'references/intake.md'
    require(interview.is_file() and (base/'assets/grill-me/LICENSE').is_file(), 'Incomplete distribution. Reinstall the skill.')
    print('Bundled interview', interview)
    from exchange import _browser
    local={name:bool(shutil.which(name)) for name in ('tesseract','pdftotext')}
    local['system Chromium-based browser']=bool(_browser())
    print('Optional local tools', local)
    if not args.install and not (root/'research.sqlite3').is_file():
        print('Run with --install to prepare this project.')
        return
    init(root)
    j = Journal(root)
    with j.transaction():
        if not j.intake().exists():
            require(not j.meta('confirmed'), 'Missing confirmed intake. Restore it from a backup before resuming. Existing tasks can be settled.')
            atomic(j.intake(),DRAFT)
        print('RESUME' if j.confirmed() else 'INTERVIEW',root)
        if j.phase() in ('interview','awaiting_launch'):
            print('Research is paused. Offer Start research, Keep adding details or Save for later in chat.')
        if j.active():
            print('Session already open. Inspect status and pending tasks before continuing.')


if __name__ == '__main__':
    os.umask(0o077)
    for stream in (sys.stdout,sys.stderr):
        stream.reconfigure(encoding='utf-8',errors='backslashreplace')
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as e:
        sys.exit(f'Setup stopped. {e} Check snapshots and backup instructions before replacing data.')
