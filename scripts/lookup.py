"""Bounded local retrieval. Supply literal names or terms through a file or stdin."""
import unicodedata
from store import require, safe, digest


def normalize(x):
    return ' '.join(unicodedata.normalize('NFC',x.casefold()).split())


def lookup(j,query):
    terms=query['terms']
    require(isinstance(terms,list) and 1<=len(terms)<=40 and
            all(isinstance(t,str) and normalize(t) for t in terms),'Supply 1–40 literal terms')
    terms=[normalize(t) for t in terms]
    cap=query.get('limit',8)
    require(type(cap) is int and 1<=cap<=50,'Limit must be 1–50')
    hits=[]
    count=0
    def scan(source,field,lines):
        nonlocal count
        for line_no,text in enumerate(lines,1):
            folded=normalize(text)
            pos=min((folded.find(term) for term in terms if term in folded),default=-1)
            if pos<0:
                continue
            count+=1
            if len(hits)<cap:
                hits.append(dict(source=source,field=field,line=line_no,excerpt=folded[max(0,pos-75):pos+140]))
    for row in j.all('sources'):
        if query.get('source') and row['id']!=query['source']:
            continue
        for key in ('title','locator','transcription','translation'):
            if isinstance(row.get(key),str):
                scan(row['id'],key,row[key].splitlines())
        if query.get('files') is True and row.get('path'):
            p=safe(j.root,row['path'])
            if p.suffix.casefold() in ('.txt','.tsv','.csv','.md'):
                require((j.root/'Research') in p.parents and digest(p)==row.get('sha256'),'Verify changed file')
                with p.open(encoding='utf-8-sig') as f:
                    scan(row['id'],'attachment',f)
    return dict(matches=count,truncated=count>cap,hits=hits,scope='Normalized text excerpts only. Verify originals.')
