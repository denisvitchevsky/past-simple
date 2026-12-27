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
                   require, safe, stamp, uid, validate_db, references, validate_links)
from research import (flagged_leads, needs_review, propagate_review, audit, correct, coverage, invalidate, merge, projection, put,
                      ranked, reopen, required, reserve, settle)

BASE=Path.cwd().resolve()
ROOT=BASE/'genealogy-journal'


def file(path):
    return safe(BASE,path)


def output_file(name):
    path=file(name)
    require(not any((p/'.git').exists() for p in path.parents),
            'Private exports and backups require a project folder outside Git.')
    return path


def read(path):
    return sys.stdin.read() if path=='-' else file(path).read_text(encoding='utf-8-sig')


def args():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    commands=p.add_subparsers(dest='cmd',required=True)
    for name,fields in {
        'resume':'','begin':'lead file','complete':'ticket file','asset':'ticket file',
        'preserve':'file','draft':'file','confirm':'','start':'','finish':'','status':'','refresh':'','audit':'','check':'',
        'snapshot':'','recover':'file','migrate':'','history':'type id','strategies':'lead','put':'type file',
        'load':'file','get':'type','lookup':'file','find':'term','next':'','merge':'id into','split':'id',
        'redact':'type id','claim':'lead','release':'lead','review':'lead file','assess':'lead file',
        'reserve':'lead file','progress':'ticket file','record':'ticket file',
        'correct':'id file','coverage':'lead source','reopen':'lead','html':'',
        'share-check':'file','export':'format file','import':'format file','backup':'file',
        'restore':'file directory'
    }.items():
        sub=commands.add_parser(name,allow_abbrev=False)
        for field in fields.split():
            sub.add_argument(field,**({'choices':KINDS} if field=='type' else {}))
        if name in ('start','confirm'):
            sub.add_argument('--user-ready',action='store_true',help='Only after explicit permission to begin research')
        if name=='start':
            sub.add_argument('--mode',choices=['guided','independent','persistent'],default='independent')
            sub.add_argument('--deadline')
            sub.add_argument('--focus')
        if name in ('begin','complete','asset','reserve','claim','release','review','assess','progress','record'):
            sub.add_argument('--worker',default='main')
        if name=='refresh':
            sub.add_argument('--recount',action='store_true')
        if name=='strategies':
            sub.add_argument('--limit',type=int,default=5)
            sub.add_argument('--offset',type=int,default=0)
        if name=='resume':
            sub.add_argument('--limit',type=int,default=5)
            sub.add_argument('--queries',action='store_true')
        if name=='audit':
            sub.add_argument('--limit',type=int)
        if name=='import':
            sub.add_argument('--allow-overlap',action='store_true')
        if name=='get':
            sub.add_argument('id',nargs='?')
            sub.add_argument('--recent',action='store_true')
            sub.add_argument('--lead')
            sub.add_argument('--state')
            sub.add_argument('--limit',type=int,default=20)
        if name=='redact':
            sub.add_argument('--confirm',action='store_true')
        if name=='coverage':
            sub.add_argument('--runs',action='store_true')
            sub.add_argument('--side',choices=['front','back','page'],default='page')
        if name=='export':
            sub.add_argument('--focus')
            sub.add_argument('--scope',choices=['full','person','branch'],default='full')
            sub.add_argument('--compact',action='store_true')
            sub.add_argument('--lang',default='en',choices=['en','ru','he'])
        if name in ('html','draft'):
            focus=sub.add_mutually_exclusive_group()
            focus.add_argument('--focus')
            focus.add_argument('--no-focus',dest='focus',action='store_const',const='')
            sub.add_argument('--scope',choices=['full','person','branch'])
            sub.add_argument('--compact',action=argparse.BooleanOptionalAction)
            sub.add_argument('--lang',choices=['en','ru','he'])
        if name=='html':
            for flag in ('maps','context'):
                sub.add_argument('--'+flag,action=argparse.BooleanOptionalAction)
            sub.add_argument('--public',action='store_true')
            sub.add_argument('--once',action='store_true',help='Do not save display changes')
            sub.add_argument('--reset-view',action='store_true',help='Start with factory display settings')
            sub.add_argument('--check',action='store_true',help='Compare private HTML without writing')
    return p.parse_args()


