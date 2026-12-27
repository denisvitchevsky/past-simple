"""Small independent, synthetic cases. Never open an existing family journal."""
import concurrent.futures
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

BIN=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(BIN))
from store import Journal
from research import audit


class Case(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='offline family ')
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name).resolve()
        self.root=self.base/'genealogy-journal'
        self.call('preflight','--install')
        (self.root/'INTAKE.md').write_text('Approved synthetic private scope',encoding='utf8')

    def call(self,*args,obj=None,ok=True):
        pre=args[0]=='preflight'
        result=subprocess.run([sys.executable,str(BIN/('preflight.py' if pre else 'work.py')),*args[int(pre):]],
             cwd=self.base,input=json.dumps(obj) if obj is not None else '',capture_output=True,encoding='utf8',
             env=dict(os.environ,HOME=str(self.base/'home'),CODEX_HOME=str(self.base/'.codex'),PYTHONIOENCODING='ascii'))
        self.assertEqual(result.returncode==0,ok,(args,result.stderr,result.stdout))
        self.assertNotIn('Traceback',result.stderr)
        return result.stdout.strip()

    def start(self):
        self.call('confirm')
        self.call('start','--user-ready')

    def seed(self):
        self.start()
        self.call('load','-',obj=dict(
            leads=[dict(id=i,title='Question',next='Read image',person='P') for i in ('A','B')],
            people=[dict(id='P',name='טסט'),dict(id='Q',name='Anonymous')],
            archives=[dict(id=i,title='Test') for i in ('Vol','vol')],
            sources=[dict(id='S',title='Register',kind='original',locator='folio 1')]))

    def pivot(self, label='Check a different register'):
        lead=json.loads(self.call('get','leads','A'))
        return self.call('assess','A','-',obj=dict(_rev=lead['_rev'],scope='strategy',
            strategy='Surname index',reason='The index omits spouses',next=label,
            reopen_when='The missing index supplement becomes available'))

    def test_resume(self):
        self.call('start','--user-ready',ok=False)
        self.start()
        self.assertIn('RESUME',self.call('preflight','--install'))
        self.call('start','--user-ready',ok=False)
        self.call('finish')
        self.call('start','--user-ready','--deadline','2000-01-01T01:00:00Z',ok=False)
        (self.root/'INTAKE.md').unlink()
        self.call('preflight','--install',ok=False)
        self.call('start','--user-ready',ok=False)

    def test_coverage(self):
        self.seed()
        q=dict(query='search',source='Vol',start=1,end=5,step=2)
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=q)
        self.call('finish',ok=False)
        self.call('record',t,'-',obj=dict(through=3,result='seen',outcome='evidence'),ok=False)
        r=json.loads(self.call('progress',t,'-',obj=dict(through=1,result='seen',outcome='no-match')))
        self.assertEqual(r['first_remaining'],3)
        self.call('correct',r['event'],'-',obj=dict(_rev=r['_rev'],outcome='unreadable',result='faded',change_reason='image review'))
        self.assertEqual(json.loads(self.call('status'))['pending'][0]['cursor'],3)
        self.call('record',t,'-',obj=dict(task_rev=r['task_rev'],through=5,result='seen',outcome='candidate',sources=['S']))
        self.assertEqual(json.loads(self.call('coverage','A','Vol')),{'1':'unreadable','3':'candidate','5':'candidate'})
        for args in [('B','Vol'),('A','vol'),('A','Vol','--side','back')]:
            self.assertEqual(self.call('coverage',*args),'{}')
        self.call('claim','B')
        self.call('reserve','B','-',obj=q)
        self.call('reserve','A','-',obj=q,ok=False)

    def test_dry(self):
        self.seed()
        self.call('claim','A')
        for i in range(3):
            t=self.call('reserve','A','-',obj=dict(query=str(i)))
            self.call('record',t,'-',obj=dict(outcome='no-match',result='range empty'))
        self.call('reserve','A','-',obj=dict(query='new'),ok=False)
        self.call('review','A','-',obj='Try a different jurisdiction',ok=False)
        self.pivot()
        self.call('reserve','A','-',obj=dict(query='new'))

    def test_concurrent(self):
        self.seed()
        def attempt(i):
            return subprocess.run([sys.executable,str(BIN/'work.py'),'claim','A','--worker','w'+str(i)],
                                  cwd=self.base,capture_output=True).returncode
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            self.assertEqual(sorted(pool.map(attempt,range(3))),[0,1,1])

    def test_history_merge(self):
        self.seed()
        self.call('put','relations','-',obj=dict(id='R',a='P',b='Q',kind='parent',status='possible',reasoning='test'),ok=False)
        self.call('put','leads','-',obj=dict(id='A',_rev=json.loads(self.call('get','leads','A'))['_rev'],title='test',next='verify',state='resolved',sources=['S'],reason='done',person='P'))
        self.call('put','people','-',obj=dict(id='P',_rev=json.loads(self.call('get','people','P'))['_rev'],name='טסט',aliases=['別名'],change_reason='cross-reference'))
        self.assertEqual(json.loads(self.call('get','leads','A'))['state'],'ready')
        self.assertEqual(len(json.loads(self.call('history','people','P'))),2)
        self.call('merge','Q','P')
        self.call('merge','P','Q',ok=False)
        self.call('split','Q')
        self.assertNotIn('merged_into',json.loads(self.call('get','people','Q')))

    def test_rollback_recovery(self):
        self.seed()
        self.call('put','notes','-',obj=[dict(id='N',title='第一',text='text'),dict(id='bad')],ok=False)
        self.assertEqual(self.call('get','notes'),'[]')
        snap=self.call('snapshot')
        (self.root/'research.sqlite3').write_bytes(b'damaged')
        self.call('check',ok=False)
        self.call('recover',snap)
        self.assertIn('טסט',self.call('get','people'))
        self.assertTrue(list(self.root.glob('before-recovery*')))

    def test_public_and_redact(self):
        self.seed()
        self.call('put','people','-',obj=dict(id='P',_rev=json.loads(self.call('get','people','P'))['_rev'],name='טסט',public=True,living=False,change_reason='approved'))
        self.call('html','--public')
        page=self.root/'sharing-candidate.html'
        self.assertNotIn('Anonymous',page.read_text(encoding='utf8').split('id="family-data"')[1].split('</script>')[0])
        self.call('share-check',str(page))
        page.write_text('tampered',encoding='utf8')
        self.call('share-check',str(page),ok=False)
        self.call('finish')
        self.call('redact','people','Q')
        self.call('redact','people','Q','--confirm')
        self.assertEqual(self.call('history','people','Q'),'[]')
        self.assertFalse(page.exists())

    def test_links(self):
        try:
            (self.root/'QUEUE.json').symlink_to(self.base/'unmanaged')
        except OSError:
            self.skipTest('No symlink privileges')
        self.call('refresh')
        self.assertFalse((self.base/'unmanaged').exists())

    def test_audit(self):
        out=audit(dict(people=[dict(id='P',name='A',birth='1890'),dict(id='Q',name='A',birth='1889')],
            claims=[],relations=[dict(id=i,a=i,b=k,kind='parent',status='possible',sources=['S']) for i,k in [('P','Q'),('Q','P')]],
            sources=[dict(id='S')],archives=[]))
        self.assertTrue(any('cycle' in v for v in out))
        self.assertTrue(any('age' in v for v in out))

    def test_revision_and_intake_affect_consent(self):
        self.seed()
        original=json.loads(self.call('get','people','P'))
        old=dict(original,living=False,public=True,change_reason='confirmed')
        self.call('put','people','-',obj=old)
        self.call('html','--public')
        self.call('put','people','-',obj=dict(old,change_reason='stale'),ok=False)
        (self.root/'INTAKE.md').write_text('updated permissions')
        self.call('share-check','genealogy-journal/sharing-candidate.html',ok=False)
        self.call('confirm',ok=False)
        self.call('confirm','--user-ready')
        self.call('html','--public',ok=False)

    def test_question_ownership_and_cascade(self):
        self.seed()
        self.call('claim','A','--worker','w1')
        self.call('review','A','-',obj='new',ok=False)
        self.call('reopen','A',ok=False)
        t=self.call('reserve','A','-','--worker','w1',obj=dict(query='old'))
        event=json.loads(self.call('record',t,'-','--worker','w1',obj=dict(outcome='no-match',result='done')))['event']
        self.call('release','A','--worker','w1')
        old=json.loads(self.call('get','leads','A'))
        self.call('put','leads','-',obj=dict(old,person='Q'),ok=False)
        self.call('finish')
        self.call('redact','leads','A','--confirm',ok=False)
        self.assertIn(t,self.call('redact','leads','A'))
        self.call('redact','leads','A','--confirm')
        self.assertEqual('[]',self.call('history','events',event))
        self.assertEqual('[]',self.call('get','tasks'))

    def test_identity_and_invalidation(self):
        self.seed()
        self.call('put','relations','-',obj=dict(id='R',a='P',b='Q',kind='parent',status='established',
            sources=['S'],reasoning='original inspected'))
        self.call('merge','P','Q',ok=False)
        src=json.loads(self.call('get','sources','S'))
        self.call('put','sources','-',obj=dict(src,locator='new reading',change_reason='correction'))
        self.assertTrue(json.loads(self.call('get','relations','R'))['review_needed'])

    def test_recovery_project(self):
        snap=self.call('snapshot')
        with sqlite3.connect(snap) as db:
            db.execute("UPDATE meta SET value='other' WHERE key='project'")
        db.close()
        self.call('recover',snap,ok=False)
        self.call('check')

    def test_migration(self):
        with sqlite3.connect(self.root/'research.sqlite3') as db:
            db.execute('DROP INDEX versions_by_item')
            db.execute('PRAGMA user_version=1')
        db.close()
        self.assertIn('Upgraded',self.call('migrate'))
        self.assertIn('current',self.call('migrate'))
        self.call('check')

    def test_lookup_and_digest(self):
        self.seed()
        f=self.root/'Research/record.txt'
        f.write_text('NORTH\nNoRTH\nSouth',encoding='utf8')
        self.call('put','sources','-',obj=dict(id='F',title='doc',kind='original',locator='p.1',path='Research/record.txt'))
        hits=json.loads(self.call('lookup','-',obj=dict(terms=['north'],files=True,limit=1)))
        self.assertEqual(hits['matches'],2)
        self.assertTrue(hits['truncated'])
        self.assertEqual(hits['hits'][0]['line'],1)
        f.write_text('changed')
        old=json.loads(self.call('get','sources','F'))
        self.call('put','sources','-',obj=dict(old,title='revised',change_reason='test'),ok=False)
        self.call('check',ok=False)

    def test_unicode_guard(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='X',name='José',living=True),
            dict(id='Y',name='Related to Jose\u0301',living=False,public=True)])
        self.call('html','--public',ok=False)

    def test_claim_chronology(self):
        self.seed()
        for n,(kind,date) in enumerate([('birth','1900'),('death','1850')]):
            self.call('put','claims','-',obj=dict(id='C'+str(n),text='registered',person='P',
                  status='documented',sources=['S'],date=date,kind=kind))
        self.assertIn('death precedes birth',self.call('audit'))

    def test_interrupted_setup(self):
        child=self.base/'new'
        root=child/'genealogy-journal'
        root.mkdir(parents=True)
        (root/'research.sqlite3').touch()
        subprocess.run([sys.executable,str(BIN/'preflight.py'),'--install'],cwd=child,check=True,capture_output=True)
        self.assertTrue((root/'INTAKE.md').exists())
