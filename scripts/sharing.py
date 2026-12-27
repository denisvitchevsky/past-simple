"""Build a private review candidate from an explicit allowlist and screen its text."""
import json
import re
import sys
import unicodedata

from store import KINDS, require, validate_db


def folded(text):
    # Comparison copies only. Keep the original spelling and script untouched.
    decomposed=unicodedata.normalize("NFKD",text.casefold())
    return ''.join(c for c in decomposed if unicodedata.category(c) not in ('Cf','Mn','Me'))


def normalized_name(text):
    return ''.join(c for c in folded(text) if c.isalnum())


def protected(data):
    # Protect every member of a merged group if any member may be living.
    return {p.get('merged_into',p['id']) for p in data['people'] if p.get('living') is not False}


def strings(value):
    if isinstance(value,str):
        yield value
    elif isinstance(value,list):
        for item in value:
            yield from strings(item)
    elif isinstance(value,dict):
        for item in value.values():
            yield from strings(item)


def publish_data(data):
    from render import SHARED
    out={k:[] for k in KINDS}
    private=protected(data)
    for k,fields in SHARED.items():
        for row in data[k]:
            if row.get('public') is not True or row.get('review_needed') or row.get('merged_into'):
                continue
            if k=='people' and row['id'] in private:
                continue
            names=set(fields.split())|{'id','living','public'}
            clean={f:v for f,v in row.items() if f in names}
            if k=='people':
                clean.pop('birth',None)
                clean.pop('death',None)
            out[k].append(clean)
    return out


def check_private_names(data,body):
    names=set(data.get('protected_names',[]))
    private=protected(data)
    for p in data['people']:
        if p.get('merged_into',p['id']) in private:
            names.update(strings([p['name'],p.get('aliases',[]),p.get('translations',{})]))
    compact='\n'.join(normalized_name(line) for line in body.split('\n'))
    short=False
    for name in names:
        key=normalized_name(name)
        if not key:
            continue
        # Scripts without reliable word breaks retain the conservative substring check.
        spaced={'LATIN','CYRILLIC','GREEK','HEBREW','ARABIC','ARMENIAN','GEORGIAN'}
        if len(key)<=2 and all(unicodedata.name(c,'').split(' ')[0] in spaced for c in key):
            # Match initials and split spellings, without matching inside ordinary words.
            short=True
            pattern=r'(?<![^\W_])'+r'[\W_]*'.join(key)+r'(?![^\W_])'
            match=re.search(pattern,body)
        else:
            match=key in compact
        require(not match,'Possible current or former living name. Review privately.')
    if short:
        print('Review initials and short names manually in all public text before sharing.',file=sys.stderr)


def public_page(data,lang,context):
    import render
    selected=publish_data(data)
    require(selected['people'],'No public deceased people explicitly approved')
    page=render.build(selected,lang,False,context,True)
    raw=page.split('<script id="family-data" type="application/json">',1)[1].split('</script>',1)[0]
    body=folded('\n'.join(strings(json.loads(raw))))
    require(not re.search(r'(?i)(?:https?://|file:|www\.|(?:research|genealogy-journal|snapshots)[/\\]|\.\.[/\\]|/users/|/home/|[a-z]:\\|[\w.+-]+@[\w.-]+\.|\d{3}-\d{2}-\d{4})',body),
            'Sharing blocked. Inspect public text for private links, paths, email or identifiers.')
    check_private_names(data,body)
    return page


def prepare_sharing(j,data):
    """Include historical spellings in screening, never in the rendered candidate."""
    require(j.confirmed(), 'Reconfirm the current intake before sharing')
    validate_db(j.db)
    private=protected(data)
    protected_ids={p['id'] for p in data['people'] if p.get('merged_into',p['id']) in private}
    data['protected_names']=set()
    for pid,body in j.db.execute("SELECT id,body FROM versions WHERE kind='people'"):
        if pid in protected_ids:
            p=json.loads(body)
            data['protected_names'].update(strings([p.get('name'),p.get('aliases'),p.get('translations')]))


def verify_candidate(data,page):
    require(any(page==public_page(data,lang,context) for lang in ('en','ru','he') for context in (False,True)),
            'Mismatch with current sanitized build. Regenerate and review.')
    return 'Automated checks passed. Review names, free text and permissions manually before sharing.'
