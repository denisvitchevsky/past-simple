"""Synthetic sessions checks through the journal CLI."""
import concurrent.futures
import contextlib
import json
import sqlite3
import subprocess
import sys

from project_case import BIN, ProjectCase


class Sessions(ProjectCase):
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

    def test_blocker(self):
        self.seed()
        self.edit('leads','A','waiting',state='blocked',dependency='external permission')
        self.edit('leads','B','complete',state='resolved',sources=['S'],reason='done')
        self.call('put','claims','-',obj=dict(id='C',person='P',text='occupation',status='documented',sources=['S']))
        self.assertEqual(self.get('leads','A')['state'],'blocked')
        self.assertEqual(self.get('leads','B')['state'],'resolved')
        self.edit('people','P','alias',aliases=['Alias'])
        self.assertEqual(self.get('leads','A')['state'],'blocked')

    def test_correction_conflict(self):
        self.seed()
        self.call('claim','A')
        for n in range(3):
            t=self.call('reserve','A','-',obj=dict(query=str(n)))
            o=dict(outcome='candidate' if n==2 else 'no-match',result='seen',sources=['S'])
            e=json.loads(self.call('record',t,'-',obj=o))['event']
        change=dict(_rev=self.get('events',e)['_rev'],change_reason='new reading',outcome='no-match',result='incorrect')
        def correct(n):
            return subprocess.run([sys.executable,str(BIN/'work.py'),'correct',e,'-'],cwd=self.base,
                capture_output=True,input=json.dumps(dict(change,result=str(n))),text=True).returncode
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(correct,range(2))),[0,1])
        self.assertEqual(self.get('leads','A')['dry'],3)
        self.call('reserve','A','-',obj=dict(query='fourth'),ok=False)

    def test_workers_repeat(self):
        self.seed()
        self.call('claim','A','--worker','w')
        t=self.call('reserve','A','-','--worker','w',obj=dict(query='one'))
        obj=dict(outcome='no-match',result='done')
        self.call('record',t,'-',obj=obj,ok=False)
        self.call('record',t,'-','--worker','w',obj=obj)
        self.call('reserve','A','-','--worker','w',obj=dict(query='one',repeat=None),ok=False)

    def test_review_boundary(self):
        self.seed()
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=dict(query='search'))
        e=json.loads(self.call('record',t,'-',obj=dict(outcome='other',result='done')))
        self.pivot()
        self.call('correct',e['event'],'-',obj=dict(_rev=e['_rev'],outcome='no-match',result='done',change_reason='new reading'))
        self.assertEqual(self.get('leads','A')['dry'],0)

    def test_intermediate_observation(self):
        self.seed()
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=dict(query='test'))
        e=json.loads(self.call('record',t,'-',obj=dict(outcome='evidence',result='observed',sources=['S'])))
        self.call('put','sources','-',obj=dict(id='D',kind='index',title='index',locator='10',depends=[e['dependency']]))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='birth',status='documented',sources=['D'],public=True))
        self.edit('sources','S','new reading',title='updated source')
        self.assertTrue(self.get('claims','C')['review_needed'])
        self.assertFalse(self.get('claims','C')['public'])

    def test_concurrent_checkpoint(self):
        self.seed()
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=dict(query='test'))
        o=dict(outcome='no-match',result='seen')
        def checkpoint(n):
            return subprocess.run([sys.executable,str(BIN/'work.py'),'progress',t,'-'],cwd=self.base,
                capture_output=True,input=json.dumps(o),text=True).returncode
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(checkpoint,range(2))),[0,1])
        rev=self.get('tasks',t)['_rev']
        self.call('record',t,'-',obj=dict(o,task_rev=rev),ok=False)
        self.call('record',t,'-',obj=dict(o,task_rev=rev,result='another batch'))
        self.assertEqual(self.get('leads','A')['dry'],1)

    def test_task_reads(self):
        from unittest.mock import patch
        from store import Journal
        from work import refresh
        from workflow import begin
        self.seed()
        j=Journal(self.root)
        with contextlib.closing(j.db), patch.object(j,'all',wraps=j.all) as reads:
            with j.transaction():
                begin(j,'@next','main',dict(request_id='one',query='test'))
            refresh(j)
            self.assertEqual(sum(c.args==('tasks',) for c in reads.call_args_list),2)
            self.assertEqual(sum(c.args==('leads',) for c in reads.call_args_list),2)

    def test_closed_edits_do_not_launch(self):
        self.call('confirm')
        self.call('put','people','-',obj=dict(id='P',name='Example'),ok=False)
        self.call('start','--user-ready')
        self.call('finish')
        self.call('load','-',obj=dict(people=[dict(id='P',name='Example')]))
        self.call('put','people','-',obj=dict(self.get('people','P'),birth='1902',change_reason='memory'))
        self.assertEqual(json.loads(self.call('resume'))['phase'],'closed')
        from history import annotate
        from store import Journal
        journal=Journal(self.root)
        with contextlib.closing(journal.db):
            data=journal.data()
            annotate(journal,data)
            self.assertNotIn('session',data['people'][0]['history']['added'])
        self.call('begin','@next','-',obj=dict(request_id='new',query='lookup'),ok=False)
        self.call('start',ok=False)
        (self.root/'INTAKE.md').write_text('changed')
        self.call('put','people','-',obj=dict(id='Q',name='Other'),ok=False)

    def test_deadline_settlement_only(self):
        t=self.reserve()
        with contextlib.closing(sqlite3.connect(self.root/'research.sqlite3')) as db, db:
            settings=json.loads(db.execute('select settings from runs').fetchone()[0])
            settings['deadline']='2000-01-01T00:00:00+00:00'
            db.execute('update runs set settings=?',(json.dumps(settings),))
        self.call('begin','B','-',obj=dict(request_id='next',query='more'),ok=False)
        self.call('put','people','-',obj=dict(id='Z',name='Other'),ok=False)
        body=dict(request_id='settle',task_rev=t['task_rev'],
                  observations=[dict(outcome='evidence',result='entry',sources=['N'])],
                  records=dict(sources=[dict(id='N',title='Entry',locator='12',kind='index')]))
        self.call('complete',t['ticket'],'-','--worker','wrong',obj=body,ok=False)
        self.call('complete',t['ticket'],'-',obj=dict(body,records=dict(leads=[dict(id='Z',title='new',next='more')],**body['records'])),ok=False)
        self.call('complete',t['ticket'],'-',obj=body)
        self.assertTrue(json.loads(self.call('complete',t['ticket'],'-',obj=body))['replay'])
        self.call('finish')
