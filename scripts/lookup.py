"""Page through local evidence by matched line. Never rewrite source spelling."""
from collections import deque
import unicodedata

if __package__:
    from .store import require, safe, digest
else:
    from store import require, safe, digest


def normalize(value):
    return ' '.join(unicodedata.normalize('NFC', value.casefold()).split())


def _unaccent(value):
    return ''.join(c for c in unicodedata.normalize('NFD', value)
                   if not unicodedata.combining(c))


def _excerpt(text, pos, approximate):
    # Map the normalized position back through case expansion, combining marks
    # and collapsed whitespace. Only retained long lines need this work.
    if len(text) <= 215:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        part = normalize(text[:mid])
        if approximate:
            part = _unaccent(part)
        if len(part) <= pos:
            lo = mid
        else:
            hi = mid - 1
    start = max(0, lo - 75)
    return text[start:start + 215]


def lookup(j, query):
    require(isinstance(query, dict), 'Supply JSON search options')
    terms = query.get('terms')
    require(isinstance(terms, list) and 1 <= len(terms) <= 40 and
            all(isinstance(t, str) and normalize(t) for t in terms), 'Supply 1–40 literal terms')
    cap, offset = query.get('limit', 8), query.get('offset', 0)
    require(type(cap) is int and 1 <= cap <= 50, 'Limit must be 1–50')
    require(type(offset) is int and offset >= 0, 'Offset must be a nonnegative integer')
    accents = query.get('accent_insensitive', False)
    require(type(accents) is bool, 'accent_insensitive must be a boolean')
    folded_terms = [normalize(t) for t in terms]
    alternatives = [_unaccent(t) for t in folded_terms] if accents else []
    counts = [dict(term=t, exact=0, suggested=0) for t in terms]
    queues = [dict(exact=deque(), suggested=deque()) for _ in terms]
    end = offset + cap
    matches = 0

    def scan(source, field, lines):
        nonlocal matches
        for number, line in enumerate(lines, 1):
            text = line.rstrip('\r\n')
            folded = normalize(text)
            loose = _unaccent(folded) if accents else ''
            labels = dict(exact=[], suggested=[])
            retained = []
            for i, term in enumerate(folded_terms):
                pos = folded.find(term)
                kind = 'exact'
                if pos < 0 and accents and alternatives[i]:
                    pos = loose.find(alternatives[i])
                    kind = 'suggested'
                if pos < 0:
                    continue
                labels[kind].append(terms[i])
                counts[i][kind] += 1
                queue = queues[i][kind]
                # No result after this prefix can contribute to the requested page.
                if len(queue) < end:
                    retained.append((queue, pos, kind))
            if labels['exact'] or labels['suggested']:
                matches += 1
                for queue, pos, kind in retained:
                    queue.append((matches, dict(source=source, field=field, line=number,
                                                excerpt=_excerpt(text, pos, kind == 'suggested'),
                                                **labels)))

    for row in j.all('sources'):
        if query.get('source') and row['id'] != query['source']:
            continue
        for field in ('title', 'locator', 'transcription', 'translation'):
            if isinstance(row.get(field), str):
                scan(row['id'], field, row[field].splitlines())
        if query.get('files') is True and row.get('path'):
            path = safe(j.root, row['path'])
            if path.suffix.casefold() in ('.txt', '.tsv', '.csv', '.md'):
                require((j.root / 'Research') in path.parents and digest(path) == row.get('sha256'),
                        'Verify changed file')
                with path.open(encoding='utf-8-sig') as stream:
                    scan(row['id'], 'attachment', stream)

    # Round robin in increasing frequency order. Prefer each term's exact lines.
    # The order is independent of page size and shared lines appear only once.
    order = sorted(range(len(terms)), key=lambda i: (
        not counts[i]['exact'], counts[i]['exact'] + counts[i]['suggested']))
    hits, seen = [], set()
    while len(seen) < min(matches, end):
        for i in order:
            for queue in queues[i].values():
                while queue and queue[0][0] in seen:
                    queue.popleft()
                if queue:
                    key, hit = queue.popleft()
                    seen.add(key)
                    if len(seen) > offset:
                        hits.append(hit)
                    break
            if len(seen) == end:
                break
    return dict(matches=matches, truncated=matches > end, hits=hits, counts=counts,
                next_offset=end if matches > end else None,
                scope='Matching lines. Exact folds case and whitespace. Check suggestions against originals.')
