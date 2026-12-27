"""Synthetic privacy checks through the journal CLI."""
import json
import shutil

from project_case import ProjectCase


class Privacy(ProjectCase):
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

    def test_unicode_guard(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='X',name='José',living=True),
            dict(id='Y',name='Related to Jose\u0301',living=False,public=True)])
        self.call('html','--public',ok=False)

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

    def test_former_name(self):
        self.start()
        self.call('put','people','-',obj=[dict(id='P',name='Older Person',living=False,public=True),
            dict(id='Q',name='Living "Former" Person',living=True)])
        self.edit('people','Q','name change',name='Renamed')
        self.call('put','sources','-',obj=dict(id='S',title='Register',locator='folio 1',kind='original',public=True))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='Parent of Living "Former" Person',sources=['S'],status='documented',public=True))
        self.assertIn('Q',self.call('find','Living "Former" Person'))
        self.call('html','--public',ok=False)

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
