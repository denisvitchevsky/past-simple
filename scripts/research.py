"""Genealogical evidence rules and resumable, question-scoped archive searches."""
from collections import defaultdict, deque
import re
import sys
import json
from store import identifier, digest, references, require, safe, stamp, uid

STATUS = 'documented established probable possible testimony disputed excluded'.split()
GAPS = {'missing','inaccessible','unreadable'}
FIELDS = dict(people='name',sources='title locator kind',claims='person text status',relations='a b kind status reasoning',
              leads='title next',hypotheses='title',archives='title',notes='title text')


def required(obj, fields):
    for field in fields.split():
        require(isinstance(obj.get(field),str) and obj[field].strip(), f'Missing text field {field}')


def validate_sources(j, obj, mandatory=False):
    src = obj.get('sources',[])
    require(isinstance(src,list) and (src or not mandatory),'Cite at least one registered source')
    for s in src:
        j.one('sources',s)


def needs_review(lead):
    return bool(lead.get('review_needed') or lead['state']=='review'
                or (lead['state'] in ('active','ready') and lead.get('dry',0)>=3)
                or (lead['state']=='exhausted' and not lead.get('assessment')))


def reopen(j, lead, why):
    require(not any(t['lead']==lead['id'] and t['state']=='open' for t in j.all('tasks')), 'Settle pending work first')
    lead.pop('assessment',None)
    lead.pop('dependency',None)
    lead.update(state='ready',reason=why,worker='')
    j.save('leads',lead)


def invalidate(j,kind,i,extra=()):
    """Breadth-first propagation through real dependencies only, including derivative sources."""
    edges=defaultdict(set)
    records={}
    for k in ('sources','claims','relations','hypotheses','leads','notes','events','tasks'):
        for row in j.all(k):
            key=(k,row['id'])
            records[key]=row
            for parent in references(k,row):
                edges[parent].add(key)
    seen={(kind,i),*extra}
    todo=deque(seen)
    while todo:
        for key in edges[todo.popleft()]:
            if key in seen:
                continue
            seen.add(key)
            todo.append(key)
            o=records[key]
            before=o.copy()
            o.update(review_needed=True,public=False)
            if key[0]=='leads':
                o.pop('assessment',None)
            if key[0]=='leads' and o.get('state') in ('resolved','exhausted'):
                o.update(state='ready',worker='',reason=f'Recheck after change to {kind}:{i}')
            if o!=before:
                j.save(key[0],o)


