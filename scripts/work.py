"""Past Simple • run from a private project directory. Use a file or - for sensitive inputs."""
import argparse
import contextlib
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata

from store import (Journal, KINDS, atomic, digest, encode, identifier, init, recover,
                   require, safe, stamp, uid, validate_db)
from research import (audit, correct, coverage, invalidate, merge, projection, put,
                      ranked, reopen, required, reserve, settle)

BASE=Path.cwd().resolve()
ROOT=BASE/'genealogy-journal'


def file(path):
    return safe(BASE,path)


def read(path):
    return sys.stdin.read() if path=='-' else file(path).read_text(encoding='utf-8-sig')


def args():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    commands=p.add_subparsers(dest='cmd',required=True)
    for name,fields in {
        'confirm':'','start':'','finish':'','status':'','refresh':'','audit':'','check':'',
        'snapshot':'','recover':'file','migrate':'','history':'type id','put':'type file',
        'load':'file','get':'type','lookup':'file','find':'term','next':'','merge':'id into','split':'id',
        'redact':'type id','claim':'lead','release':'lead','review':'lead file',
        'reserve':'lead file','progress':'ticket file','record':'ticket file',
        'correct':'id file','coverage':'lead source','reopen':'lead','html':'',
        'share-check':'file','export':'format file','import':'format file','backup':'file',
        'restore':'file directory'
    }.items():
        sub=commands.add_parser(name,allow_abbrev=False)
        for field in fields.split():
            sub.add_argument(field,**({'choices':KINDS} if field=='type' else {}))
        if name=='start':
            sub.add_argument('--mode',choices=['guided','independent','persistent'],default='independent')
            sub.add_argument('--deadline')
            sub.add_argument('--focus')
        if name in ('reserve','claim','release','review'):
            sub.add_argument('--worker',default='main')
        if name=='get':
            sub.add_argument('id',nargs='?')
            sub.add_argument('--limit',type=int,default=20)
        if name=='redact':
            sub.add_argument('--confirm',action='store_true')
        if name=='coverage':
            sub.add_argument('--side',choices=['front','back','page'],default='page')
        if name=='html':
            sub.add_argument('--lang',default='en',choices=['en','ru','he'])
            for flag in ('maps','context','public'):
                sub.add_argument('--'+flag,action='store_true')
    return p.parse_args()


def handoff(j):
    active=j.active()
    queued=ranked(j)
    tasks=[t for t in j.all('tasks') if t['state']=='open']
    active_leads=[x['id'] for x in j.all('leads') if x['state']=='active']
    return dict(confirmed=j.confirmed(),session=active,active_leads=active_leads,
                pending=[{k:v for k,v in t.items() if k not in ('query','repeat')} for t in tasks],
                next=[x['id'] for x in queued[:10]],ready=len(queued))


def refresh(j):
    with j.transaction():
        status=handoff(j)
        # No free-form user or archive text is interpreted as Markdown.
        view={**status,'session':{k:v for k,v in status['session'].items() if k!='focus'}}
        lines=['# Past Simple · private handoff','','Read INTAKE.md before continuing.',
               'Check pending work before repeating any search. See QUEUE.json for next actions.',
               '','```json',json.dumps(view,ensure_ascii=False,indent=2).replace(chr(96),'\\u0060'),'```',
               '', 'Run status using the installed skill’s scripts/work.py from the project folder.']
        atomic(safe(j.root,'QUEUE.json'),encode(dict(ready=ranked(j),leads=j.all('leads'))))
        atomic(safe(j.root,'HANDOFF.md'),'\n'.join(lines)+'\n')


def publish_data(data):
    from render import SHARED
    out={k:[] for k in KINDS}
    for k,fields in SHARED.items():
        for row in data[k]:
            if row.get('public') is not True or row.get('review_needed') or row.get('merged_into'):
                continue
            if k=='people' and row.get('living') is not False:
                continue
            names=set(fields.split())|{'id','living','public'}
            clean={f:v for f,v in row.items() if f in names}
            if k=='people':
                clean.pop('birth',None)
                clean.pop('death',None)
            out[k].append(clean)
    return out


