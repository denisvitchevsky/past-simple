"""Independent workspaces for the adversarial release cases."""
import concurrent.futures
import json
import shutil
import sqlite3
import subprocess
import sys
import unittest
from pathlib import Path
import test_core

BIN=test_core.BIN


class Release(unittest.TestCase):
    setUp=test_core.Case.setUp
    seed=test_core.Case.seed
    start=test_core.Case.start
    call=test_core.Case.call

    def get(self,k,i):
        return json.loads(self.call('get',k,i))

    def edit(self,k,i,why,**fields):
        row=self.get(k,i)
        row.update(fields,change_reason=why)
        self.call('put',k,'-',obj=row)

    def fresh(self):
        self.base=self.base/'second project'
        self.base.mkdir()
        self.root=self.base/'genealogy-journal'
        self.call('preflight','--install')
        (self.root/'INTAKE.md').write_text('second project approved',encoding='utf8')
        self.start()

    def marriage(self):
        self.seed()
        self.call('put','people','-',obj=dict(id='Z',name='Third'))
        self.call('put','relations','-',obj=dict(id='R',a='P',b='Q',kind='partner',status='established',reasoning='record',sources=['S']))
        self.call('put','claims','-',obj=dict(id='M',person='P',kind='marriage',family_relation='R',date='1901',text='wedding',sources=['S'],status='documented'))

    def test_quoted_name(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='P',name='Historical',living=False,public=True),
            dict(id='Q',name='Test "Alias" Name',living=True)])
        self.call('put','sources','-',obj=dict(id='S',title='Register',locator='folio 1',kind='original',public=True))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='Parent of Test "Alias" Name',sources=['S'],status='documented',public=True))
        self.call('html','--public',ok=False)
        self.edit('claims','C','clean',text='Research/private/folder.jpg')
        self.edit('claims','C','approve',public=True)
        self.call('html','--public',ok=False)

    def test_transfer_bytes(self):
        self.start()
        a=self.root/'Research/a.txt'
        a.write_bytes(b'original')
        self.call('put','sources','-',obj=dict(id='S',kind='original',title='Evidence',locator='p1',path='Research/a.txt'))
        old=self.base
        for fmt in ['json','csv']:
            self.call('export',fmt,'out.'+fmt)
        self.fresh()
        a=self.root/'Research/a.txt'
        for fmt in ['json','csv']:
            name='out.'+fmt
            shutil.copyfile(old/name,self.base/name)
            a.write_bytes(b'different')
            self.call('import',fmt,name,ok=False)
            self.assertEqual(self.call('get','sources'),'[]')
        a.write_bytes(b'original')
        self.call('import','csv','out.csv')
        self.call('check')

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

    def test_merge_privacy(self):
        self.seed()
        self.edit('people','P','approved',living=False,public=True)
        self.edit('people','Q','alive',living=True,aliases=['Another'])
        self.call('html','--public')
        self.call('merge','Q','P')
        self.call('share-check','genealogy-journal/sharing-candidate.html',ok=False)
        self.assertFalse(self.get('people','P')['public'])
        self.call('export','json','out.json')
        out=json.loads((self.base/'out.json').read_text(encoding='utf8'))
        self.assertEqual(len(out['people']),2)
        self.assertEqual(out['people'][1]['aliases'],['Another'])
        path=self.base/'out.json'
        self.fresh()
        shutil.copyfile(path,self.base/path.name)
        self.call('import','json','out.json')
        self.assertEqual(self.get('people','Q')['merged_into'],'P')
        self.call('split','Q')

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

    def test_recovery_links(self):
        self.marriage()
        snap=self.call('snapshot')
        db=sqlite3.connect(snap)
        db.execute("DELETE FROM items WHERE kind='sources'")
        db.commit()
        db.close()
        self.call('recover',snap,ok=False)
        self.call('check')

    def test_workers_repeat(self):
        self.seed()
        self.call('claim','A','--worker','w')
        t=self.call('reserve','A','-','--worker','w',obj=dict(query='one'))
        obj=dict(outcome='no-match',result='done')
        self.call('record',t,'-',obj=obj,ok=False)
        self.call('record',t,'-','--worker','w',obj=obj)
        self.call('reserve','A','-','--worker','w',obj=dict(query='one',repeat=None),ok=False)

    def test_focus_preview_and_git(self):
        self.call('confirm')
        self.call('start','--user-ready','--focus','-',obj='PrivateCanary')
        self.call('put','people','-',obj=dict(id='P',name='PrivateCanary'))
        self.call('finish')
        self.assertIn('runs',self.call('find','PrivateCanary'))
        preview=json.loads(self.call('redact','people','P'))
        self.assertEqual(preview['clear_all_session_focus'],[1])
        self.call('redact','people','P','--confirm')
        self.assertEqual(self.call('find','PrivateCanary'),'[]')
        (self.base/'.git').mkdir()
        self.call('backup','private.zip',ok=False)
        self.call('export','json','private.json',ok=False)
        self.assertFalse((self.base/'private.zip').exists())

    def test_review_boundary(self):
        self.seed()
        self.call('claim','A')
        t=self.call('reserve','A','-',obj=dict(query='search'))
        e=json.loads(self.call('record',t,'-',obj=dict(outcome='other',result='done')))
        self.call('review','A','-',obj='try a different register')
        self.call('correct',e['event'],'-',obj=dict(_rev=e['_rev'],outcome='no-match',result='done',change_reason='new reading'))
        self.assertEqual(self.get('leads','A')['dry'],0)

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

    def test_gedcom_overlap(self):
        self.start()
        f=self.base/'test.ged'
        ged='0 HEAD\n1 GEDC\n2 VERS 7.0\n0 @P1@ INDI\n1 NAME Test /Name/\n0 TRLR\n'
        f.write_text(ged)
        self.call('import','gedcom',f.name)
        f.write_text(ged.replace('0 TRLR','1 NOTE New reading\n0 TRLR'))
        self.call('import','gedcom',f.name,ok=False)
        self.assertEqual(len(json.loads(self.call('get','people'))),1)

    def test_missing_upstream_review(self):
        self.start()
        self.call('load','-',obj=dict(
            people=[dict(id='A',name='Example')],
            sources=[dict(id='S',kind='index',title='Register',locator='page 3',depends=['events:missing'])],
            claims=[dict(id='C',person='A',text='birth',kind='birth',date='1900',status='documented',sources=['S'])]))
        self.assertTrue(self.get('claims','C')['review_needed'])
        self.call('export','gedcom','uncertain.ged')
        self.assertNotIn('1 BIRT',(self.base/'uncertain.ged').read_text())

    def test_former_name(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='P',name='Older Person',living=False,public=True),
            dict(id='Q',name='Living "Former" Person',living=True)])
        self.edit('people','Q','name change',name='Renamed')
        self.call('put','sources','-',obj=dict(id='S',title='Register',locator='folio 1',kind='original',public=True))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='Parent of Living "Former" Person',sources=['S'],status='documented',public=True))
        self.assertIn('Q',self.call('find','Living "Former" Person'))
        self.call('html','--public',ok=False)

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

    def test_recover_version_mismatch(self):
        self.marriage()
        for table in ['items','versions']:
            snap=self.call('snapshot')
            db=sqlite3.connect(snap)
            db.execute(f"DELETE FROM {table} WHERE kind='claims'")
            db.commit()
            db.close()
            self.call('recover',snap,ok=False)
        self.call('check')

    def test_origin_chain(self):
        self.seed()
        self.call('put','sources','-',obj=[dict(id='D',title='copy',locator='f1',kind='index',origin='S'),
             dict(id='E',title='tree',locator='f2',kind='tree',origin='D')])
        self.call('put','claims','-',obj=dict(id='C',person='P',text='birth',status='documented',sources=['S','E']))
        self.assertIn('shared source origin',self.call('audit'))

    def test_invisible_text(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='P',name='Previous',living=False,public=True),
            dict(id='Q',name='אברהם',living=True)])
        self.call('put','sources','-',obj=dict(id='S',title='Register',locator='folio 1',kind='original',public=True))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='אֲב\u200fרהם',sources=['S'],status='documented',public=True))
        self.call('html','--public',ok=False)

    def test_historical_only_redaction(self):
        self.seed()
        self.call('put','claims','-',obj=dict(id='C',person='Q',text='old',status='documented',sources=['S']))
        self.edit('claims','C','wrong person',person='P',text='corrected')
        self.call('finish')
        preview=json.loads(self.call('redact','people','Q'))
        self.assertNotIn(['claims','C'],preview['records'])
        self.assertIn('C',[v[2] for v in preview['historical_only']])
        self.call('redact','people','Q','--confirm')
        self.assertEqual(self.get('claims','C')['person'],'P')
        self.assertEqual(len(json.loads(self.call('history','claims','C'))),1)
        self.call('check')

    def test_merged_gedcom(self):
        self.seed()
        self.call('merge','Q','P')
        self.call('export','gedcom','tree.ged')
        text=(self.base/'tree.ged').read_text(encoding='utf8')
        self.assertEqual(text.count(' INDI'),1)
        self.assertIn('Anonymous',text)
        self.call('import','gedcom','tree.ged',ok=False)

    def test_recovery_excludes_writer(self):
        from store import Journal
        self.seed()
        snap=self.call('snapshot')
        j=Journal(self.root)
        self.addCleanup(j.db.close)
        with j.transaction():
            self.call('recover',snap,ok=False)
        if sys.platform!='win32':
            self.call('recover',snap)
            with self.assertRaises(ValueError):
                with j.transaction():
                    j.meta('unreachable','write')
