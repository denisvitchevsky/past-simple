"""Local discovery, document inspection and evidence independence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec

from project_case import BIN, ProjectCase
from assessment import distinct_collections
import sources


def cli(script, *args, cwd=None, stdin=''):
    r = subprocess.run([sys.executable, str(BIN/script), *args], cwd=cwd,
                       input=stdin, capture_output=True, encoding='utf8')
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


class Routes(unittest.TestCase):
    def test_route_matrix(self):
        rows = {r['id']:r for r in json.loads(sources.CATALOGUE.read_text(encoding='utf8'))}
        self.assertTrue(all(set(r['grade'].split('/')) <= {'A','B','C'} for r in rows.values()))
        for names in sources.PLACES:
            for event in sources.EVENTS:
                _, ids = sources.route(names.split('|')[0], None, 'Jewish', event)
                self.assertTrue(ids and set(ids) <= rows.keys())
                self.assertEqual(len(ids),len(set(ids)))
        for place,event,years,first in [
                ('Пінск','birth',(1905,1905),546), ('Pińsk','holocaust',None,545),
                ('Пинск','memorial',None,539), ('Penza','military',(1916,1916),590),
                ('Uzbekistan','evacuation',(1942,1942),463),
                ('Cherkasy','birth',(1905,1908),419)]:
            community = '' if place == 'Cherkasy' else 'Jewish'
            self.assertEqual(sources.route(place,years,community,event)[1][0], first)
        for place in ['Córdoba','Georgia','Horodyshche']:
            self.assertEqual(sources.route(place,None,'Jewish','birth')[1], [])

    def test_district(self):
        r = cli('sources.py','find','--district','Zhytomyr district, Volhynia governorate',
                '--years','1850','--record','revision')
        self.assertEqual([a['office'] for a in r['inventories']], ['ДАЖО (Житомир)'])
        self.assertEqual(sources.inventories('Мстиславский уезд',1910,'revision'), [])
        self.assertTrue(sources.inventories('Мстиславский уезд',1850,'revision'))

    def test_local_search(self):
        rows = cli('sources.py','find','--term','Yizkor','--limit','2')['leads']
        self.assertEqual(len(rows),2)
        self.assertNotIn('note',rows[0])
        full = cli('sources.py','find','--detail',str(rows[0]['id']))['leads'][0]
        self.assertTrue(full['note'])

    def test_fuzzy_and_filename_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'001.txt').write_text('Новогродскій',encoding='utf8')
            (p/'002.txt').write_text('',encoding='utf8')
            hit = cli('htr_search.py',tmp,'--term','-','--json',stdin='Новогродский\n')
            self.assertEqual(hit['pages_matched'],1)
            self.assertEqual(len(hit['pages_without_text']),1)
            for name in ('a1.jpg','b1.jpg','3.png'):
                (p/name).touch()
            report = cli('scan_montage.py',tmp,'--audit-only','--first','1','--last','3')
            self.assertEqual(report['missing_filename_number_ranges'],[[2,2]])
            self.assertEqual(report['duplicate_filename_numbers'][0]['number'],1)

    @unittest.skipUnless(find_spec('PIL'), 'Optional Pillow')
    def test_montage(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            Image.new('RGB',(120,60),'white').save(p/'1.png')
            args = [sys.executable,str(BIN/'scan_montage.py'),tmp,'--box','0,0,1,0.5',
                    '--out',str(p/'strips'),'--width','100']
            subprocess.run(args,check=True,capture_output=True)
            output = next((p/'strips').glob('*.jpg'))
            with Image.open(output) as image:
                self.assertEqual(image.size,(170,29))
            self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)


class RegionalProject(ProjectCase):
    def test_history(self):
        self.seed()
        t = json.loads(self.call('begin','A','-',obj=dict(request_id='try1',query='[eu852519c-546] town')))
        r = cli('sources.py','find','--place','Pinsk','--event','birth','--community','Jewish',
                '--years','1905','--history',cwd=self.base)
        self.assertEqual(r['leads'][0]['recent_tasks'],[['A',t['ticket'],'open']])

    def test_shared_account(self):
        self.seed()
        records = [dict(id=s,title='Witness',kind='testimony',locator=s,independence_group='I1')
                   for s in ['W1','W2']]
        self.call('load','-',obj=dict(sources=records,claims=[dict(id='C',person='P',text='Claim',
            status='testimony',sources=['W1','W2'])]))
        self.assertIn('shared information group',self.call('audit'))
        rows = {r['id']:r for r in records}
        rows['T'] = dict(origin='W1')
        events = [dict(ticket=s,sources=[s]) for s in ('T','W2')]
        self.assertFalse(distinct_collections(rows.get,events))
        rows['W2']['independence_group']='I2'
        self.assertTrue(distinct_collections(rows.get,events))
