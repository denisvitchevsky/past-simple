"""Local transactional state. All changing operations serialize with BEGIN IMMEDIATE."""
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import uuid

VERSION = 2
KINDS = "people sources claims relations archives leads hypotheses notes tasks events".split()
SCHEMA = [
    "CREATE TABLE items (kind TEXT, id TEXT, body TEXT NOT NULL, PRIMARY KEY(kind,id))",
    "CREATE TABLE versions (seq INTEGER PRIMARY KEY, stamp TEXT, kind TEXT, id TEXT, body TEXT)",
    "CREATE TABLE runs (id INTEGER PRIMARY KEY, started TEXT, ended TEXT, settings TEXT)",
    "CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
    "CREATE INDEX versions_by_item ON versions(kind,id,seq)"
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def uid():
    return uuid.uuid4().hex


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def identifier(s):
    require(isinstance(s, str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,120}', s), "Invalid ID")
    return s


def safe(root, path):
    root = Path(root).absolute()
    target = Path(os.path.abspath(root / path))
    require(target != root and root in target.parents and not root.is_symlink(), "Use a path inside the project")
    for item in (target, *target.parents):
        if item == root:
            break
        require(not item.is_symlink() and not getattr(item, 'is_junction', lambda: False)(), "Unsafe linked path")
    require(root.resolve() in target.resolve().parents, "Path escapes project")
    return target


def atomic(path, content, *, newline=None):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", newline=newline, delete=False) as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def references(kind, row):
    """Typed links shared by validation, review propagation and redaction."""
    refs = set()
    for key, target in (('person','people'), ('a','people'), ('b','people'),
                        ('merged_into','people'), ('family_relation','relations'),
                        ('lead','leads'), ('ticket','tasks'), ('source','archives')):
        if row.get(key):
            refs.add((target,identifier(row[key])))
    if kind=='leads' and row.get('assessment'):
        for field in ('sources','archives'):
            refs.update((field,identifier(i)) for i in row['assessment'].get(field,[]))
    if kind=='sources':
        refs.update(('people',identifier(i)) for i in row.get('subjects',[]))
    if kind=='sources' and row.get('origin'):
        refs.add(('sources',identifier(row['origin'])))
    for field, target in (('sources','sources'),('family_pair','people'),('conflicting_events','events')):
        refs.update((target,identifier(i)) for i in row.get(field,[]))
    for ref in row.get('depends',[]):
        k,_,i=ref.partition(':')
        require(k in KINDS,'Invalid dependency type')
        refs.add((k,identifier(i)))
    return refs


def validate_links(db):
    rows={(k,i):json.loads(b) for k,i,b in db.execute('SELECT kind,id,body FROM items')}
    for (k,i),o in rows.items():
        for key in references(k,o):
            require(key in rows, f'Broken {k}:{i} link to {key[0]}:{key[1]}. Repair before transfer.')
        if k in ('claims','relations'):
            require(o.get('sources'),f'Missing citations for {k}:{i}')
        if k=='people' and o.get('merged_into'):
            require(not rows['people',o['merged_into']].get('merged_into'),'Invalid identity grouping')
        if k=='relations':
            a,b=(rows['people',o[f]] for f in ('a','b'))
            require(o.get('status')=='excluded' or a.get('merged_into',a['id'])!=b.get('merged_into',b['id']),
                    'Self-relationship after grouping')
        if k=='claims' and o.get('family_relation'):
            rel=rows['relations',o['family_relation']]
            pair=[rel['a'],rel['b']]
            require(rel['kind']=='partner' and o['person'] in pair and o.get('family_pair',pair)==pair,
                    'Inconsistent partner link in claim '+i)


def validate_db(db, expected=VERSION, *, links=True):
    require(db.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Database integrity check failed")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    require(version == expected, "Unsupported schema. Preserve this file and use the matching release.")
    definitions = {x[0] for x in db.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL")}
    require(definitions == set(SCHEMA if expected==2 else SCHEMA[:-1]), "Unexpected database structure")
    if links:
        validate_links(db)
        latest = {(k,i): b for k,i,b in db.execute(
            'SELECT kind,id,body FROM versions WHERE seq IN (SELECT MAX(seq) FROM versions GROUP BY kind,id)')}
        for k,i,b in db.execute('SELECT kind,id,body FROM items'):
            require(latest.pop((k,i),None)==b, f'Invalid revision history for {k}:{i}')
        require(not latest, 'History has no corresponding current record. Recover a consistent backup.')
    for k, i, body in db.execute("SELECT kind,id,body FROM items"):
        require(k in KINDS and json.loads(body)['id'] == identifier(i), "Invalid item in journal")


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=25)
    db.execute('PRAGMA trusted_schema=OFF')
    db.execute('PRAGMA secure_delete=ON')
    db.execute('PRAGMA synchronous=FULL')
    return db


def init(root):
    root.mkdir(exist_ok=True, mode=0o700)
    ignore = safe(root, '.gitignore')
    prior=ignore.read_text(encoding='utf8') if ignore.exists() else ''
    if not prior.strip().endswith('*') or prior.strip().splitlines()[-1]!='*':
        atomic(ignore,prior.rstrip()+'\n*\n')
    for folder in ('Research', 'snapshots'):
        safe(root, folder).mkdir(exist_ok=True)
    path = safe(root, 'research.sqlite3')
    marker = safe(root,'.project-id')
    for suffix in ('-shm','-wal','-journal'):
        safe(root,path.name+suffix)
    if not path.exists() or not path.stat().st_size:
        allowed = {'Research','INTAKE.md','snapshots','.gitignore','.work.lock','research.sqlite3'}
        require(all(p.name in allowed or re.fullmatch(r'init-[a-f0-9]{32}.tmp',p.name) for p in root.iterdir())
                and not any((root/'snapshots').iterdir()), 'Existing data without database. Recover a verified backup.')
        if path.exists():
            require(not marker.exists(),'Empty established database. Recover a verified snapshot.')
            path.unlink()
        tmp=safe(root,'init-'+uid()+'.tmp')
        try:
            with contextlib.closing(connect(tmp)) as db:
                db.execute("BEGIN IMMEDIATE")
                for statement in SCHEMA:
                    db.execute(statement)
                db.execute(f"PRAGMA user_version={VERSION}")
                db.execute("INSERT INTO meta VALUES ('project',?)", (uid(),))
                db.commit()
            try:
                os.link(tmp,path)
            except FileExistsError:
                pass
        finally:
            tmp.unlink(missing_ok=True)
    with contextlib.closing(connect(path)) as db:
        validate_db(db)
        identity=db.execute("SELECT value FROM meta WHERE key='project'").fetchone()[0]
        if not marker.exists():
            atomic(marker,identity)
        require(marker.read_text(encoding='utf8')==identity,'Project identity mismatch')


class Journal:
    def __init__(self, root):
        self.root = root
        self.path = safe(root, 'research.sqlite3')
        require(self.path.is_file(), 'Journal unavailable. Run preflight or recover a verified snapshot.')
        for suffix in ('-wal', '-shm', '-journal'):
            safe(root, self.path.name + suffix)
        self.identity=self.path.stat()
        self.db = connect(self.path)
        validate_db(self.db,links=False)
        require(safe(root,'.project-id').read_text(encoding='utf8')==self.meta('project'), 'Wrong family project')

    @contextlib.contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            require(os.path.samestat(self.identity,self.path.stat()),'Project was restored. Reopen the journal.')
            yield
            require(os.path.samestat(self.identity,self.path.stat()),'Project changed during transaction. Retry.')
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def meta(self, key, value=None):
        if value is not None:
            self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (key, value))
        row = self.db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row[0] if row else ''

    def one(self, kind, i, optional=False):
        row = self.db.execute("SELECT body FROM items WHERE kind=? AND id=?", (kind, identifier(i))).fetchone()
        require(row or optional, f"Unknown {kind} ID {i}")
        return json.loads(row[0]) if row else None

    def all(self, kind):
        return [json.loads(x[0]) for x in self.db.execute("SELECT body FROM items WHERE kind=? ORDER BY rowid", (kind,))]

    def data(self):
        return {k:self.all(k) for k in KINDS}

    def save(self, kind, obj):
        require(kind in KINDS, 'Unknown type')
        i = identifier(obj['id'])
        obj['_rev']=uid()
        body = encode(obj)
        self.db.execute("INSERT INTO items VALUES (?,?,?) ON CONFLICT(kind,id) DO UPDATE SET body=excluded.body", (kind,i,body))
        self.db.execute("INSERT INTO versions(stamp,kind,id,body) VALUES (?,?,?,?)", (stamp(),kind,i,body))

    def active(self):
        row = self.db.execute('SELECT id,settings FROM runs WHERE ended IS NULL').fetchone()
        return dict(json.loads(row[1]), id=row[0]) if row else {}

    def intake(self):
        return safe(self.root, 'INTAKE.md')

    def confirmed(self):
        path = self.intake()
        return path.is_file() and self.meta('confirmed') == digest(path)

    def phase(self):
        if not self.confirmed():
            return 'interview'
        if self.active():
            return 'research'
        return 'closed' if self.db.execute('SELECT 1 FROM runs LIMIT 1').fetchone() else 'awaiting_launch'

    def require_active(self, *, settling=False):
        require(self.confirmed(), 'Confirm the current intake before new research.')
        run = self.active()
        require(run, 'Start a session first.')
        expired=bool(run.get('deadline') and dt.datetime.fromisoformat(run['deadline']) <= dt.datetime.now(dt.timezone.utc))
        require(settling or not expired, 'Deadline passed. Settle and finish.')
        return expired

    def snapshot(self, *, automatic=False):
        require(not self.db.in_transaction, 'Snapshot requires committed data')
        name=stamp()[:19].replace(':','-')+'-'+uid()+'.sqlite3'
        path=safe(self.root,'snapshots/'+name)
        path.parent.mkdir(exist_ok=True)
        with contextlib.closing(connect(path)) as copy:
            self.db.backup(copy)
            validate_db(copy)
        if automatic:
            # Serialize publication. A partial copy can never displace a verified one.
            with self.transaction():
                prefix='auto-'+identifier(self.meta('project'))+'-'
                pattern=re.compile(re.escape(prefix)+r'([0-9]{12})-[a-f0-9]{32}[.]sqlite3')
                previous=sorted(p for p in path.parent.iterdir()
                                if pattern.fullmatch(p.name) and not p.is_symlink() and p.is_file())
                seq=int(pattern.fullmatch(previous[-1].name)[1])+1 if previous else 1
                target=safe(self.root,path.with_name(f'{prefix}{seq:012d}-{uid()}.sqlite3'))
                path.rename(target)
                path=target
                for old in previous[:-9]:
                    safe(self.root,old).unlink(missing_ok=True)
        return path


def recover(root, src):
    require(src.is_file() and not src.is_symlink(), "Snapshot missing")
    dst = safe(root, 'research.sqlite3')
    require(src.resolve() != dst.resolve(), 'Choose a snapshot')
    for suffix in ('-wal','-shm','-journal'):
        require(not safe(root, dst.name+suffix).exists(), "Database has pending files. Close all sessions and restore to a fresh project.")
    tmp = safe(root, uid()+'.tmp')
    try:
        _recover_file(root,src,dst,tmp)
    finally:
        tmp.unlink(missing_ok=True)


def _recover_file(root,src,dst,tmp):
    with contextlib.closing(sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        validate_db(db)
        require(safe(root,'.project-id').is_file(),'Missing project identity. Use restore with a verified full ZIP in a fresh directory.')
        marker=safe(root,'.project-id').read_text(encoding='utf8')
        require(marker and db.execute("SELECT value FROM meta WHERE key='project'").fetchone()[0]==marker,
                'Snapshot belongs to a different family')
        with contextlib.closing(connect(tmp)) as out:
            db.backup(out)
            validate_db(out)
    if not dst.exists():
        os.replace(tmp,dst)
        return
    # Keep a rollback copy and exclude active writers during replacement.
    # On Windows a held database handle prevents replacement, so close it
    # after the exclusive check. All platforms still require quiescent workers.
    import shutil
    lock=sqlite3.connect(dst,timeout=0,isolation_level=None)
    try:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.DatabaseError as exc:
            # A destroyed header cannot acquire a SQLite transaction. Never
            # interpret a lock error or other I/O failure as a bad header.
            if str(exc)!='file is not a database':
                raise
        shutil.copyfile(dst,safe(root,'before-recovery-'+uid()+'.sqlite3'))
        if os.name=='nt':
            lock.close()
        os.replace(tmp,dst)
    finally:
        lock.close()


def migrate(root):
    """Only support the known pre-release SQLite schema. Never reinterpret legacy JSON."""
    path=safe(root,'research.sqlite3')
    require(path.is_file(),'No project database')
    for suffix in ('-wal','-shm','-journal'):
        safe(root,path.name+suffix)
    with contextlib.closing(connect(path)) as db:
        version=db.execute('PRAGMA user_version').fetchone()[0]
        require(version in (1,VERSION),'Unsupported schema. Use a matching release.')
        validate_db(db,version)
        if version==VERSION:
            return 'Schema 2 is current'
        project=db.execute("SELECT value FROM meta WHERE key='project'").fetchone()[0]
        marker=safe(root,'.project-id')
        require(not marker.exists() or marker.read_text(encoding='utf8')==project,'Different project identity')
        require(not db.execute('SELECT 1 FROM runs WHERE ended IS NULL').fetchone(), 'Finish research before migration')
        backup=safe(root,'snapshots/schema1-'+uid()+'.sqlite3')
        with contextlib.closing(connect(backup)) as copy:
            db.backup(copy)
            validate_db(copy,1)
        db.execute('BEGIN EXCLUSIVE')
        try:
            validate_db(db,1)
            db.execute(SCHEMA[-1])
            db.execute('PRAGMA user_version=2')
            validate_db(db)
            db.commit()
        except BaseException:
            db.rollback()
            raise
        atomic(marker,project)
        return 'Upgraded to schema 2. Keep the previous release for '+str(backup)