def public_page(data,lang,context):
    import render
    selected=publish_data(data)
    require(selected['people'],'No public deceased people explicitly approved')
    page=render.build(selected,lang,False,context,True)
    raw=page.split('<script id="family-data" type="application/json">',1)[1].split('</script>',1)[0]
    body=encode(json.loads(raw))
    require(not re.search(r'(?i)(?:https?://|file:|www\.|/users/|/home/|[a-z]:\\|[\w.+-]+@[\w.-]+\.|\d{3}-\d{2}-\d{4})',body),
            'Sharing blocked. Inspect public text for private links, paths, email or identifiers.')
    norm=lambda x:' '.join(unicodedata.normalize('NFKC',x).casefold().split())
    body=norm(body)
    for p in data['people']:
        if p.get('living') is not False:
            for name in [p['name']]+p.get('aliases',[]):
                require(not norm(name) or norm(name) not in body, 'Possible living name in public text. Review privately.')
    return page


def html(j,a):
    import render
    data=j.data()
    if a.cmd=='share-check' or a.public:
        require(j.confirmed(), 'Reconfirm the current intake before sharing')
    if a.cmd=='share-check':
        page=read(a.file)
        require(any(page==public_page(data,lang,context) for lang in ('en','ru','he') for context in (False,True)),
                'Mismatch with current sanitized build. Regenerate and review.')
        return 'Automated checks passed. Review names, free text and permissions manually before sharing.'
    if a.public:
        require(not a.maps,'No location coordinates in public copies.')
        page=public_page(data,a.lang,a.context)
    else:
        data['changes']=[dict(id=str(seq),text=f'{kind} · {i}',date=date) for seq,kind,i,date in
            j.db.execute('SELECT seq,kind,id,stamp FROM versions ORDER BY seq DESC LIMIT 25')]
        page=render.build(projection(data),a.lang,a.maps,a.context)
    path=safe(j.root,'sharing-candidate.html' if a.public else 'reference.html')
    atomic(path,page)
    return str(path)+(' • Human review required before sharing.' if a.public else '')


def load(j,raw,insert):
    require(isinstance(raw,dict) and set(raw)<=set(KINDS)-{'tasks','events'},'Unexpected import type')
    count=0
    for k in KINDS:
        if k not in raw:
            continue
        rows=raw[k] if isinstance(raw[k],list) else [raw[k]]
        for obj in rows:
            if insert:
                obj.pop('public',None)
                if k=='leads' and obj.get('state')=='active':
                    obj['state']='review'
            put(j,k,obj,insert)
            count+=1
    return count


def redaction(j,a):
    row=j.one(a.type,a.id)
    require(not j.active(),'Finish before redaction')
    targets={(a.type,a.id)}
    refs={'people':('a','b','person','merged_into'),'archives':('source',),'leads':('lead',),'tasks':('ticket',)}
    records=[(k,i,json.loads(b)) for k,i,b in j.db.execute("SELECT kind,id,body FROM versions")]
    while True:
        found=set()
        for k,i,r in records:
            if (k,i) in targets:
                continue
            for kind,id_ in targets:
                if ((any(r.get(f)==id_ for f in refs.get(kind,()))) or
                    (kind=='sources' and (id_ in r.get('sources',[]) or r.get('origin')==id_)) or
                    (kind=='events' and id_ in r.get('conflicting_events',[])) or
                    kind+':'+id_ in r.get('depends',[])):
                    found.add((k,i))
                    break
        if not found:
            break
        targets.update(found)
    paths=[p for p in j.root.glob('*.html') if p.name in ('reference.html','sharing-candidate.html')]
    paths+=list(safe(j.root,'snapshots').glob('*.sqlite3'))+list(j.root.glob('before-recovery-*.sqlite3'))
    for p in paths:
        safe(j.root,p)
    message='Check independent mentions, intake, managed attachments, exports, logs and external backups manually.'
    import hashlib
    preview=dict(records=sorted(targets),remove_versions=True,files=sorted(p.name for p in paths),
                 warning=message,version=j.db.execute('SELECT max(seq) FROM versions').fetchone()[0])
    fingerprint=hashlib.sha256(encode(preview).encode()).hexdigest()
    if not a.confirm:
        j.meta('redaction_preview',fingerprint)
        return preview
    require(j.meta('redaction_preview')==fingerprint,'Run redaction preview again and confirm its exact scope')
    for table in ('items','versions'):
        j.db.executemany(f'DELETE FROM {table} WHERE kind=? AND id=?',sorted(targets))
    j.meta('redaction_preview','')
    a.purge=paths
    return 'Removed selected records and versions. '+message


