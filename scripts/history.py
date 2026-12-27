"""Private display history. Never copy superseded names, claims or file paths."""
import hashlib
import json
from bisect import bisect_right
from pathlib import Path

FIELDS = {
    'people': 'name aliases birth death photo',
    'claims': 'person text date place kind status sources reasoning conflicts',
    'relations': 'a b kind status sources reasoning conflicts',
    'sources': 'title locator path attachments translation transcription subjects sha256',
}


def annotate(j, data):
    runs = []
    for start,end,run,raw in j.db.execute('SELECT started,ended,id,settings FROM runs ORDER BY started,id'):
        settings=json.loads(raw)
        runs.append((start,end,run,settings.get('after_seq'),settings.get('through_seq')))
    starts = [r[0] for r in runs]
    rows = {(k, r['id']): r for k in FIELDS for r in data[k]}
    previous = {}
    data['historyKey'] = hashlib.sha256(j.meta('project').encode()).hexdigest()[:24]
    query = """SELECT seq,stamp,kind,id,body FROM versions
               WHERE kind IN ('people','relations','claims','sources') ORDER BY seq"""
    for seq, when, kind, key, body in j.db.execute(query):
        pair = kind, key
        if pair not in rows:
            continue
        row = rows[pair]
        current = json.loads(body)
        old = previous.get(pair)
        # Keep comparison fields only, never whole transcriptions or attachment lists.
        previous[pair] = {field:current[field] for field in (*FIELDS[kind].split(),'change_reason')
                          if field in current}
        index = bisect_right(starts, when) - 1
        tick = dict(seq=seq, when=when)
        if index >= 0:
            start, end, run, after, through = runs[index]
            # Closed edits can occur in the same second as finish.
            started = seq > after if after is not None else when > start
            within = seq <= through if through is not None else not end or when < end
            if started and within:
                tick['session'] = run
        if old is None:
            row['history'] = dict(added=tick)
        history = row['history']
        if kind == 'people' and current.get('photo') and (old or {}).get('photo') != current['photo']:
            history['media'] = tick
        if kind == 'sources' and 'media' not in history:
            paths = [current.get('path'), *(a.get('path') for a in current.get('attachments', []))]
            if any(Path(p).suffix.lower() in ('.jpg','.jpeg','.png','.webp','.gif','.avif','.pdf')
                   for p in paths if isinstance(p, str)):
                history['media'] = tick
        if old is None:
            continue
        changed = [k for k in FIELDS[kind].split() if old.get(k) != current.get(k)]
        if not changed:
            continue
        update = dict(tick, fields=changed)
        if 'status' in changed and old.get('status'):
            update['before'] = old['status']
        if current.get('change_reason') != old.get('change_reason') and current.get('change_reason'):
            update['why'] = current['change_reason']
        history['updated'] = update
