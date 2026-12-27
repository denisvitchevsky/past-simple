"""Run the installed CLI pattern against synthetic projects on every CI platform."""
import json
import os
import sqlite3
import unittest
from unittest.mock import patch

import test_core


class HtmlBuild(unittest.TestCase):
    setUp=test_core.Case.setUp
    seed=test_core.Case.seed
    start=test_core.Case.start
    call=test_core.Case.call

    def page(self,*flags):
        self.call('html',*flags)
        name='sharing-candidate.html' if '--public' in flags else 'reference.html'
        return (self.root/name).read_bytes()

    def settings(self):
        db=sqlite3.connect(self.root/'research.sqlite3')
        try:
            return json.loads(db.execute("SELECT value FROM meta WHERE key='private_view'").fetchone()[0])
        finally:
            db.close()

    def test_reproducible_html_across_processes_and_hash_seeds(self):
        self.seed()
        self.call('put','people','-',obj=dict(id='Z',name='Published Example',living=False,public=True))
        self.call('put','claims','-',obj=dict(id='C',person='P',text='Birth',kind='birth',
            status='documented',sources=['S'],place='Київ',date='1900'))
        (self.root/'Research'/'gallery.json').write_text('{"S":{"subjects":["P"]}}',encoding='utf-8')
        (self.root/'evidence.html').write_bytes(b'index')
        flags=['--lang','he','--focus','Q','--scope','branch','--compact','--context','--maps']
        with patch.dict(os.environ,PYTHONHASHSEED='0'):
            private=self.page(*flags)
            public=self.page('--public')
        self.assertIn(b'<html lang="he"',private)
        self.assertIn(b'"evidenceIndex":true',private)
        self.assertIn(b'data-maps="1"',private)
        self.assertIn(b'<html lang="en"',public)
        self.assertIn(b'data-maps="0"',public)
        self.assertNotIn(b'\r',private+public)
        for seed in ('11','99'):
            with patch.dict(os.environ,PYTHONHASHSEED=seed):
                self.assertTrue(private==self.page(), 'Saved private build changed')
                self.assertTrue(private==self.page(*flags), 'Explicit private build changed')
                self.assertTrue(public==self.page('--public'), 'Public build changed')
        self.call('html','--check')
        self.call('share-check','genealogy-journal/sharing-candidate.html')

    def test_temporary_disabled_reset_and_drift(self):
        self.seed()
        original=self.page('--lang','ru','--maps','--compact','--context','--focus','Q')
        self.call('html','--focus','absent',ok=False)
        self.call('html','--public','--maps',ok=False)
        tmp=self.page('--once','--no-focus','--no-maps','--no-compact')
        self.assertIn(b'"focus":null',tmp)
        self.assertIn(b'"compact":false',tmp)
        self.assertIn(b'data-maps="0"',tmp)
        self.call('html','--check',ok=False)
        self.call('html','--check','--no-focus','--no-maps','--no-compact')
        self.assertTrue(self.page()==original)
        path=self.root/'reference.html'
        path.write_bytes(original+b' ')
        self.call('html','--check',ok=False)
        self.assertTrue(path.read_bytes()==original+b' ')
        self.page('--no-compact','--no-context','--no-maps')
        self.assertEqual(self.settings(),dict(lang='ru',scope='full',focus='Q',compact=False,context=False,maps=False))
        self.assertTrue(self.page('--reset-view')==self.page())
        self.assertEqual(self.settings(),dict(lang='en',scope='full',focus=None,compact=False,context=False,maps=False))

    def test_draft_and_redacted_focus(self):
        self.call('draft','-','--lang','he','--focus','P','--scope','person',obj=dict(people=dict(id='P',name='Private')))
        self.call('draft','-',obj=dict(people=dict(id='Q',name='Other')))
        self.call('html','--check')
        self.assertEqual(self.settings()['focus'],'P')
        self.assertEqual(self.settings()['lang'],'he')
        self.call('redact','people','P')
        self.call('redact','people','P','--confirm')
        self.assertIsNone(self.settings()['focus'])
        self.assertEqual(self.settings()['scope'],'full')
        self.assertIn(b'<html lang="he"',self.page())

    def test_close_before_final_build(self):
        self.seed()
        self.call('claim','A')
        self.call('html')
        self.call('finish')
        self.call('html','--check',ok=False)
        self.call('html')
        self.call('html','--check')
        guide=(test_core.BIN.parent/'references/journal.md').read_text(encoding='utf8')
        self.assertIn('finish\nhtml\nhtml --check',guide)
