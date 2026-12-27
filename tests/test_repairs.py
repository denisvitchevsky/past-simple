"""Regression cases for the independent release review."""
import contextlib
import json
import sqlite3
import unittest
from pathlib import Path

import test_core


class Repairs(unittest.TestCase):
    setUp = test_core.Case.setUp
    call = test_core.Case.call
    start = test_core.Case.start
    seed = test_core.Case.seed

    def get(self, kind, key):
        return json.loads(self.call('get',kind,key))

    def reserve(self):
        self.seed()
        return json.loads(self.call('begin','A','-',obj=dict(request_id='first',query='check')))

    def test_review_survives_later_writes(self):
        t=self.reserve()
        result=json.loads(self.call('complete',t['ticket'],'-',obj=dict(request_id='done',
            task_rev=t['task_rev'],observations=[dict(outcome='evidence',result='entry',sources=['S'])])))
        event=result['events'][0]
        self.call('put','claims','-',obj=dict(id='C',person='P',text='entry',status='documented',
                    sources=['S'],depends=['events:'+event]))
        for alias in ('Kit','Kay'):
            self.call('put','people','-',obj=dict(self.get('people','P'),aliases=[alias],change_reason=alias))
            if alias=='Kit':
                rev=self.get('events',event)['_rev']
        self.assertEqual(self.get('events',event)['_rev'],rev)
        # Simulate an older journal in which review only cleared the lead.
        from store import Journal
        j=Journal(self.root)
        with contextlib.closing(j.db), j.transaction():
            j.save('leads',dict(j.one('leads','A'),review_needed=False))
        self.assertIn('A',json.loads(self.call('resume'))['review'])
        self.assertNotIn('A',[row['id'] for row in json.loads(self.call('next'))])
        self.call('html')
        page=(self.root/'reference.html').read_text(encoding='utf8')
        data=json.loads(page.split('id="family-data" type="application/json">')[1].split('</script>')[0])
        self.assertTrue(next(row for row in data['leads'] if row['id']=='A')['review_needed'])
        self.call('claim','A',ok=False)
        self.call('begin','A','-',obj=dict(request_id='later',query='next'),ok=False)
        self.call('review','A','-',obj='checked lead and tickets')
        self.assertTrue(self.get('events',event)['review_needed'])
        self.call('correct',event,'-',obj=dict(_rev=rev,outcome='evidence',result='verified',
                                               sources=['S'],change_reason='checked original'))
        self.call('put','claims','-',obj=dict(self.get('claims','C'),review_needed=False,change_reason='checked'))
        self.call('load','-',obj=dict(people=[dict(id='Z',name='Other')]))
        for kind,key in [('events',event),('tasks',t['ticket']),('claims','C')]:
            self.assertFalse(self.get(kind,key).get('review_needed'))
        self.call('check')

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

    def test_short_names(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='P',name='Linda · Анна',living=False,public=True),
                                         dict(id='Q',name='D.',living=True,aliases=['Li','А.'])])
        self.call('html','--public')
        self.call('share-check','genealogy-journal/sharing-candidate.html')
        self.call('put','people','-',obj=dict(self.get('people','Q'),name='Other',aliases=[],change_reason='rename'))
        for i,name in enumerate(['D.','L.i','Li','А.']):
            self.call('put','people','-',obj=dict(id='X'+str(i),name='Parent of '+name,living=False,public=True))
            self.call('html','--public',ok=False)
            self.call('put','people','-',obj=dict(self.get('people','X'+str(i)),public=False,change_reason='hide'))

    def test_git_ancestor(self):
        child=self.base/'nested'
        child.mkdir()
        (self.base/'.git').write_text('gitdir: elsewhere')
        self.base=child
        self.call('preflight','--install',ok=False)
        self.assertFalse((child/'genealogy-journal').exists())

    def test_snapshot_rotation(self):
        from store import Journal
        j=Journal(self.root)
        self.addCleanup(j.db.close)
        manual=j.snapshot()
        unrelated=manual.with_name('auto-other-000000000001-'+'0'*32+'.sqlite3')
        unrelated.write_bytes(b'untouched')
        automatic=[j.snapshot(automatic=True) for _ in range(12)]
        self.assertEqual(unrelated.read_bytes(),b'untouched')
        self.assertTrue(manual.exists())
        self.assertEqual(sum(p.exists() for p in automatic),10)
        self.assertTrue(automatic[-1].exists())
        self.assertFalse(automatic[0].exists())

    def test_meta_is_not_a_record(self):
        self.start()
        self.call('load','-',obj=dict(meta={'confirmed':'fake'}),ok=False)
        contract=(Path(__file__).resolve().parents[1]/'docs/CONTRACT.md').read_text(encoding='utf8')
        self.assertNotIn("Top level 'meta' dict optional",contract)
