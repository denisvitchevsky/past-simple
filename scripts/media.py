"""Project-local media metadata. Never called for a public edition."""
import json
from pathlib import Path
import re
from store import safe, require, digest

IMAGES={'.jpeg','.jpg','.webp','.png','.gif','.avif'}
FIELDS='archive document_type date place gallery examined subjects pdf_pages'.split()


def validate(row):
    for key in FIELDS[:4]:
        require(key not in row or isinstance(row[key],str),'Expected text for '+key)
    for key in ('gallery','examined'):
        require(key not in row or type(row[key]) is bool,'Expected boolean for '+key)
    nums=row.get('pdf_pages',[])
    require(isinstance(nums,list) and all(type(n) is int and 1<=n<=1000000 for n in nums),'Invalid PDF page')
    ids=row.get('subjects',[])
    require(isinstance(ids,list) and all(isinstance(i,str) for i in ids),'Use person IDs in subjects')


def register(j,row):
    from managed_files import canonical_attachment
    validate(row)
    for i in row.get('subjects',[]):
        j.one('people',i)
    pages=row.get('attachments',[])
    require(isinstance(pages,list),'Use a list of attachments')
    for item in pages:
        require(isinstance(item,dict) and isinstance(item.get('caption',''),str),'Invalid attachment')
        path=canonical_attachment(j.root,item['path'])
        require(Path(path).suffix.lower() in IMAGES|{'.pdf'},'Use images or PDFs for additional pages')
        value=digest(safe(j.root,path))
        require(item.get('sha256',value)==value,'Changed page. Verify the original before replacing it.')
        item.update(path=path,sha256=value)


def enrich(root,data):
    # Optional catalog overrides contain display metadata only, never paths or links.
    path=safe(root,'Research/gallery.json')
    catalog=json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
    require(isinstance(catalog,dict),'Expected source IDs in gallery.json')
    people={p['id']:p.get('merged_into',p['id']) for p in data['people']}
    sources={s['id']:s for s in data['sources']}
    for s in data['sources']:
        legacy=s.get('legacy') or {}
        overrides=catalog.get(s['id'],{})
        require(isinstance(overrides,dict) and set(overrides)<=set(FIELDS),'Unexpected gallery metadata')
        validate(overrides)
        s.update(overrides)
        s['subjects']=[people[i] for i in s.get('subjects',[]) if i in people]
        if isinstance(legacy,dict):
            if isinstance(legacy.get('type'),str):
                s.setdefault('document_type',legacy['type'])
            if isinstance(legacy.get('note'),str):
                s.setdefault('reading',legacy['note'])
        if re.search(r'inventor|archiv(?:al|e) guide|search results?|unlinked record|instructions|catalogue|file guide|coverage of|film titles|register search|administrative',s.get('document_type','')+' '+s.get('kind',''),re.I):
            s.setdefault('gallery',False)
        # Exclude unsafe secondary paths from older imported records as well.
        for a in s.get('attachments',[]):
            safe(root,a['path'])

        if s.get('pdf_pages'):
            volume=s if s.get('path','').lower().endswith('.pdf') else sources.get(s.get('origin'),{})
            key=volume.get('sha256','')
            if re.fullmatch('[0-9a-f]{64}',key) and volume.get('path','').lower().endswith('.pdf'):
                s['volume']=volume['path']
                for number in s['pdf_pages']:
                    preview=f'Research/Previews/{key}-{number}.jpg'
                    if safe(root,preview).is_file():
                        s.setdefault('attachments',[]).append(dict(path=preview,page=number))
                if not s.get('path') and not s.get('attachments'):
                    s['path']=volume['path']


def preserve(j,base,obj,load):
    """Store a permitted staged original under its digest. Keep acquisition and attribution distinct."""
    import shutil
    from research import required
    required(obj,'file permission')
    source=obj['source']
    required(source,'id title kind locator accessed')
    require(not set(source)&{'path','sha256','public','photo','attachments'},'Supply new source metadata only')
    require(not j.one('sources',source['id'],True),'Source already registered. Inspect the existing record.')
    path=safe(base,obj['file'])
    require(path.is_file() and path.stat().st_nlink==1 and j.root not in path.parents,
            'Stage a regular file outside the journal in the private project')
    with path.open('rb') as f:
        head=f.read(16)
    formats={b'%PDF-':'.pdf',b'\xff\xd8\xff':'.jpg',b'\x89PNG\r\n\x1a\n':'.png',b'GIF87a':'.gif',b'GIF89a':'.gif'}
    ext=next((suffix for prefix,suffix in formats.items() if head.startswith(prefix)),None)
    if head.startswith(b'RIFF') and head[8:12]==b'WEBP':
        ext='.webp'
    require(ext,'Expected an original PDF, JPEG, PNG, GIF or WebP')
    value=digest(path)
    dest=safe(j.root,'Research/Originals/'+value+ext)
    candidates=[] if dest.exists() else j.all('sources')
    for row in candidates:
        for item in [row,*row.get('attachments',[])]:
            if item.get('sha256')==value and item.get('path'):
                existing=safe(j.root,item['path'])
                if existing.suffix.lower() in IMAGES|{'.pdf'} and existing.is_file() and digest(existing)==value:
                    dest=existing
                    break
        else:
            continue
        break
    reused=dest.exists()
    dest.parent.mkdir(mode=0o700,exist_ok=True)
    created=False
    try:
        if not reused:
            with path.open('rb') as f,dest.open('xb') as out:
                created=True
                shutil.copyfileobj(f,out)
        # load verifies the final file against this staged digest before registration.
        source.update(path=dest.relative_to(j.root).as_posix(),sha256=value,permission=obj['permission'])
        load(j,dict(sources=[source]),True)
    except BaseException:
        if created:
            dest.unlink()
        raise
    return dict(source_id=source['id'],path=source['path'],sha256=value,reused=reused)