def command(j,a):
    cmd=a.cmd
    if cmd=='confirm':
        text=j.intake().read_text(encoding='utf8').strip()
        from preflight import DRAFT
        require(text and text!=DRAFT.strip() and any(x.strip() and not x.startswith('#') for x in text.splitlines()),'Complete interview first')
        if j.meta('confirmed') and not j.confirmed():
            for kind in ('people','claims','relations','sources'):
                for obj in j.all(kind):
                    if obj.get('public'):
                        obj['public']=False
                        j.save(kind,obj)
        j.meta('confirmed',digest(j.intake()))
        j.meta('confirmed_at',stamp())
        return 'Confirmed'
    if cmd=='start':
        require(j.confirmed() and not j.active(),'Confirm intake or resume the open session')
        end=''
        if a.deadline:
            d=dt.datetime.fromisoformat(a.deadline.replace('Z','+00:00'))
            require(d.tzinfo and d>dt.datetime.now(dt.timezone.utc),'Future time with zone required')
            end=d.isoformat()
        settings=dict(mode=a.mode,deadline=end,focus=read(a.focus) if a.focus else '')
        j.db.execute('INSERT INTO runs(started,settings) VALUES (?,?)',(stamp(),encode(settings)))
        return handoff(j)
    if cmd=='finish':
        require(j.active() and not handoff(j)['pending'],'No active session or unsettled tasks')
        for lead in j.all('leads'):
            if lead['state']=='active':
                lead.update(state='ready',worker='')
                j.save('leads',lead)
        j.db.execute('UPDATE runs SET ended=? WHERE ended IS NULL',(stamp(),))
        return 'Session closed'
    if cmd in ('refresh','status'):
        return handoff(j)
    if cmd=='next':
        return ranked(j)[:10]
    if cmd=='audit':
        return audit(projection(j.data()))
    if cmd=='check':
        validate_db(j.db)
        for k in ('sources','people'):
            for row in j.all(k):
                if row.get('sha256'):
                    path=safe(j.root,row.get('path') or row.get('photo'))
                    require(digest(path)==row['sha256'], 'Changed attachment '+row['id'])
        return 'Database and registered file digests verified'
    if cmd=='redact':
        return redaction(j,a)
    if cmd=='get':
        require(a.limit>0,'Limit must be positive')
        if a.id:
            return j.one(a.type,a.id)
        rows=j.all(a.type)
        if len(rows)>a.limit:
            print(f'Showing {a.limit} of {len(rows)}. Increase --limit.',file=sys.stderr)
        return rows[:a.limit]
    if cmd=='history':
        return [dict(seq=s,stamp=t,record=json.loads(b)) for s,t,b in
                j.db.execute("SELECT seq,stamp,body FROM versions WHERE kind=? AND id=? ORDER BY seq",(a.type,a.id))]
    if cmd=='lookup':
        from lookup import lookup
        return lookup(j,json.loads(read(a.file)))
    if cmd=='find':
        norm=lambda x:unicodedata.normalize('NFC',x.casefold())
        term=norm(read('-').strip() if a.term=='-' else a.term)
        rows=[(k,i) for k,i,b in j.db.execute('SELECT kind,id,body FROM items') if term in norm(b)]
        if len(rows)>100:
            print(f'Showing 100 of {len(rows)}. Narrow the term.',file=sys.stderr)
        return rows[:100]
    if cmd=='coverage':
        return coverage(j,(a.lead,a.source,a.side))
    if cmd in ('progress','record'):
        return settle(j,a.ticket,json.loads(read(a.file)),cmd=='record')
    if cmd in ('html','share-check'):
        return html(j,a)
    if cmd=='export':
        import exchange,render
        data=projection(j.data())
        if a.format=='pdf':
            return exchange.export_data(data,a.format,file(a.file),render.build(data))
        return exchange.export_data(data,a.format,file(a.file))
    if cmd!='release':
        j.require_active()
    if cmd in ('put','load','import'):
        if cmd=='import':
            import exchange
            obj=exchange.import_data(a.format,file(a.file))
        else:
            obj=json.loads(read(a.file))
        n=load(j,{a.type:obj} if cmd=='put' else obj,cmd!='put')
        if cmd=='import' and a.format=='gedcom' and obj.get('notes'):
            return dict(count=n,notice=obj['notes'][0]['text'])
        return n
    if cmd in ('merge','split'):
        merge(j,a.id,getattr(a,'into',None))
        return 'Identity grouping updated'
    if cmd=='correct':
        correct(j,a.id,json.loads(read(a.file)))
        return 'Correction saved'
    lead=j.one('leads',a.lead)
    pending=any(t['lead']==a.lead and t['state']=='open' for t in j.all('tasks'))
    if cmd=='claim':
        require(lead['state']=='ready','Already claimed or unavailable')
        lead.update(state='active',worker=identifier(a.worker))
    elif cmd=='release':
        require(not pending and lead.get('worker')==a.worker,'Wrong owner or unsettled task')
        lead.update(state='ready',worker='')
    elif cmd=='review':
        require(lead.get('state')!='active' or lead.get('worker')==a.worker,'Review requires current owner')
        why=read(a.file).strip()
        require(why and not pending,'Settle first and provide review rationale')
        lead.update(dry=0,reason=why)
    elif cmd=='reopen':
        require(lead.get('state') not in ('active','ready'),'Already active or ready')
        reopen(j,lead,'Explicitly reopened')
        return 'Reopened'
    elif cmd=='reserve':
        return reserve(j,lead,json.loads(read(a.file)),a.worker)
    else:
        raise ValueError('Unknown command')
    j.save('leads',lead)
    return lead