def handoff(j, *, save_queue=False):
    active=j.active()
    leads=j.all('leads')
    tickets=j.all('tasks')
    ready=[x['id'] for x in ranked(leads,flagged_leads(tickets))]
    if save_queue:
        atomic(safe(j.root,'QUEUE.json'),encode(dict(ready=ready,leads=leads)))
    tasks=[t for t in tickets if t['state']=='open']
    active_leads=[x['id'] for x in leads if x['state']=='active']
    return dict(phase=j.phase(),confirmed=j.confirmed(),session=active,active_leads=active_leads,
                pending=[{k:v for k,v in t.items() if k not in ('query','repeat','begin')} for t in tasks],
                next=ready[:10],ready=len(ready))


def refresh(j):
    with j.transaction():
        status=handoff(j,save_queue=True)
        # No free-form user or archive text is interpreted as Markdown.
        view={**status,'session':{k:v for k,v in status['session'].items() if k!='focus'}}
        lines=['# Past Simple · private handoff','','Read INTAKE.md before continuing.',
               'Check pending work before repeating any search. See QUEUE.json for next actions.',
               '','```json',json.dumps(view,ensure_ascii=False,indent=2).replace(chr(96),'\\u0060'),'```',
               '', 'Run resume using the installed skill’s scripts/work.py from the project folder.']
        atomic(safe(j.root,'HANDOFF.md'),'\n'.join(lines)+'\n')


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


VIEW_DEFAULTS=dict(lang='en',focus=None,scope='full',compact=False,maps=False,context=False)


def saved_view(j):
    value=json.loads(j.meta('private_view') or '{}')
    require(isinstance(value,dict) and set(value)<=set(VIEW_DEFAULTS),
            'Invalid display settings. Use html --reset-view')
    view={**VIEW_DEFAULTS,**value}
    require(view['lang'] in ('en','he','ru') and view['scope'] in ('full','person','branch')
            and all(type(view[k]) is bool for k in ('compact','maps','context')),
            'Invalid display settings. Use html --reset-view')
    if view['focus'] is not None:
        identifier(view['focus'])
    return view


def display_options(j,a):
    if a.public:
        require(not (a.once or a.reset_view or a.check),'Use share-check for a public copy')
    view=VIEW_DEFAULTS.copy() if a.public or getattr(a,'reset_view',False) else saved_view(j)
    for key in view:
        val=getattr(a,key,None)
        if val is not None:
            view[key]=None if key=='focus' and val=='' else val
    if view['focus'] is not None and not a.public:
        person=j.one('people',view['focus'],True)
        require(person,'Unknown focus. Choose a person or use --no-focus')
        view['focus']=person.get('merged_into',view['focus'])
    return view


def html(j,a):
    import render
    validate_links(j.db)
    data=j.data()
    propagate_review(data)
    if a.cmd=='share-check' or a.public:
        require(j.confirmed(), 'Reconfirm the current intake before sharing')
        validate_db(j.db)
        private=protected(data)
        protected_ids={p['id'] for p in data['people'] if p.get('merged_into',p['id']) in private}
        data['protected_names']=set()
        for pid,body in j.db.execute("SELECT id,body FROM versions WHERE kind='people'"):
            if pid in protected_ids:
                p=json.loads(body)
                data['protected_names'].update(strings([p.get('name'),p.get('aliases'),p.get('translations')]))
    if a.cmd=='share-check':
        page=read(a.file)
        require(any(page==public_page(data,lang,context) for lang in ('en','ru','he') for context in (False,True)),
                'Mismatch with current sanitized build. Regenerate and review.')
        return 'Automated checks passed. Review names, free text and permissions manually before sharing.'
    view=display_options(j,a)
    if a.public:
        require(not view['focus'] and not view['compact'] and view['scope']=='full','Use default display options for public copies')
        require(not a.maps,'No location coordinates in public copies.')
        page=public_page(data,view['lang'],view['context'])
    else:
        data['changes']=[dict(id=str(seq),text=f'{kind} · {i}',date=date) for seq,kind,i,date in
            j.db.execute('SELECT seq,kind,id,stamp FROM versions ORDER BY seq DESC LIMIT 25')]
        flagged=flagged_leads(data['tasks'])
        order={row['id']:i for i,row in enumerate(ranked(data['leads'],flagged))}
        for lead in data['leads']:
            if needs_review(lead) or lead['id'] in flagged:
                lead['review_needed']=True
        data['leads'].sort(key=lambda row:order.get(row['id'],len(order)))
        from media import enrich
        from history import annotate
        annotate(j,data)
        enrich(j.root,data)
        index=j.root/'evidence.html'
        page=render.build(projection(data),**view,draft=j.phase() in ('interview','awaiting_launch'),
                          evidence_index=not index.is_symlink() and index.is_file())
    path=safe(j.root,'sharing-candidate.html' if a.public else 'reference.html')
    if getattr(a,'check',False):
        require(path.is_file() and path.read_bytes()==page.encode('utf-8'),
                'Private HTML differs or is missing. Rebuild with html and the intended options.')
        return 'Private HTML matches the current build byte for byte.'
    if not a.public and not getattr(a,'once',False):
        settings=encode(view)
        if j.meta('private_view')!=settings:
            j.meta('private_view',settings)
    atomic(path,page,newline='\n')
    return str(path)+(' • Human review required before sharing.' if a.public else '')