def put(j,kind,obj,insert=False):
    require(kind in FIELDS and isinstance(obj,dict), 'Use dedicated commands for tasks and events')
    required(obj,'id '+FIELDS[kind])
    old=j.one(kind,obj['id'],True)
    require(not insert or not old, 'Duplicate ID on import')
    if old:
        require(obj.get('_rev')==old.get('_rev'), 'Missing or stale _rev. Read the current record first.')
        if obj==old:
            return
        if old.get('public') and obj.get('public'):
            obj['public']=False
        if kind=='leads' and any(t['lead']==obj['id'] for t in j.all('tasks')):
            require(all(old.get(k)==obj.get(k) for k in ('title','person','question')), 'New research question requires a new lead')
    for field in ('birth','death','date','place'):
        require(isinstance(obj.get(field,''),str), 'Use text dates and places')
    require(not (obj.get('photo') and obj.get('path')), 'Use one attachment per record')
    require(isinstance(obj.get('depends',[]),list) and all(isinstance(x,str) for x in obj.get('depends',[])), 'Invalid dependencies')
    if kind=='people':
        require(isinstance(obj.get('aliases',[]),list) and all(isinstance(n,str) for n in obj.get('aliases',[])), 'Aliases must be strings')
        require(obj.get('living') is None or type(obj['living']) is bool,'Use a boolean for living')
        require(insert or obj.get('merged_into')==(old or {}).get('merged_into'), 'Use merge or split')
    for field in ('photo','path'):
        if obj.get(field):
            from managed_files import canonical_attachment
            safe(j.root,obj[field])
            obj[field]=canonical_attachment(j.root,obj[field])
            p=safe(j.root,obj[field])
            require((j.root/'Research') in p.parents and p.is_file(), 'Use an existing local Research/ attachment')
            current=digest(p)
            if not old and 'sha256' in obj:
                require(obj['sha256']==current,'Attachment digest mismatch. Supply the original file before importing.')
            if old and old.get('sha256') and old['sha256']!=current:
                require(obj.pop('replace_digest',None)==old['sha256'],'Attachment changed. Verify it and provide replace_digest with the previous checksum.')
            obj['sha256']=current
    require(not obj.get('sha256') or obj.get('photo') or obj.get('path'),'Digest without an attachment')
    if kind=='sources':
        if 'independence_group' in obj:
            identifier(obj['independence_group'])
        from media import register
        register(j,obj)
    if kind=='claims' and obj.get('family_relation'):
        rel=j.one('relations',obj['family_relation'])
        pair=[rel['a'],rel['b']]
        require(rel['kind']=='partner' and obj['person'] in pair and obj.get('family_pair',pair)==pair,
                'Wrong partner or family for this claim')
        if insert and not obj.get('family_pair'):
            obj['review_needed']=True
        obj['family_pair']=pair
    if kind=='relations' and old and any(old[k]!=obj[k] for k in ('a','b','kind')):
        require(not any(c.get('family_relation')==obj['id'] for c in j.all('claims')),
                'Partner claim attached. Create a separate relationship and review the original first.')
    for f in ('person','a','b'):
        if obj.get(f):
            j.one('people',obj[f])
    if kind in ('claims','relations'):
        require(obj['status'] in STATUS,'Unknown evidence status')
        if obj['status']=='established':
            required(obj,'reasoning')
        if kind=='relations':
            a,b=(j.one('people',obj[f]) for f in ('a','b'))
            require(a.get('merged_into',a['id'])!=b.get('merged_into',b['id']),'Self-relationship')
    if kind=='leads':
        obj.setdefault('state','ready')
        require(obj['state']!='exhausted','Use assess with the full question checklist')
        require(obj['state'] in ('ready','blocked','resolved','review'), 'Use claim/release for active leads')
        require(not old or old['state']!='exhausted','Reopen the question before editing it')
        require('assessment' not in obj or (old and obj['assessment']==old.get('assessment')),
                'Only assess can record a strategy or question review')
        if old and old.get('assessment') and all(obj.get(k)==old.get(k) for k in ('state','reason','next','dependency')):
            obj['assessment']=old['assessment']
        else:
            obj.pop('assessment',None)
        require(not (old and old.get('state')=='active'), 'Release before editing')
        if obj['state']=='blocked':
            required(obj,'dependency')
        if obj['state']=='resolved':
            required(obj,'reason')
        require(type(obj.get('priority',0)) is int, 'Use integer priority')
        obj['dry']=(old or {}).get('dry',0)
        obj['review_through']=(old or {}).get('review_through')
        obj['worker']=''
    validate_sources(j,obj,kind in ('claims','relations') or (kind=='leads' and obj['state']=='resolved'))
    if old==obj:
        return
    if old and kind in ('sources','claims','relations','people') and not insert:
        required(obj,'change_reason')
        require(old.get('change_reason')!=obj['change_reason'],'Provide a fresh reason for this change')
    j.save(kind,obj)
    # A new assertion cannot change an existing record unless it was already
    # referenced. Dangling links are rejected at the transaction boundary.
    if old:
        ignored={'_rev','public','change_reason'}
        if any(old.get(f)!=obj.get(f) for f in (old.keys()|obj.keys())-ignored):
            invalidate(j,kind,obj['id'])


def merge(j,i,target=None):
    person=j.one('people',i)
    if target:
        other=j.one('people',target)
        require(i!=target and not person.get('merged_into') and not other.get('merged_into') and
                not any(p.get('merged_into')==i for p in j.all('people')),'Cannot chain or cycle identity merges')
        group={target,i}|{p['id'] for p in j.all('people') if p.get('merged_into')==target}
        for rel in j.all('relations'):
            require(rel['status']=='excluded' or not {rel['a'],rel['b']}<=group,'Merge would create self-relationship')
        person['merged_into']=target
    else:
        target=person.pop('merged_into',None)
        require(target,'Identity is separate')
        other=j.one('people',target)
    person['public']=False
    j.save('people',person)
    other['public']=False
    j.save('people',other)
    invalidate(j,'people',i,[('people',target)])


def projection(data):
    """Reversible identity grouping for display. Preserve each original in storage."""
    ids={p['id']:p['merged_into'] for p in data['people'] if p.get('merged_into')}
    if ids:
        people={p['id']:p for p in data['people']}
        for i,into in ids.items():
            target=people[into]
            target.setdefault('aliases',[]).extend([people[i]['name'],*people[i].get('aliases',[])])
            if people[i].get('living') is not False:
                target['living']=True
        data['people']=[p for p in data['people'] if p['id'] not in ids]
        data['relations']=[r for r in data['relations'] if ids.get(r['a'],r['a'])!=ids.get(r['b'],r['b'])]
        for o in data['claims']+data['relations']+data['leads']:
            if o.get('family_pair'):
                o['family_pair']=[ids.get(pid,pid) for pid in o['family_pair']]
            for f in ('person','a','b'):
                if o.get(f) in ids:
                    o[f]=ids[o[f]]
    return data


