"""Synthetic transfer checks through the journal CLI."""
import json
import shutil

from project_case import ProjectCase


class Transfer(ProjectCase):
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

    def test_gedcom_overlap(self):
        self.start()
        f=self.base/'test.ged'
        ged='0 HEAD\n1 GEDC\n2 VERS 7.0\n0 @P1@ INDI\n1 NAME Test /Name/\n0 TRLR\n'
        f.write_text(ged)
        self.call('import','gedcom',f.name)
        f.write_text(ged.replace('0 TRLR','1 NOTE New reading\n0 TRLR'))
        self.call('import','gedcom',f.name,ok=False)
        self.assertEqual(len(json.loads(self.call('get','people'))),1)

    def test_merged_gedcom(self):
        self.seed()
        self.call('merge','Q','P')
        self.call('export','gedcom','tree.ged')
        text=(self.base/'tree.ged').read_text(encoding='utf8')
        self.assertEqual(text.count(' INDI'),1)
        self.assertIn('Anonymous',text)
        self.call('import','gedcom','tree.ged',ok=False)

    def test_meta_is_not_a_record(self):
        self.start()
        self.call('load','-',obj=dict(meta={'confirmed':'fake'}),ok=False)
