"""Synthetic document collections, attachment integrity and sharing boundaries."""
import json
import unittest
import test_core


class Media(unittest.TestCase):
    setUp=test_core.Case.setUp
    seed=test_core.Case.seed
    call=test_core.Case.call
    start=test_core.Case.start

    def build(self,*args):
        self.call('html',*args)
        path=self.root/('sharing-candidate.html' if '--public' in args else 'reference.html')
        return json.loads(path.read_text(encoding='utf-8').split('id="family-data" type="application/json">')[1].split('</script>')[0])

    def test_attachments(self):
        self.seed()
        for path in ['a.jpg','b.jpg','c.jpg']:
            (self.root/'Research'/path).write_bytes(b'b' if path=='b.jpg' else b'a')
        item=dict(id='doc',title='A page',locator='f. 1',kind='original',subjects=['P'],path='Research/a.jpg',
                  attachments=[dict(path='Research/'+k+'.jpg',caption=k) for k in 'abc'])
        self.call('put','sources','-',obj=dict(item,subjects=['bad']),ok=False)
        self.call('put','sources','-',obj=dict(item,attachments=[dict(path='../b.jpg')]),ok=False)
        self.call('put','sources','-',obj=item)
        doc=self.build()['sources'][-1]
        self.assertEqual(len(doc['pages']),2)
        self.assertEqual(doc['pages'][0]['captions'],['a','c'])
        (self.root/'Research'/'b.jpg').write_bytes(b'changed')
        self.call('check',ok=False)

    def test_catalog(self):
        self.seed()
        (self.root/'Research'/'book.pdf').write_bytes(b'fake')
        self.call('put','sources','-',obj=dict(id='vol',path='Research/book.pdf',kind='original',title='Book',locator='1'))
        volume=json.loads(self.call('get','sources','vol'))
        self.call('put','sources','-',obj=dict(id='page',kind='original',title='Entry',locator='1',origin='vol'))
        (self.root/'Research'/'gallery.json').write_text(json.dumps({'page':dict(place='Village',pdf_pages=[2],subjects=['P'])}))
        path=self.root/'Research'/'Previews'
        path.mkdir()
        (path/(volume['sha256']+'-2.jpg')).write_bytes(b'page')
        row=self.build()['sources'][-1]
        self.assertEqual(row['pages'][0]['page'],2)
        self.assertEqual(row['volume'],'Research/book.pdf')
        self.assertEqual(row['place'],'Village')
        self.call('put','people','-',obj=dict(id='pub',name='Public',living=False,public=True))
        self.assertNotIn('Research/book.pdf',json.dumps(self.build('--public')))

    def test_preserve(self):
        self.seed()
        path=self.base/'original.pdf'
        path.write_bytes(b'<html>access denied</html>')
        source=dict(id='a',title='Register',locator='page 4',accessed='2003',kind='original')
        obj=dict(file='original.pdf',source=source,permission='Synthetic')
        self.call('preserve','-',obj=obj,ok=False)
        path.write_bytes(b'%PDF-test fixture')
        self.call('preserve','-',obj=dict(obj,source=dict(source,subjects=['unknown'])),ok=False)
        self.assertEqual(list((self.root/'Research'/'Originals').iterdir()),[])
        first=json.loads(self.call('preserve','-',obj=obj))
        second=json.loads(self.call('preserve','-',obj=dict(obj,source=dict(source,id='b'))))
        self.assertFalse(first['reused'])
        self.assertTrue(second['reused'])
        self.assertEqual(first['path'],second['path'])
        self.assertEqual(path.read_bytes(),(self.root/first['path']).read_bytes())
        self.call('check')