def positions(o):
    return range(o['start'],o['end']+1,o['step'])


def key(o):
    return o['lead'],o.get('source'),o.get('side')


def coverage(j,who):
    seen={}
    for event in j.all('events'):
        if key(event)==who and 'start' in event:
            for p in positions(event):
                seen[p]=event['outcome']
    return seen


def coverage_runs(j,who):
    latest={}
    for event in j.all('events'):
        if key(event)==who and 'start' in event:
            for n in positions(event):
                latest[n]=event
    runs=[]
    for n,event in sorted(latest.items()):
        if runs and runs[-1]['event']==event['id'] and n==runs[-1]['end']+event['step']:
            runs[-1]['end']=n
        else:
            runs.append(dict(start=n,end=n,step=event['step'],side=event['side'],
                             outcome=event['outcome'],event=event['id'],corrected=bool(event.get('corrected'))))
    return runs


def reserve(j,lead,obj,worker,tasks,proof=None):
    j.require_active()
    required(obj,'query')
    if 'repeat' in obj:
        required(obj,'repeat')
    require(lead['state']=='active' and lead.get('worker')==worker,'Claim lead with this worker first')
    require(not lead.get('review_needed'),'Recheck flagged lead before reserving')
    require(lead.get('dry',0)<3,'Review after three inconclusive searches')
    t=dict(id=uid(),lead=lead['id'],query=obj['query'],worker=worker,state='open',started=stamp(),repeat=obj.get('repeat',''))
    if any(k in obj for k in ('source','side','start','end','step')):
        j.one('archives',obj['source'])
        t.update(source=obj['source'],side=obj.get('side','page'),start=obj['start'],end=obj['end'],step=obj.get('step',1),cursor=obj['start'])
        require(t['side'] in ('front','back','page') and all(type(t[k]) is int for k in ('start','end','step')) and
                0<=t['start']<=t['end']<=10**9 and t['end']-t['start']<=100000 and t['step']>0 and t['end'] in positions(t),'Invalid inclusive range')
        seen=coverage(j,key(t))
        require(not any(p in seen for p in positions(t)) or str(t['repeat']).strip(), 'Give repeat reason for previously observed range')
    hints=set()
    for prior in tasks:
        if prior['lead']!=t['lead']:
            if len(hints)<5 and (('source' in t and t['source']==prior.get('source') and
                    t['side']==prior['side'] and max(t['start'],prior['start'])<=min(t['end'],prior['end']))
                    or ('source' not in t and t['query']==prior['query'])):
                hints.add(prior['lead'])
            continue
        require(not prior.get('review_needed'),'Review flagged tickets before reserving')
        require(prior['state']!='open','Settle the existing task first')
        if 'start' not in t and ' '.join(t['query'].casefold().split())==' '.join(prior['query'].casefold().split()):
            require(str(t['repeat']).strip(),'Explain repeated query')
    if hints:
        print('Possible shared material on leads',','.join(sorted(hints)),'. Check assets independently.',file=sys.stderr)
    if proof:
        t['begin']=proof
    j.save('tasks',t)
    return t['id']


def observation(j,obj):
    required(obj,'outcome result')
    require(obj['outcome'] in GAPS|{'cancelled','other','evidence','candidate','no-match'}, 'Unknown outcome')
    validate_sources(j,obj,obj['outcome'] in ('candidate','evidence'))
    return {k:obj[k] for k in ('outcome','result','sources') if k in obj}


