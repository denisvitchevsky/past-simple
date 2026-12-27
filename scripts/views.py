"""Build or verify a local HTML edition using persisted display preferences."""
import json

from research import flagged_leads, needs_review, projection, propagate_review, ranked
from sharing import prepare_sharing, public_page, verify_candidate
from store import atomic, encode, identifier, require, safe, validate_links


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


def html(j,a,*,candidate=None):
    import render
    validate_links(j.db)
    data=j.data()
    propagate_review(data)
    if a.cmd=='share-check' or a.public:
        prepare_sharing(j,data)
    if a.cmd=='share-check':
        return verify_candidate(data,candidate)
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
