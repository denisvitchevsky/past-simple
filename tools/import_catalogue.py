"""Rebuild from a reviewed local checkout. Line numbers identify this snapshot only."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

DIGEST = 'dbb6296c719d3724815b8d589cb80b2f619cd9112cb70488fd16ce527f5178e0'


def extract(source):
    data = source.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Review upstream changes and remap numbered routes first')
    for number, line in enumerate(data.decode('utf8').splitlines(), 1):
        if not line.startswith('|'):
            continue
        _, grade, title, url, *tail = map(str.strip, line.split('|', 4))
        if not tail or not set(grade.split('/')) <= {'A','B','C'}:
            continue
        parts = urlsplit(url)
        if parts.scheme not in ('https','http') or not parts.hostname or parts.username or ' ' in url:
            continue
        yield dict(id=number, grade=grade, title=title, url=url, note=tail[0].rstrip('| '))


if __name__ == '__main__':
    target = Path(__file__).resolve().parents[1]/'assets/ex-ussr/catalogue.json'
    rows = list(extract(Path(sys.argv[1])/'references/seed-sources.md'))
    target.write_bytes((json.dumps(rows, ensure_ascii=False, indent=1)+'\n').encode())
    print(len(rows), 'catalogue entries')
