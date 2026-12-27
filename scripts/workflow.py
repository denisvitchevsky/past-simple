"""Small journal operations. Call under the same transaction as the research commands."""
import datetime as dt
import hashlib
import json
from collections import Counter

from research import flagged_leads, needs_review, ranked, required, reserve, settle
from store import digest, encode, identifier, require, safe, stamp


def fingerprint(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()


def receipt(tasks,verb,target,worker,obj):
    token=identifier(obj['request_id'])
    value=fingerprint([verb,target,worker,obj])
    for task in tasks:
        for name in ('begin','complete'):
            saved=task.get(name,{})
            if saved.get('token')==token:
                require(saved['hash']==value,'Request ID already used with different input')
                return task,None
    return None,dict(token=token,hash=value)


def begin(j,lead_id,worker,obj):
    tasks=j.all('tasks')
    task,proof=receipt(tasks,'begin',lead_id,worker,obj)
    if proof:
        j.require_active()
        if lead_id=='@next':
            choices=ranked(j.all('leads'),flagged_leads(tasks))
            require(choices,'No actionable lead')
            lead_id=choices[0]['id']
        lead=j.one('leads',lead_id)
        require(lead['state']=='ready','Lead already claimed or unavailable')
        lead.update(state='active',worker=identifier(worker))
        ticket=reserve(j,lead,obj,worker,tasks,proof)
        j.save('leads',lead)
        task=j.one('tasks',ticket)
    return dict(ticket=task['id'],lead=task['lead'],state=task['state'],task_rev=task['_rev'],
                cursor=task.get('cursor'),replay=not proof)


def complete(j,ticket,worker,obj,load):
    prior,proof=receipt(j.all('tasks'),'complete',ticket,worker,obj)
    if prior:
        return dict(prior['complete']['result'],replay=True)
    task=j.one('tasks',ticket)
    require(task['worker']==worker and task['state']=='open' and task['_rev']==obj['task_rev'],
            'Wrong owner, stale or closed task')
    rows=obj['observations']
    release=obj.get('release',True)
    require(isinstance(rows,list) and rows and type(release) is bool,'Supply observations and boolean release')
    require(set(obj)<={'request_id','task_rev','observations','release','records'},'Unknown completion field')
    if obj.get('records') is not None:
        if j.require_active(settling=True):
            # Settlement is limited to the evidence returned for this reservation.
            records=obj['records']
            require(isinstance(records,dict) and set(records)<={'sources','claims','relations'},
                    'After deadline only settle cited sources and their evidence')
            cited={sid for row in rows for sid in row.get('sources',[])}
            for kind,items in records.items():
                for item in items if isinstance(items,list) else [items]:
                    require(item['id'] in cited if kind=='sources' else
                            bool(item.get('sources')) and set(item['sources'])<=cited,
                            'Only records cited in the pending observations may be settled')
        load(j,obj['records'],True)
    rev=task['_rev']
    events=[]
    for i,row in enumerate(rows):
        require(isinstance(row,dict) and set(row)<={'outcome','result','through','sources'},'Unexpected observation fields')
        result=settle(j,ticket,dict(row,task_rev=rev),i==len(rows)-1,worker)
        rev=result['task_rev']
        events.append(result['event'])
    if release:
        lead=j.one('leads',task['lead'])
        lead.update(state='ready',worker='')
        j.save('leads',lead)
    task=j.one('tasks',ticket)
    answer=dict(events=events,state='closed',released=release,review=result['review'])
    task['complete']=dict(proof,result=answer)
    j.save('tasks',task)
    return dict(answer,replay=False)


def asset(j,ticket,worker,obj):
    """Only opaque keys, ticket IDs and source revisions are kept in the local cache."""
    task=j.one('tasks',ticket)
    require(task['worker']==worker and task['state']=='open','Need own open reservation')
    if set(obj)=={'abandon','claim'} and obj['abandon'] is True:
        key='asset:'+identifier(obj['claim'])
        entry=json.loads(j.meta(key) or '{}')
        require(entry.get('owner')==ticket,'No matching claim')
        j.db.execute('DELETE FROM meta WHERE key=?',(key,))
        return dict(status='abandoned')
    fields='archive collection edition item side permission version'
    required(obj,fields)
    require(obj['side'] in ('page','front','back') and set(obj)<=set(fields.split())|{'source_id','abandon'},
            'Unexpected asset fields or side')
    key='asset:'+fingerprint([obj[k] for k in fields.split()[:5]])
    scope=fingerprint([obj['permission'],obj['version']])
    entry=json.loads(j.meta(key) or '{}')
    owner=entry.get('owner')
    if obj.get('abandon') is True:
        require(owner==ticket and scope==entry['scope'] and 'source_id' not in obj,'No matching claim')
        j.db.execute('DELETE FROM meta WHERE key=?',(key,))
        return dict(status='abandoned')
    j.require_active()
    if owner and owner!=ticket:
        return dict(status='wait',ticket=owner)
    if owner:
        require(scope==entry['scope'],'Abandon previous claim before changing scope')
    if 'source_id' in obj:
        require(owner==ticket,'Claim the item first')
        row=j.one('sources',obj['source_id'])
        require(verified(j,row),'Register a verified local Research/ attachment first')
        j.meta(key,encode(dict(revision=row['_rev'],scope=scope,registered=stamp())))
        return dict(status='registered',source_id=row['id'])
    if entry.get('revision') and entry['scope']==scope:
        for row in j.all('sources'):
            if row['_rev']==entry['revision'] and verified(j,row):
                return dict(status='reuse',source_id=row['id'],registered=entry['registered'])
    if owner:
        return dict(status='pending',ticket=ticket)
    j.meta(key,encode(dict(owner=ticket,scope=scope)))
    return dict(status='fetch',ticket=ticket)


def verified(j,row):
    if row.get('review_needed') or not row.get('path') or not row.get('sha256'):
        return False
    path=safe(j.root,row['path'])
    return (j.root/'Research') in path.parents and path.is_file() and digest(path)==row['sha256']


def excerpt(value,size=180):
    return value if len(value)<=size else value[:size]+'…'


def resume(j,limit,queries):
    require(1<=limit<=50,'Limit must be 1–50')
    run=j.active()
    if run:
        run['focus_truncated']=len(run.get('focus',''))>300
        run['focus']=excerpt(run.get('focus',''),300)
    confirmed=j.confirmed()
    expired=bool(run.get('deadline') and dt.datetime.fromisoformat(run['deadline'])<=dt.datetime.now(dt.timezone.utc))
    leads=j.all('leads')
    # A pre-RC17 journal can have unresolved task flags on an otherwise clear lead.
    tasks=j.all('tasks')
    flagged=flagged_leads(tasks)
    review=[x['id'] for x in leads if needs_review(x) or x['id'] in flagged]
    ready=ranked(leads,flagged)
    assess=[x['id'] for x in leads if x['state'] in ('active','ready') and x.get('dry',0)>=3]
    pending=[]
    owners={}
    for k,v in j.db.execute("SELECT key,value FROM meta WHERE key LIKE 'asset:%'"):
        entry=json.loads(v)
        if 'owner' in entry:
            owners.setdefault(entry['owner'],[]).append(k[6:])
    for task in tasks:
        if task['state']!='open':
            continue
        info={k:task[k] for k in ('id','lead','worker','_rev','source','side','cursor','step','end') if k in task}
        info.update(claims=owners.get(task['id'],[])[:limit],claim_count=len(owners.get(task['id'],[])),reassess=task.get('checkpoints',0)>=3)
        if queries:
            info['query']=task['query']
        pending.append(info)
    recent=[]
    for (raw,) in j.db.execute("""SELECT body FROM versions WHERE kind='events' AND seq IN
            (SELECT max(seq) FROM versions WHERE kind='events' GROUP BY id) ORDER BY seq DESC LIMIT ?""",(limit,)):
        e=json.loads(raw)
        recent.append(dict(id=e['id'],lead=e['lead'],outcome=e['outcome'],result=excerpt(e['result']),
                           corrected=e.get('corrected'),review=e.get('review_needed',False)))
    active=[dict(id=x['id'],worker=x['worker']) for x in leads if x['state']=='active']
    intake=j.intake().read_text(encoding='utf8') if confirmed else ''
    questions=[r for r in j.all('notes') if r.get('kind')=='question' and r.get('state')!='resolved']
    return dict(phase=j.phase(),questions=[dict(id=r['id'],title=excerpt(r['title'])) for r in questions[:limit]],
                question_count=len(questions),confirmed=confirmed,session=run,expired=expired,can_research=bool(run and confirmed and not expired),
                intake=excerpt(intake,900),intake_truncated=len(intake)>900,
                states=Counter(x['state'] for x in leads),active=active[:limit],
                assess=assess[:limit],assess_count=len(assess),
                pending=pending[:limit],pending_count=len(pending),review=review[:limit],review_count=len(review),
                ready=len(ready),next=[dict(id=x['id'],title=excerpt(x['title']),next=excerpt(x['next']),
                dry=x.get('dry',0)) for x in ready[:limit]],recent=recent)