def settle(j,ticket,obj,final,worker="main"):
    task=j.one('tasks',ticket)
    require(worker==task['worker'],'Wrong worker for this task')
    require(task['state']=='open', 'Already closed')
    supplied=obj.get('task_rev',obj.get('_rev'))
    if supplied is not None or task.get('checkpoint') or any(e.get('ticket')==ticket for e in j.all('events')):
        require(supplied==task['_rev'],'Stale task. Read the current task and supply task_rev.')
    lead=j.one('leads',task['lead'])
    e=dict(observation(j,obj),id=uid(),ticket=ticket,lead=lead['id'],stamp=stamp())
    if e['outcome']=='cancelled':
        require(final and 'through' not in obj,'Cancel unexamined remainder only')
    elif 'source' in task:
        n=obj['through']
        require(type(n) is int and n in positions(task) and n>=task['cursor'] and (final or n<task['end']), 'Invalid checkpoint position')
        e.update(source=task['source'],side=task['side'],step=task['step'],start=task['cursor'],end=n)
        task['cursor']=n+task['step'] if n<task['end'] else None
    else:
        require('through' not in obj, 'Unexpected position')
    if 'start' not in e and e['outcome']!='cancelled':
        require(not any(prior['ticket']==ticket and all(prior.get(f)==e.get(f) for f in ('result','sources','outcome'))
                        for prior in j.all('events')), 'Duplicate checkpoint. Use a distinct result or cancel the remainder.')
    task['checkpoint']=e['id']
    task['checkpoints']=task.get('checkpoints',0)+1
    if final:
        require(not any(json.loads(v).get('owner')==ticket for (v,) in
                        j.db.execute("SELECT value FROM meta WHERE key LIKE 'asset:%' AND value LIKE ?",('%'+ticket+'%',))),
                'Register or abandon pending material first')
        task.update(state='closed',ended=stamp())
    if 'start' in e:
        for prev in j.all('events'):
            if 'start' in prev and key(prev)==key(e) and prev['outcome']!=e['outcome'] and any(x in positions(prev) for x in positions(e)):
                e.setdefault('conflicting_events',[]).append(prev['id'])
                invalidate(j,'events',prev['id'])
                lead['review_needed']=True
    j.save('events',e)
    j.save('tasks',task)
    if final:
        recount(j,lead)
    j.save('leads',lead)
    return dict(event=e['id'],_rev=e['_rev'],task_rev=task['_rev'],dependency='events:'+e['id'],state=task['state'],first_remaining=task.get('cursor'),review=lead.get('dry',0)>=3 or bool(lead.get('review_needed')),
                reassess=not final and task['checkpoints']>=3)


def correct(j,i,obj):
    e=j.one('events',i)
    required(obj,'change_reason')
    require(e['_rev']==obj.get('_rev'),'Stale correction. Reload the latest event and supply _rev.')
    require(obj['outcome']!='cancelled' and e['outcome']!='cancelled','Cannot replace observation with cancellation')
    e.pop('sources',None)
    e.pop('review_needed',None)
    e.update(observation(j,obj),change_reason=obj['change_reason'],corrected=stamp())
    j.save('events',e)
    invalidate(j,'events',i)
    lead=j.one('leads',e['lead'])
    recount(j,lead)
    if lead['state'] in ('resolved','exhausted') or (lead['state']=='blocked' and lead.get('assessment')):
        reopen(j,lead,'Recheck corrected observation '+i)
    else:
        if i in lead.get('assessment',{}).get('events',[]):
            lead.pop('assessment')
            lead['review_needed']=True
        j.save('leads',lead)


def recount(j,lead):
    closed={t['id'] for t in j.all('tasks') if t['lead']==lead['id'] and t['state']=='closed'}
    outcomes=defaultdict(set)
    for event in j.all('events'):
        if event['lead']!=lead['id']:
            continue
        if event['id']==lead.get('review_through'):
            outcomes.clear()
        elif event['ticket'] in closed and event['outcome']!='cancelled':
            outcomes[event['ticket']].add(event['outcome'])
    dry=0
    for values in outcomes.values():
        dry=0 if values & {'candidate','evidence'} else dry+1
    lead['dry']=dry


def flagged_leads(tasks):
    return {t['lead'] for t in tasks if t.get('review_needed')}


def ranked(leads,flagged):
    scores={'value':2,'discrimination':2,'accessibility':1,'reliability':1,'effort':-1}
    rows=[]
    for lead in leads:
        if lead['id'] in flagged or lead['state']!='ready' or lead.get('dry',0)>=3 or lead.get('review_needed'):
            continue
        vals=lead.get('scores',{})
        if not isinstance(vals,dict):
            vals={}
        parts={k:v*vals[k] for k,v in scores.items() if type(vals.get(k)) is int}
        rows.append(dict(lead,weights=parts,score=sum(parts.values())))
    return sorted(rows,key=lambda x:(-x.get('priority',0),-x['score'],x['id']))