def main():
    a=args()
    require(not ROOT.is_symlink(),'Unsafe journal path')
    safe(BASE,ROOT)
    if a.cmd=='restore':
        import exchange
        target=file(a.directory)
        target.mkdir(mode=0o700)
        try:
            result=exchange.restore(file(a.file),target/ROOT.name)
        except BaseException:
            if not any(target.iterdir()):
                target.rmdir()
            raise
        init(target/ROOT.name)
        j=Journal(target/ROOT.name)
        refresh(j)
        return result
    if a.cmd=='recover':
        src=file(a.file)
        require(src.parent==safe(ROOT,'snapshots'),'Choose a snapshot from this project')
        recover(ROOT,src)
    if a.cmd=='migrate':
        from store import migrate
        return migrate(ROOT)
    j=Journal(ROOT)
    with contextlib.closing(j.db):
        if a.cmd=='backup':
            import exchange
            return exchange.backup(ROOT,file(a.file))
        if a.cmd=='snapshot':
            return str(j.snapshot())
        if a.cmd=='recover':
            refresh(j)
            return 'Recovered. Review intake, tasks and attachments.'
        with j.transaction():
            result=command(j,a)
        if hasattr(a,'purge'):
            for path in a.purge:
                try:
                    path.unlink()
                except OSError:
                    print('Records removed. Manual cleanup required for '+path.name,file=sys.stderr)
        if a.cmd not in ('get','next','lookup','find','audit','status','history','check','coverage','share-check','export','html'):
            try:
                refresh(j)
                if a.cmd in ('start','finish'):
                    j.snapshot()
            except Exception as err:
                print('Committed. Derived files or snapshot unavailable. Run refresh and snapshot. '+str(err),file=sys.stderr)
        return result


if __name__=='__main__':
    os.umask(0o077)
    for stream in (sys.stdout,sys.stderr,sys.stdin):
        stream.reconfigure(encoding='utf8',errors='backslashreplace')
    try:
        result=main()
        print(encode(result) if not isinstance(result,str) else result)
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,RuntimeError,OSError,sqlite3.Error) as e:
        print('Stopped.',e,file=sys.stderr)
        if isinstance(e,sqlite3.Error):
            print('Preserve current data. Check snapshots and recovery guidance.',file=sys.stderr)
        sys.exit(1)