def load(j,raw,insert):
    require(isinstance(raw,dict) and set(raw)<=set(KINDS)-{'tasks','events'},'Unexpected import type')
    count=0
    for k in ('people','sources','relations','claims','archives','leads','hypotheses','notes'):
        if k not in raw:
            continue
        rows=raw[k] if isinstance(raw[k],list) else [raw[k]]
        for obj in rows:
            if insert:
                obj.pop('public',None)
                deps=obj.get('depends',[])
                omitted=[d for d in deps if d.startswith(('events:','tasks:')) and
                         not j.one(*d.split(':',1),optional=True)]
                if omitted:
                    obj.update(depends=[d for d in deps if d not in omitted],
                               missing_dependencies=omitted,review_needed=True)
                if k=='leads' and obj.get('state')=='active':
                    obj['state']='review'
            put(j,k,obj,insert)
            count+=1
    validate_links(j.db)
    for kind,row in propagate_review(j.data()):
        j.save(kind,row)
    return count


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
    import hashlib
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
    from research import recount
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


def command(j,a):
    cmd=a.cmd
    if cmd in ('resume','begin','complete','asset'):
        import workflow
        if cmd=='resume':
            return workflow.resume(j,a.limit,a.queries)
        obj=json.loads(read(a.file))
        if cmd=='begin':
            return workflow.begin(j,a.lead,a.worker,obj)
        if cmd=='complete':
            return workflow.complete(j,a.ticket,a.worker,obj,load)
        return workflow.asset(j,a.ticket,a.worker,obj)
    if cmd=='draft':
        require(not j.db.execute('SELECT 1 FROM runs LIMIT 1').fetchone(),
                'Draft is for the initial interview only. Inspect resume for existing research.')
        obj=json.loads(read(a.file))
        require(isinstance(obj,dict) and obj,'Supply interview records')
        for rows in obj.values():
            for row in rows if isinstance(rows,list) else [rows]:
                require(isinstance(row,dict) and not row.get('public'),'Interview drafts are private')
        load(j,obj,False)
        j.meta('confirmed','')
        a.public=False
        return html(j,a)
    if cmd=='confirm':
        text=j.intake().read_text(encoding='utf8').strip()
        from preflight import DRAFT
        require(text and text!=DRAFT.strip() and any(x.strip() and not x.startswith('#') for x in text.splitlines()),'Complete interview first')
        if j.meta('confirmed') and not j.confirmed():
            require(not j.active() or a.user_ready,'Wait for explicit permission to resume the changed scope')
            for kind in ('people','claims','relations','sources'):
                for obj in j.all(kind):
                    if obj.get('public'):
                        obj['public']=False
                        j.save(kind,obj)
        j.meta('confirmed',digest(j.intake()))
        j.meta('confirmed_at',stamp())
        return 'Confirmed'
    if cmd=='start':
        require(a.user_ready,'Wait for the user to explicitly start research before using --user-ready')
        require(j.confirmed() and not j.active(),'Confirm intake or resume the open session')
        end=''
        if a.deadline:
            d=dt.datetime.fromisoformat(a.deadline.replace('Z','+00:00'))
            require(d.tzinfo and d>dt.datetime.now(dt.timezone.utc),'Future time with zone required')
            end=d.isoformat()
        settings=dict(mode=a.mode,deadline=end,focus=read(a.focus) if a.focus else '')
        settings['after_seq']=j.db.execute('SELECT COALESCE(MAX(seq),0) FROM versions').fetchone()[0]
        j.db.execute('INSERT INTO runs(started,settings) VALUES (?,?)',(stamp(),encode(settings)))
        return handoff(j)
    if cmd=='finish':
        require(j.active() and not handoff(j)['pending'],'No active session or unsettled tasks')
        for lead in j.all('leads'):
            if lead['state']=='active':
                lead.update(state='ready',worker='')
                j.save('leads',lead)
        run=j.active()
        run_id=run.pop('id')
        run['through_seq']=j.db.execute('SELECT COALESCE(MAX(seq),0) FROM versions').fetchone()[0]
        j.db.execute('UPDATE runs SET ended=?,settings=? WHERE id=?',(stamp(),encode(run),run_id))
        return 'Session closed'
    if cmd=='refresh' and a.recount:
        from research import recount
        for lead in j.all('leads'):
            if lead.get('dry'):
                prior=lead['dry']
                recount(j,lead)
                if prior!=lead['dry']:
                    j.save('leads',lead)
    if cmd in ('refresh','status'):
        return handoff(j)
    if cmd=='next':
        return ranked(j.all('leads'),flagged_leads(j.all('tasks')))[:10]
    if cmd=='audit':
        from assessment import audit_collections
        data=projection(j.data())
        issues=audit(data)
        issues.extend(audit_collections(data))
        if a.limit is None:
            return issues
        require(a.limit>0,'Limit must be positive')
        return dict(count=len(issues),issues=issues[:a.limit])
    if cmd=='check':
        validate_db(j.db)
        events={i for i, in j.db.execute("SELECT id FROM items WHERE kind='events'")}
        for kind in ('leads','tasks'):
            for row in j.all(kind):
                for event in event_links(kind,row):
                    require(event in events,f'Missing observation {event}. Inspect redaction preview before repair.')
        hashes={}
        def checked(path):
            file=safe(j.root,path)
            if file not in hashes:
                hashes[file]=digest(file)
            return hashes[file]
        for k in ('sources','people'):
            for row in j.all(k):
                for page in row.get('attachments',[]) if k=='sources' else []:
                    require(checked(page['path'])==page['sha256'],'Changed page '+row['id'])
                if row.get('sha256'):
                    require(checked(row.get('path') or row.get('photo'))==row['sha256'], 'Changed attachment '+row['id'])
        return 'Database and registered file digests verified'
    if cmd=='redact':
        return redaction(j,a)
    if cmd=='get':
        require(a.limit>0,'Limit must be positive')
        if a.id:
            return j.one(a.type,a.id)
        order='DESC' if a.recent else 'ASC'
        rows=[]
        count=0
        for body, in j.db.execute('SELECT body FROM items WHERE kind=? ORDER BY rowid '+order,(a.type,)):
            row=json.loads(body)
            if (a.lead and row.get('lead')!=a.lead) or (a.state and row.get('state')!=a.state):
                continue
            count+=1
            if count<=a.limit:
                rows.append(row)
        if count>a.limit:
            print(f'Showing {a.limit} of {count}. Increase --limit.',file=sys.stderr)
        return rows
    if cmd=='strategies':
        from assessment import strategies
        return strategies(j,a.lead,a.limit,a.offset)
    if cmd=='history':
        return [dict(seq=s,stamp=t,record=json.loads(b)) for s,t,b in
                j.db.execute("SELECT seq,stamp,body FROM versions WHERE kind=? AND id=? ORDER BY seq",(a.type,a.id))]
    if cmd=='lookup':
        from lookup import lookup
        return lookup(j,json.loads(read(a.file)))
    if cmd=='find':
        norm=lambda x:unicodedata.normalize('NFC',x.casefold())
        term=norm(read('-').strip() if a.term=='-' else a.term)
        rows=[]
        seen=set()
        for k,i,b in j.db.execute('SELECT kind,id,body FROM items UNION ALL SELECT kind,id,body FROM versions'):
            if (k,i) not in seen and any(term in norm(x) for x in strings(json.loads(b))):
                rows.append((k,i))
                seen.add((k,i))
        rows.extend(('runs',i) for i,b in j.db.execute('SELECT id,settings FROM runs')
                    if term in norm(json.loads(b).get('focus','')))
        if len(rows)>100:
            print(f'Showing 100 of {len(rows)}. Narrow the term.',file=sys.stderr)
        return rows[:100]
    if cmd=='coverage':
        if a.runs:
            from research import coverage_runs
            return coverage_runs(j,(a.lead,a.source,a.side))
        return coverage(j,(a.lead,a.source,a.side))
    if cmd in ('progress','record'):
        return settle(j,a.ticket,json.loads(read(a.file)),cmd=='record',a.worker)
    if cmd in ('html','share-check'):
        return html(j,a)
    if cmd=='export':
        import exchange,render
        validate_links(j.db)
        data=j.data()
        propagate_review(data)
        if a.format in ('pdf','gedcom'):
            data=projection(data)
        if a.format=='pdf':
            return exchange.export_data(data,a.format,output_file(a.file),
                render.build(data,a.lang,focus=a.focus,scope=a.scope,compact=a.compact))
        require(not a.focus and not a.compact and a.scope=='full' and a.lang=='en','Display options require PDF')
        return exchange.export_data(data,a.format,output_file(a.file))
    local_edit=cmd in ('put','load','merge','split','correct','preserve','review')
    if cmd!='release' and not (local_edit and j.phase()=='closed'):
        j.require_active()
    if cmd=='preserve':
        from media import preserve
        return preserve(j,BASE,json.loads(read(a.file)),load)
    if cmd in ('put','load','import'):
        if cmd=='import':
            import exchange
            obj=exchange.import_data(a.format,file(a.file))
            if a.format=='gedcom' and not a.allow_overlap:
                def names(p):
                    return {normalized_name(v) for v in [p['name'],*p.get('aliases',[])]}-{''}
                prior={n for p in j.all('people') for n in names(p)}
                matches=sum(bool(names(p)&prior) for p in obj.get('people',[]))
                require(not matches,f'{matches} potentially overlapping names. Compare in an isolated project before using --allow-overlap.')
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
    tasks=j.all('tasks')
    if cmd=='reserve':
        return reserve(j,lead,json.loads(read(a.file)),a.worker,tasks)
    tickets=[t for t in tasks if t['lead']==a.lead]
    pending=any(t['state']=='open' for t in tickets)
    if cmd=='claim':
        require(not any(t.get('review_needed') for t in tickets),'Review flagged tickets first')
        require(lead['state']=='ready' and not lead.get('review_needed') and lead.get('dry',0)<3,'Already claimed, awaiting review or unavailable')
        lead.update(state='active',worker=identifier(a.worker))
    elif cmd=='release':
        require(not pending and lead.get('worker')==a.worker,'Wrong owner or unsettled task')
        lead.update(state='ready',worker='')
    elif cmd=='assess':
        from assessment import assess
        return assess(j,lead,json.loads(read(a.file)),a.worker)
    elif cmd=='review':
        require(lead.get('state')!='active' or lead.get('worker')==a.worker,'Review requires current owner')
        why=read(a.file).strip()
        require(why and not pending,'Settle first and provide review rationale')
        # Older journals may have an already reviewed lead with flagged tickets.
        tasks=[t for t in tickets if t.get('review_needed')]
        require(tasks or lead.get('review_needed') or lead['state']=='review',
                'Use assess for a change of strategy. Review only clears evidence flags.')
        for task in tasks:
            require(task['state']=='closed','Settle open tickets before review')
            task.pop('review_needed')
            j.save('tasks',task)
        # Individual observations and dependent claims still need separate review.
        lead.update(reason=why,review_needed=False)
        if lead['state']=='review':
            lead['state']='ready'
    elif cmd=='reopen':
        require(lead.get('state') not in ('active','ready'),'Already active or ready')
        reopen(j,lead,'Explicitly reopened')
        return 'Reopened'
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
        target=output_file(a.directory)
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
        return str(result)+' Check inherited session and confirmation before resuming.'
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
            return exchange.backup(ROOT,output_file(a.file))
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
        if a.cmd not in ('resume','asset','get','next','lookup','find','audit','status','history','strategies','check','coverage','share-check','export','html'):
            try:
                refresh(j)
                if a.cmd in ('start','finish') or hasattr(a,'purge'):
                    j.snapshot(automatic=True)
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
