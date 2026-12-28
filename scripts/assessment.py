"""Decide which lead transitions a documented method review can support."""
import json
from research import GAPS, required
from store import require

AVENUES = ('names','geography','collections','associates','relationships','coverage')
STATES = ('searched','unavailable','inapplicable','promising')
CHECKED = {'no-match','candidate','evidence'}


def normalized(text):
    return ' '.join(text.casefold().split())


def strategies(j,lead_id,limit,offset):
    """Page distinct methods newest first, keeping evidence and plans local."""
    require(1<=limit<=50 and offset>=0,'Use limit 1–50 and a nonnegative offset')
    j.one('leads',lead_id)
    seen=set()
    rows=[]
    for seq,raw in j.db.execute("SELECT seq,body FROM versions WHERE kind='leads' AND id=? ORDER BY seq DESC",(lead_id,)):
        row=json.loads(raw)
        plan=row.get('assessment') or {}
        for text in (plan.get('next'),plan.get('strategy'),row.get('next') if not plan else None):
            key=normalized(text) if text else ''
            if not key or key in seen:
                continue
            seen.add(key)
            if len(seen)<=offset:
                continue
            if len(rows)==limit:
                return dict(methods=rows,next_offset=offset+limit)
            rows.append(dict(seq=seq,method=text[:180]+('…' if len(text)>180 else '')))
    return dict(methods=rows,next_offset=None)


def check_next(j,lead,plan,observations):
    required(plan,'next')
    proposed=normalized(plan['next'])
    seen={normalized(lead['next'])}
    if plan.get('strategy'):
        seen.add(normalized(plan['strategy']))
    for body, in j.db.execute("SELECT body FROM versions WHERE kind='leads' AND id=?",
                              (lead['id'],)):
        old=json.loads(body).get('assessment') or {}
        if old.get('next'):
            seen.add(normalized(old['next']))
        if old.get('strategy'):
            seen.add(normalized(old['strategy']))
    require(proposed not in seen,'Describe a different test, including what new evidence makes a retry useful')
    require(observations,'No new completed observations to reassess')


def collection_keys(get_source,event):
    # Use registered upstream sources when available. A second index of one
    # original does not supply another independent collection.
    keys=set()
    for sid in event.get('sources',[]):
        seen=set()
        while True:
            require(sid not in seen,'Cyclic source origin')
            seen.add(sid)
            source=get_source(sid)
            require(not source.get('review_needed'),'Check the flagged source before relying on it')
            # A second citation, crop reference or transcription can share the same original.
            for page in [source,*source.get('attachments',[])]:
                if page.get('sha256'):
                    keys.add(('file',page['sha256']))
            if source.get('independence_group'):
                keys.add(('information',source['independence_group']))
            if not source.get('origin'):
                keys.add(('sources',sid))
                break
            sid=source['origin']
    if event.get('source'):
        keys.add(('archives',event['source']))
    return keys


def distinct_collections(get_source,checked):
    roots=[(e['ticket'],collection_keys(get_source,e)) for e in checked]
    return any(a!=b and x and y and x.isdisjoint(y) for a,x in roots for b,y in roots)


def audit_collections(data):
    """Recheck older closures without changing the journal or opening media."""
    events={row['id']:row for row in data['events']}
    sources={row['id']:row for row in data['sources']}
    for lead in data['leads']:
        if lead['state']!='exhausted':
            continue
        route=lead.get('assessment',{}).get('avenues',{}).get('collections',{})
        if route.get('status')!='searched':
            continue
        try:
            observations=[events[i] for i in route.get('events',[])]
            checked=[e for e in observations if e['lead']==lead['id'] and e['outcome'] in CHECKED]
            if distinct_collections(sources.__getitem__,checked):
                continue
        except (KeyError,ValueError):
            pass
        yield lead['id']+' reopen and verify independent collections'


