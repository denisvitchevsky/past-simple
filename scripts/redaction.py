"""Preview and apply a confirmed journal redaction inside the caller's transaction."""
import hashlib
import json

from research import recount
from store import encode, references, require, safe, validate_db
from views import saved_view


def event_links(kind,row):
    # Back-references must not create lead → ticket → event → lead deletion cycles.
    if kind=='leads':
        plan=row.get('assessment') or {}
        yield from plan.get('events',[])
        for route in plan.get('avenues',{}).values():
            yield from route.get('events',[])
        if row.get('review_through'):
            yield row['review_through']
    elif kind=='tasks':
        if row.get('checkpoint'):
            yield row['checkpoint']
        yield from row.get('complete',{}).get('result',{}).get('events',[])


def redaction(j,a):
    known=j.db.execute('SELECT 1 FROM items WHERE kind=? AND id=? UNION ALL SELECT 1 FROM versions WHERE kind=? AND id=?',
                       (a.type,a.id,a.type,a.id)).fetchone()
    require(not j.active(),'Finish before redaction')
    targets={(a.type,a.id)}
    edges={}
    backrefs={}
    for k,i,b in j.db.execute("SELECT kind,id,body FROM items"):
        row=json.loads(b)
        for event in event_links(k,row):
            backrefs.setdefault(event,set()).add((k,i))
        links=references(k,row)
        for ref in links:
            edges.setdefault(ref,set()).add((k,i))
    queue=list(targets)
    while queue:
        for child in edges.get(queue.pop(),()):
            if child not in targets:
                targets.add(child)
                queue.append(child)
    # A corrected item may once have referred to the subject. Remove just
    # those superseded versions, preserving its new unrelated conclusion.
    removed={i for k,i in targets if k=='events'}
    revise=set()
    for event in removed:
        revise.update(backrefs.get(event,()))
    revise.difference_update(targets)
    historical=[]
    for seq,k,i,b in j.db.execute('SELECT seq,kind,id,body FROM versions ORDER BY seq'):
        if (k,i) in targets:
            continue
        row=json.loads(b)
        if references(k,row).intersection(targets) or removed.intersection(event_links(k,row)):
            historical.append((seq,k,i))
    require(known or (a.type=='events' and (revise or historical)),'Unknown record')
    focuses={i:json.loads(s) for i,s in j.db.execute('SELECT id,settings FROM runs')
             if json.loads(s).get('focus')}
    paths=[p for p in j.root.glob('*.html') if p.name in ('reference.html','sharing-candidate.html')]
    paths+=list(safe(j.root,'snapshots').glob('*.sqlite3'))+list(j.root.glob('before-recovery-*.sqlite3'))
    for p in paths:
        safe(j.root,p)
    message='Check independent mentions, intake, managed attachments, exports, logs and external backups manually.'
    view=saved_view(j)
    clear_view=('people',view['focus']) in targets
    preview=dict(clear_private_focus=clear_view,historical_only=historical,clear_all_session_focus=sorted(focuses),records=sorted(targets),remove_versions=True,files=sorted(p.name for p in paths),
                 warning=message,version=j.db.execute('SELECT max(seq) FROM versions').fetchone()[0])
    preview['reopen_leads']=sorted(i for k,i in revise if k=='leads')
    preview['clear_ticket_links']=sorted(i for k,i in revise if k=='tasks')
    fingerprint=hashlib.sha256(encode(preview).encode()).hexdigest()
    if not a.confirm:
        j.meta('redaction_preview',fingerprint)
        return preview
    require(j.meta('redaction_preview')==fingerprint,'Run redaction preview again and confirm its exact scope')
    if clear_view:
        view.update(focus=None,scope='full')
        j.meta('private_view',encode(view))
    for i,settings in focuses.items():
        settings['focus']=''
        j.db.execute('UPDATE runs SET settings=? WHERE id=?',(encode(settings),i))
    for kind,i in sorted(revise):
        row=j.one(kind,i)
        if kind=='leads':
            for key in ('assessment','review_through','dependency'):
                row.pop(key,None)
            row.update(state='ready',worker='',review_needed=True,public=False,
                       reason='Evidence removed',next='Review remaining evidence before continuing')
        else:
            if row.get('checkpoint') in removed:
                row.pop('checkpoint')
            result=row.get('complete',{}).get('result',{})
            if removed.intersection(result.get('events',[])):
                result.update(events=[e for e in result['events'] if e not in removed],redacted=True)
        j.save(kind,row)
    j.db.executemany('DELETE FROM versions WHERE seq=?',[(seq,) for seq,_,_ in historical])
    for table in ('items','versions'):
        j.db.executemany(f'DELETE FROM {table} WHERE kind=? AND id=?',sorted(targets))
    for i in preview['reopen_leads']:
        lead=j.one('leads',i)
        before=lead.get('dry')
        recount(j,lead)
        if lead['dry']!=before:
            j.save('leads',lead)
    validate_db(j.db)
    j.meta('redaction_preview','')
    a.purge=paths
    return 'Removed selected records and versions. '+message
