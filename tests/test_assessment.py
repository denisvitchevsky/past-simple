"""Only observed work in this synthetic project can support exhaustion."""
import json
import unittest

import test_core


class Assessment(unittest.TestCase):
    call=test_core.Case.call
    start=test_core.Case.start
    pivot=test_core.Case.pivot

    def setUp(self):
        test_core.Case.setUp(self)
        test_core.Case.seed(self)

    def lead(self):
        return json.loads(self.call('get','leads','A'))

    def check(self,label,outcome='no-match',lead='A',sources=None):
        t=json.loads(self.call('begin',lead,'-',obj=dict(request_id='q'+label,query=label)))
        obs=dict(outcome=outcome,result='Examined '+label,sources=sources or [])
        return json.loads(self.call('complete',t['ticket'],'-',obj=dict(request_id='r'+label,
             task_rev=t['task_rev'],observations=[obs])))['events'][0]

    def plan(self,event):
        routes=dict(names=dict(status='searched',events=[event],reason='All three scripts checked',
                               nicknames='Checked the reported nickname Kit alongside the formal name'),
                    geography=dict(status='searched',events=[event],reason='Both districts in this register'),
                    collections=dict(status='inapplicable',reason='Question concerns one specific manuscript'),
                    associates=dict(status='inapplicable',reason='No household fields'),
                    relationships=dict(status='inapplicable',reason='Question concerns a spelling only'),
                    coverage=dict(status='searched',events=[event],reason='Covered all surviving pages'))
        return dict(scope='question',_rev=self.lead()['_rev'],avenues=routes,
                    reason='No entry in the surviving volume',reopen_when='A duplicate surfaces')

    def assess(self,plan,ok=True):
        result=self.call('assess','A','-',obj=plan,ok=ok)
        if ok:
            return json.loads(result)['state']

    def test_only_complete_supported_checklist_can_close(self):
        event=self.check('one')
        self.call('put','leads','-',obj=dict(self.lead(),state='exhausted',reason='done'),ok=False)
        self.call('load','-',obj=dict(leads=dict(id='X',title='X',next='test',state='exhausted',reason='empty')),ok=False)
        plan=self.plan(event)
        no_nicknames=self.plan(event)
        del no_nicknames['avenues']['names']['nicknames']
        self.assess(no_nicknames,False)
        self.assess(dict(plan,reopen_when=' '),False)
        self.assess(dict(plan,_rev='stale'),False)
        for key in plan['avenues']:
            missing=self.plan(event)
            del missing['avenues'][key]
            self.assess(missing,False)
        self.assess(self.plan(self.check('elsewhere',lead='B')),False)
        self.assertEqual(self.assess(plan),'exhausted')
        self.assertEqual(json.loads(self.call('resume'))['review_count'],0)
        self.call('html')
        html=(self.root/'reference.html').read_text(encoding='utf8')
        self.assertIn('All three scripts checked',html)
        self.call('check')
        self.call('reopen','A')
        self.assertNotIn('assessment',self.lead())
        self.assertIn('All three scripts checked',self.call('history','leads','A'))

    def test_promising_precedes_unavailable(self):
        event=self.check('index')
        p=self.plan(event)
        p['avenues']['collections']=dict(status='unavailable',reason='Civil records restricted')
        p['avenues']['associates']=dict(status='promising',reason='Witness address could distinguish households')
        self.assess(p,False)
        self.assertEqual(self.assess(dict(p,next='Trace the witness address')),'ready')
        self.assertEqual(self.lead()['next'],'Trace the witness address')
        p=self.plan(event)
        p['avenues']['collections']=dict(status='unavailable',reason='Restricted')
        self.assertEqual(self.assess(p),'blocked')
        self.assertEqual(self.lead()['dependency'],p['reopen_when'])

    def test_gaps_never_count_as_negative_results(self):
        gap=self.check('damaged','unreadable')
        self.assess(self.plan(gap),False)
        p=self.plan(self.check('good'))
        self.assess(p,False)
        self.assertEqual(self.assess(dict(p,gaps='The duplicate covered the torn leaf')),'exhausted')

    def test_pivot_requires_new_observations_and_different_plan(self):
        event=self.check('old')
        self.pivot()
        p=dict(scope='strategy',strategy='Index',next='Parish',reason='Different method',
               reopen_when='Index update',_rev=self.lead()['_rev'])
        self.assess(p,False)
        self.check('two')
        p['_rev']=self.lead()['_rev']
        self.assess(dict(p,next=' CHECK  a different register '),False)
        self.assertEqual(self.assess(p),'ready')
        self.assertNotIn(event,self.lead()['assessment']['events'])

    def test_shared_origins_and_correction(self):
        self.call('put','sources','-',obj=[dict(id='Copy',title='Copy',origin='S',kind='index',locator='page'),
                                          dict(id='New',title='New',kind='original',locator='page')])
        first=self.check('volume',sources=['S'])
        second=self.check('mirror',sources=['Copy'])
        p=self.plan(first)
        p['avenues']['collections']=dict(status='searched',events=[first,second],reason='Compare them')
        self.assess(p,False)
        third=self.check('other',sources=['New'])
        p['_rev']=self.lead()['_rev']
        p['avenues']['collections']['events'].append(third)
        self.assertEqual(self.assess(p),'exhausted')
        e=json.loads(self.call('get','events',third))
        self.call('correct',third,'-',obj=dict(_rev=e['_rev'],change_reason='Found a note',
                  outcome='candidate',sources=['New'],result='Another surname'))
        self.assertEqual(self.lead()['state'],'ready')
        self.assertNotIn('assessment',self.lead())
        self.assess(self.plan(first),False)

    def test_legacy_and_imported_closures_need_review(self):
        old=self.lead()
        old.update(state='exhausted',reason='old decision')
        journal=test_core.Journal(self.root)
        journal.save('leads',old)
        journal.db.close()
        self.assertIn('A',json.loads(self.call('resume'))['review'])
        self.assertIn('legacy exhaustion',self.call('audit'))
        self.call('reopen','A')
        item=dict(id='X',title='Imported',next='Inspect',state='exhausted',reason='import',
                  assessment=dict(scope='question',events=['absent']))
        (self.base/'test.json').write_text(json.dumps(dict(leads=[item])),encoding='utf8')
        self.call('import','json','test.json')
        row=json.loads(self.call('get','leads','X'))
        self.assertEqual(row['state'],'review')
        self.assertNotIn('assessment',row)

    def test_pending_and_wrong_worker(self):
        self.call('claim','A','--worker','w')
        ticket=self.call('reserve','A','-','--worker','w',obj=dict(query='test'))
        self.call('assess','A','-','--worker','w',obj=self.plan('missing'),ok=False)
        event=json.loads(self.call('record',ticket,'-','--worker','w',obj=dict(
            outcome='no-match',result='Nothing on this page')))['event']
        p=self.plan(event)
        self.assess(p,False)
        self.call('assess','A','-','--worker','w',obj=p)
        self.assertEqual(self.lead()['state'],'exhausted')
        self.assertEqual(self.lead()['worker'],'')

    def test_cited_record_changes_and_review_boundary(self):
        event=self.check('volume',sources=['S'])
        self.assess(self.plan(event))
        src=json.loads(self.call('get','sources','S'))
        self.call('put','sources','-',obj=dict(src,locator='new page',change_reason='corrected page'))
        self.assertEqual(self.lead()['state'],'ready')
        self.assertTrue(self.lead()['review_needed'])
        self.assertNotIn('assessment',self.lead())
        self.call('review','A','-',obj='Rechecked upstream changes')
        self.assess(self.plan(event),False)
        e=json.loads(self.call('get','events',event))
        self.call('correct',event,'-',obj=dict(_rev=e['_rev'],change_reason='Verified on corrected page',
                  outcome='no-match',sources=['S'],result='Rechecked'))
        self.assertEqual(self.assess(self.plan(event)),'exhausted')

    def test_same_bytes_different_citations(self):
        for key in ('X','Y'):
            path='Research/'+key+'.pdf'
            (self.root/path).write_bytes(b'%PDF- same scan')
            self.call('put','sources','-',obj=dict(id=key,title='Volume '+key,kind='original',locator='p1',path=path))
        self.call('put','sources','-',obj=dict(id='Copy',title='Index',kind='index',locator='1',origin='Y'))
        first=self.check('scan',sources=['X'])
        second=self.check('transcription',sources=['Copy'])
        p=self.plan(first)
        p['avenues']['collections']=dict(status='searched',events=[first,second],reason='Different IDs')
        self.assess(p,False)
        import contextlib
        j=test_core.Journal(self.root)
        with contextlib.closing(j.db),j.transaction():
            j.save('leads',dict(j.one('leads','A'),state='exhausted',assessment=p))
        self.assertIn('A reopen and verify independent collections',self.call('audit'))
        self.assertEqual(self.lead()['state'],'exhausted')
        self.call('reopen','A')
        third=self.check('other',sources=['S'])
        p['_rev']=self.lead()['_rev']
        p['avenues']['collections']['events'].append(third)
        self.assertEqual(self.assess(p),'exhausted')

    def test_redact_observation(self):
        event=self.check('record')
        other=self.check('another')
        ticket=json.loads(self.call('get','events',event))['ticket']
        self.assess(self.plan(event))
        self.call('finish')
        self.call('redact','events',event,'--confirm',ok=False)
        preview=json.loads(self.call('redact','events',event))
        self.assertEqual(preview['reopen_leads'],['A'])
        self.assertEqual(preview['clear_ticket_links'],[ticket])
        self.assertEqual(self.lead()['state'],'exhausted')
        self.call('redact','events',event,'--confirm')
        self.assertEqual(self.lead()['state'],'ready')
        self.assertTrue(self.lead()['review_needed'])
        self.assertNotIn('assessment',self.lead())
        self.assertNotIn(event,self.call('history','leads','A'))
        self.assertNotIn(event,self.call('history','tasks',ticket))
        self.assertIn(other,self.call('get','events'))
        self.call('check')

    def test_legacy_missing_event(self):
        import contextlib
        import sqlite3
        event=self.check('legacy')
        self.assess(self.plan(event))
        self.call('finish')
        with contextlib.closing(sqlite3.connect(self.root/'research.sqlite3')) as db,db:
            for table in ('items','versions'):
                db.execute("DELETE FROM "+table+" WHERE kind='events' AND id=?",(event,))
        self.call('check',ok=False)
        self.call('redact','events',event)
        self.call('redact','events',event,'--confirm')
        self.call('check')
        self.assertTrue(self.lead()['review_needed'])

    def test_old_assessment_only(self):
        old=self.check('old')
        ticket=json.loads(self.call('get','events',old))['ticket']
        self.pivot()
        self.check('new')
        self.pivot('Second alternative')
        self.call('finish')
        before=self.lead()
        preview=json.loads(self.call('redact','tasks',ticket))
        self.assertEqual(preview['reopen_leads'],[])
        self.call('redact','tasks',ticket,'--confirm')
        self.assertEqual(self.lead(),before)
        self.assertNotIn(old,self.call('history','leads','A'))
        self.call('check')

    def test_strategy_pages(self):
        for i in range(4):
            self.check(str(i))
            self.pivot('New test '+str(i))
        page=json.loads(self.call('strategies','A','--limit','2'))
        self.assertEqual(page['next_offset'],2)
        more=json.loads(self.call('strategies','A','--offset','2'))
        methods=[r['method'] for r in page['methods']+more['methods']]
        self.assertEqual(methods[0],'New test 3')
        self.assertEqual(len(methods),len(set(methods)))
        self.assertIn('New test 0',methods)
        self.assertIsNone(more['next_offset'])
        self.call('strategies','A','--limit','51',ok=False)
        self.call('strategies','A','--offset','-1',ok=False)
