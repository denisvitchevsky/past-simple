"""Synthetic evidence checks through the journal CLI."""
import contextlib
import json
import shutil

from project_case import ProjectCase
from research import audit


class Evidence(ProjectCase):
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

    def test_identity_and_invalidation(self):
        self.seed()
        self.call('put','relations','-',obj=dict(id='R',a='P',b='Q',kind='parent',status='established',
            sources=['S'],reasoning='original inspected'))
        self.call('merge','P','Q',ok=False)
        src=json.loads(self.call('get','sources','S'))
        self.call('put','sources','-',obj=dict(src,locator='new reading',change_reason='correction'))
        self.assertTrue(json.loads(self.call('get','relations','R'))['review_needed'])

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

    def test_claim_chronology(self):
        self.seed()
        for n,(kind,date) in enumerate([('birth','1900'),('death','1850')]):
            self.call('put','claims','-',obj=dict(id='C'+str(n),text='registered',person='P',
                  status='documented',sources=['S'],date=date,kind=kind))
        self.assertIn('death precedes birth',self.call('audit'))

    def test_partner_reuse(self):
        self.marriage()
        self.call('finish')
        self.assertIn(['claims','M'],json.loads(self.call('redact','people','Q'))['records'])
        self.call('redact','people','Q','--confirm')
        self.call('start','--user-ready')
        self.call('put','relations','-',obj=dict(id='R',a='P',b='Z',kind='partner',status='established',reasoning='other',sources=['S']))
        self.call('export','gedcom','new.ged')
        self.assertNotIn('1901',(self.base/'new.ged').read_text())

    def test_no_retarget(self):
        self.marriage()
        self.call('put','relations','-',obj=dict(self.get('relations','R'),b='Z',change_reason='retarget'),ok=False)

    def test_source_chain(self):
        self.seed()
        self.call('put','sources','-',obj=[dict(id='D',title='copy',locator='f1',kind='index',origin='S'),
             dict(id='E',title='tree',locator='f2',kind='tree',depends=['sources:D'])])
        self.call('put','claims','-',obj=dict(id='C',person='P',text='birth',status='documented',sources=['E'],public=True))
        self.edit('sources','S','misread',title='different')
        c=self.get('claims','C')
        self.assertTrue(c['review_needed'])
        self.assertFalse(c['public'])

    def test_missing_dependency_and_find(self):
        self.seed()
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=dict(query='search'))
        e=json.loads(self.call('record',t,'-',obj=dict(outcome='candidate',result='seen',sources=['S'])))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='birth',status='documented',sources=['S'],depends=[e['dependency']]))
        self.call('export','json','exchange.json')
        self.call('correct',e['event'],'-',obj=dict(_rev=e['_rev'],outcome='no-match',result='other person',change_reason='correction'))
        self.assertTrue(self.get('claims','C')['review_needed'])
        src=self.base/'exchange.json'
        self.fresh()
        shutil.copyfile(src,self.base/src.name)
        self.call('import','json',src.name)
        c=self.get('claims','C')
        self.assertTrue(c['review_needed'])
        self.assertIn(e['dependency'],c['missing_dependencies'])

    def test_bulk_insertion_does_not_scan_each_claim(self):
        from store import Journal
        from research import put
        from unittest.mock import patch
        self.seed()
        j=Journal(self.root)
        self.addCleanup(j.db.close)
        with patch.object(j,'all',wraps=j.all) as read_all,j.transaction():
            for n in range(100):
                put(j,'claims',dict(id='C'+str(n),person='P',text='transcription',status='possible',sources=['S']),True)
        self.assertEqual(read_all.call_count,0)

    def test_missing_upstream_review(self):
        self.start()
        self.call('load','-',obj=dict(
            people=[dict(id='A',name='Example')],
            sources=[dict(id='S',kind='index',title='Register',locator='page 3',depends=['events:missing'])],
            claims=[dict(id='C',person='A',text='birth',kind='birth',date='1900',status='documented',sources=['S'])]))
        self.assertTrue(self.get('claims','C')['review_needed'])
        self.call('export','gedcom','uncertain.ged')
        self.assertNotIn('1 BIRT',(self.base/'uncertain.ged').read_text())

    def test_origin_chain(self):
        self.seed()
        self.call('put','sources','-',obj=[dict(id='D',title='copy',locator='f1',kind='index',origin='S'),
             dict(id='E',title='tree',locator='f2',kind='tree',origin='D')])
        self.call('put','claims','-',obj=dict(id='C',person='P',text='birth',status='documented',sources=['S','E']))
        self.assertIn('shared source origin',self.call('audit'))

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