def audit(data):
    issues=[]
    years={}
    names=defaultdict(list)
    parents=defaultdict(set)
    sources={s['id']:s for s in data['sources']}
    residences=defaultdict(set)
    dates=defaultdict(set)
    for p in data['people']:
        i=p['id']
        names[p['name'].casefold()].append(i)
        for k in ('birth','death'):
            if p.get(k):
                v=str(p[k])
                if re.fullmatch(r'\d{4}(-\d\d-\d\d)?',v):
                    dates[i,k].add(v)
                    years[i,k]=int(v[:4])
                else:
                    issues.append(f'{i} verify calendar and date {k}')
        if years.get((i,'birth'),0)>years.get((i,'death'),9999):
            issues.append(i+' death precedes birth')
    for ids in names.values():
        if len(ids)>1:
            issues.append('Possible namesakes '+','.join(ids))
    for o in data['claims']+data['relations']:
        if o.get('review_needed') or o['status'] in ('disputed','possible','probable'):
            issues.append(o['id']+' needs verification')
        if not o.get('sources') or any(s not in sources for s in o['sources']):
            issues.append(o['id']+' missing citation')
        roots=set()
        groups=set()
        for sid in o.get('sources',[]):
            chain=set()
            shared=set()
            while sid in sources:
                group=sources[sid].get('independence_group')
                if group:
                    shared.add(group)
                if not sources[sid].get('origin'):
                    break
                if sid in chain:
                    issues.append(o['id']+' cyclic source origin')
                    break
                chain.add(sid)
                sid=sources[sid]['origin']
            if groups & shared:
                issues.append(o['id']+' shared information group')
            groups.update(shared)
            roots.add(sid)
        if len(roots)<len(o.get('sources',[])):
            issues.append(o['id']+' shared source origin')
        if o['status']=='excluded':
            continue
        if o.get('kind') in ('birth','death') and o.get('date') and o.get('person'):
            value=str(o['date'])
            dates[o['person'],o['kind']].add(value)
            if re.fullmatch(r'\d{4}(?:-\d\d-\d\d)?',value):
                years.setdefault((o['person'],o['kind']),int(value[:4]))
        if o.get('kind')=='residence' and o.get('date') and o.get('place'):
            residences[o['person'],o['date']].add(o['place'])
        if o.get('kind') in ('parent','adoptive') and 'a' in o:
            a,b=o['a'],o['b']
            parents[b].add(a)
            if (b,'birth') in years and (a,'birth') in years and not 12<=years[b,'birth']-years[a,'birth']<=80:
                issues.append(o['id']+' review parent ages')
    for (i,k),values in dates.items():
        if any(not max(values,key=len).startswith(x) for x in values):
            issues.append(i+' conflicting '+k)
    for (i,date),places in residences.items():
        if len(places)>1:
            issues.append(i+' check multiple residences '+date)
    for p in data['people']:
        i=p['id']
        if years.get((i,'birth'),0)>years.get((i,'death'),9999):
            if i+' death precedes birth' not in issues:
                issues.append(i+' death precedes birth')
        if not parents[i]:
            issues.append(i+' no parents linked')
        seen=set()
        todo=list(parents[i])
        while todo:
            a=todo.pop()
            if a==i:
                issues.append(i+' ancestry cycle')
                break
            if a not in seen:
                todo.extend(parents[a])
                seen.add(a)
        for k in ('birth','death'):
            if p.get(k) and not any(c['person']==i and c.get('kind')==k and c.get('date')==p[k] and c['status']!='excluded' for c in data['claims']):
                issues.append(i+' verify uncited summary '+k)
    for lead in data.get('leads',[]):
        if lead['state']=='exhausted' and not lead.get('assessment'):
            issues.append(lead['id']+' legacy exhaustion needs a question checklist')
    for a in data['archives']:
        if not a.get('years') or a.get('gaps'):
            issues.append(a['id']+' verify archive coverage')
    return issues


def propagate_review(data):
    """Close review flags transitively, including on older journals and partial imports."""
    records={}
    edges=defaultdict(set)
    pending=deque()
    changed=[]
    for kind in ('sources','claims','relations','hypotheses','leads','notes','events','tasks'):
        for row in data[kind]:
            key=(kind,row['id'])
            records[key]=row
            if row.get('missing_dependencies') and not row.get('review_needed'):
                row.update(review_needed=True,public=False)
                changed.append((kind,row))
            if row.get('review_needed'):
                pending.append(key)
            for ref in references(kind,row):
                edges[ref].add(key)
    while pending:
        for key in edges[pending.popleft()]:
            row=records[key]
            if not row.get('review_needed'):
                row.update(review_needed=True,public=False)
                changed.append((key[0],row))
                pending.append(key)
    return changed
