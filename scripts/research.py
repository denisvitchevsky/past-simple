"""Genealogical evidence rules and resumable, question-scoped archive searches."""
from collections import defaultdict
import re
from store import KINDS, digest, encode, identifier, require, safe, stamp, uid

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


def reopen(j, lead, why):
    require(not any(t['lead']==lead['id'] and t['state']=='open' for t in j.all('tasks')), 'Settle pending work first')
    lead.update(state='ready',reason=why,worker='')
    j.save('leads',lead)


def invalidate(j, kind, i, people=()):
    """Propagate explicit dependencies. Never turn a newly found alias into proof."""
    changed={kind+':'+i}
    people=set(people)
    found=True
    while found:
        found=False
        for k in ('claims','relations','hypotheses','leads'):
            for o in j.all(k):
                name=k+':'+o['id']
                if name in changed:
                    continue
                depends=set(o.get('depends',[])) | {'sources:'+s for s in o.get('sources',[])}
                if k in ('claims','relations'):
                    depends.update('people:'+o[f] for f in ('a','b','person') if o.get(f))
                if not depends.intersection(changed) and not (k=='leads' and o.get('person') in people):
                    continue
                changed.add(name)
                found=True
                people.update(o[f] for f in ('a','b','person') if o.get(f))
                o['review_needed']=True
                o['public']=False
                if k=='leads' and o.get('state') in ('resolved','exhausted','blocked'):
                    o.update(state='ready',worker='',reason='Recheck after change to '+kind+':'+i)
                j.save(k,o)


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
        require(obj.get('merged_into')==(old or {}).get('merged_into'), 'Use merge or split')
    for field in ('photo','path'):
        if obj.get(field):
            from exchange import canonical_attachment
            safe(j.root,obj[field])
            obj[field]=canonical_attachment(j.root,obj[field])
            p=safe(j.root,obj[field])
            require((j.root/'Research') in p.parents and p.is_file(), 'Use an existing local Research/ attachment')
            current=digest(p)
            if old and old.get('sha256') and old['sha256']!=current:
                require(obj.pop('replace_digest',None)==old['sha256'],'Attachment changed. Verify it and provide replace_digest with the previous checksum.')
            obj['sha256']=current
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
        require(obj['state'] in ('ready','blocked','exhausted','resolved','review'), 'Use claim/release for active leads')
        require(not (old and old.get('state')=='active'), 'Release before editing')
        if obj['state']=='blocked':
            required(obj,'dependency')
        if obj['state'] in ('exhausted','resolved'):
            required(obj,'reason')
        require(type(obj.get('priority',0)) is int, 'Use integer priority')
        obj['dry']=(old or {}).get('dry',0)
        obj['worker']=''
    validate_sources(j,obj,kind in ('claims','relations') or (kind=='leads' and obj['state']=='resolved'))
    if old==obj:
        return
    if old and kind in ('sources','claims','relations','people') and not insert:
        required(obj,'change_reason')
        require(old.get('change_reason')!=obj['change_reason'],'Provide a fresh reason for this change')
    j.save(kind,obj)
    if old or kind in ('claims','relations','people'):
        people=[obj[k] for k in ('person','a','b') if obj.get(k)]
        invalidate(j,kind,obj['id'],people+([obj['id']] if kind=='people' else []))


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
        require(person.pop('merged_into',None),'Identity is separate')
    person['public']=False
    j.save('people',person)
    invalidate(j,'people',i,[i,target] if target else [i])


def projection(data):
    """Reversible identity grouping for display. Preserve each original in storage."""
    ids={p['id']:p['merged_into'] for p in data['people'] if p.get('merged_into')}
    if ids:
        people={p['id']:p for p in data['people']}
        for i,into in ids.items():
            people[into].setdefault('aliases',[]).append(people[i]['name'])
        data['people']=[p for p in data['people'] if p['id'] not in ids]
        for o in data['claims']+data['relations']+data['leads']:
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


def reserve(j,lead,obj,worker):
    j.require_active()
    required(obj,'query')
    require(lead['state']=='active' and lead.get('worker')==worker,'Claim lead with this worker first')
    require(lead.get('dry',0)<3,'Review after three inconclusive searches')
    t=dict(id=uid(),lead=lead['id'],query=obj['query'],worker=worker,state='open',started=stamp(),repeat=obj.get('repeat',''))
    if any(k in obj for k in ('source','side','start','end','step')):
        j.one('archives',obj['source'])
        t.update(source=obj['source'],side=obj.get('side','page'),start=obj['start'],end=obj['end'],step=obj.get('step',1),cursor=obj['start'])
        require(t['side'] in ('front','back','page') and all(type(t[k]) is int for k in ('start','end','step')) and
                0<=t['start']<=t['end']<=10**9 and t['end']-t['start']<=100000 and t['step']>0 and t['end'] in positions(t),'Invalid inclusive range')
        seen=coverage(j,key(t))
        require(not any(p in seen for p in positions(t)) or str(t['repeat']).strip(), 'Give repeat reason for previously observed range')
    for prior in j.all('tasks'):
        if prior['lead']!=t['lead']:
            continue
        require(prior['state']!='open','Settle the existing task first')
        if 'start' not in t and ' '.join(t['query'].casefold().split())==' '.join(prior['query'].casefold().split()):
            require(str(t['repeat']).strip(),'Explain repeated query')
    j.save('tasks',t)
    return t['id']


def observation(j,obj):
    required(obj,'outcome result')
    require(obj['outcome'] in GAPS|{'cancelled','other','evidence','candidate','no-match'}, 'Unknown outcome')
    validate_sources(j,obj,obj['outcome'] in ('candidate','evidence'))
    return {k:obj[k] for k in ('outcome','result','sources') if k in obj}


def settle(j,ticket,obj,final):
    task=j.one('tasks',ticket)
    require(task['state']=='open', 'Already closed')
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
    if final:
        task.update(state='closed',ended=stamp())
    if e['outcome']!='cancelled':
        lead['dry']=0 if e['outcome'] in ('evidence','candidate') else lead.get('dry',0)+1
    if 'start' in e:
        for prev in j.all('events'):
            if 'start' in prev and key(prev)==key(e) and prev['outcome']!=e['outcome'] and any(x in positions(prev) for x in positions(e)):
                e.setdefault('conflicting_events',[]).append(prev['id'])
                invalidate(j,'events',prev['id'])
                lead['review_needed']=True
    j.save('events',e)
    j.save('tasks',task)
    j.save('leads',lead)
    return dict(event=e['id'],state=task['state'],first_remaining=task.get('cursor'),review=lead.get('dry',0)>=3)


def correct(j,i,obj):
    e=j.one('events',i)
    required(obj,'change_reason')
    require(obj['outcome']!='cancelled' and e['outcome']!='cancelled','Cannot replace observation with cancellation')
    e.pop('sources',None)
    e.update(observation(j,obj),change_reason=obj['change_reason'],corrected=stamp())
    j.save('events',e)
    invalidate(j,'events',i)
    lead=j.one('leads',e['lead'])
    if lead['state']!='active':
        reopen(j,lead,'Recheck corrected observation '+i)


def ranked(j):
    scores={'value':2,'discrimination':2,'accessibility':1,'reliability':1,'effort':-1}
    rows=[]
    for lead in j.all('leads'):
        if lead['state']!='ready':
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
        roots={sources.get(i,{}).get('origin',i) for i in o.get('sources',[])}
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
    for a in data['archives']:
        if not a.get('years') or a.get('gaps'):
            issues.append(a['id']+' verify archive coverage')
    return issues