def question(j,plan,events,tasks,log):
    routes=plan.get('avenues')
    require(isinstance(routes,dict) and set(routes)==set(AVENUES),
            'Explain all six avenues: '+', '.join(AVENUES))
    states=set()
    used=set()
    for key,route in routes.items():
        allowed={'status','reason','events'}
        if key=='names':
            allowed.add('nicknames')
        require(isinstance(route,dict) and set(route)<=allowed,
                'Expected status, reason and optional event IDs for '+key)
        required(route,'status reason')
        status=route['status']
        require(status in STATES,'Invalid status for '+key)
        states.add(status)
        ids=route.get('events',[])
        require(isinstance(ids,list) and all(isinstance(i,str) and i in events for i in ids),
                'Cite completed, non-cancelled observations from this lead')
        used.update(ids)
        if key=='names' and (status=='searched' or 'nicknames' in route):
            required(route,'nicknames')
        if status!='searched':
            continue
        checked=[events[i] for i in ids if events[i]['outcome'] in CHECKED]
        require(checked,'A searched avenue needs a checked observation for '+key)
        if key=='collections':
            require(distinct_collections(lambda sid:j.one('sources',sid),checked),
                    'Cite separate searches of distinct collections or explain the missing comparison')
    if 'promising' in states:
        return 'ready',used
    if 'unavailable' in states:
        return 'blocked',used
    require(routes['coverage']['status']=='searched','Verify coverage before exhausting a question')
    require(not any(e.get('review_needed') for e in events.values()),
            'Resolve flagged observations before exhaustion')
    if any(e['outcome'] in GAPS or e['outcome']=='cancelled' for e in log) or any(
            t.get('cursor') is not None for t in tasks.values()):
        required(plan,'gaps')
    accounted={i for r in routes.values() if r['status']=='searched' for i in r.get('events',[])}
    require(not any(e['outcome'] in ('candidate','evidence') and i not in accounted
                    for i,e in events.items()),'Account for every candidate and evidence observation')
    return 'exhausted',used


def assess(j,lead,plan,worker):
    require(isinstance(plan,dict) and plan.get('_rev')==lead['_rev'],'Get the current lead and supply _rev')
    require(lead['state']=='ready' or (lead['state']=='active' and lead.get('worker')==worker),
            'Use a ready lead or its current owner')
    require(not lead.get('review_needed'),'Review flagged dependencies first')
    required(plan,'scope reason reopen_when')
    require(plan['scope'] in ('strategy','question'),'Choose strategy or question')
    allowed={'scope','reason','_rev','reopen_when','next'}
    allowed.update({'strategy'} if plan['scope']=='strategy' else {'avenues','gaps'})
    require(set(plan)<=allowed,'Unknown assessment field')
    for k in ('gaps','next'):
        if k in plan:
            required(plan,k)
    tasks={t['id']:t for t in j.all('tasks') if t['lead']==lead['id']}
    require(all(t['state']=='closed' for t in tasks.values()),'Settle pending work first')
    require(not any(t.get('review_needed') for t in tasks.values()),'Review flagged tickets first')
    log=[e for e in j.all('events') if e['lead']==lead['id'] and e['ticket'] in tasks]
    events={e['id']:e for e in log if e['outcome']!='cancelled'}
    fresh=[]
    for e in log:
        if e['id']==lead.get('review_through'):
            fresh.clear()
        elif e['outcome']!='cancelled':
            fresh.append(e['id'])
    if plan['scope']=='strategy':
        required(plan,'strategy')
        state,used='ready',set(fresh)
    else:
        state,used=question(j,plan,events,tasks,log)
    if state=='ready':
        check_next(j,lead,plan,fresh)
    else:
        require('next' not in plan,'A remaining next test belongs under promising')
    plan.pop('_rev')
    if state=='exhausted':
        used.update(events)
    plan['events']=sorted(used)
    plan['sources']=sorted({s for i in used for s in events[i].get('sources',[])})
    plan['archives']=sorted({events[i]['source'] for i in used if events[i].get('source')})
    lead.pop('dependency',None)
    if state=='blocked':
        lead['dependency']=plan['reopen_when']
    lead.update(assessment=plan,reason=plan['reason'],next=plan.get('next',plan['reopen_when']),
                state=state if state!='ready' else lead['state'],dry=0,
                review_through=log[-1]['id'] if log else None)
    if state!='ready':
        lead['worker']=''
    j.save('leads',lead)
    return dict(state=lead['state'],scope=plan['scope'],next=lead['next'],_rev=lead['_rev'])
