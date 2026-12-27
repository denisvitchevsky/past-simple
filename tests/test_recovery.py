"""Synthetic recovery checks through the journal CLI."""
import sqlite3
import subprocess
import sys

from project_case import BIN, ProjectCase


class Recovery(ProjectCase):
    def test_rollback_recovery(self):
        self.seed()
        self.call('put','notes','-',obj=[dict(id='N',title='第一',text='text'),dict(id='bad')],ok=False)
        self.assertEqual(self.call('get','notes'),'[]')
        snap=self.call('snapshot')
        (self.root/'research.sqlite3').write_bytes(b'damaged')
        self.call('check',ok=False)
        self.call('recover',snap)
        self.assertIn('טסט',self.call('get','people'))
        self.assertTrue(list(self.root.glob('before-recovery*')))

    def test_recovery_project(self):
        snap=self.call('snapshot')
        with sqlite3.connect(snap) as db:
            db.execute("UPDATE meta SET value='other' WHERE key='project'")
        db.close()
        self.call('recover',snap,ok=False)
        self.call('check')

    def test_migration(self):
        with sqlite3.connect(self.root/'research.sqlite3') as db:
            db.execute('DROP INDEX versions_by_item')
            db.execute('PRAGMA user_version=1')
        db.close()
        self.assertIn('Upgraded',self.call('migrate'))
        self.assertIn('current',self.call('migrate'))
        self.call('check')

    def test_interrupted_setup(self):
        child=self.base/'new'
        root=child/'genealogy-journal'
        root.mkdir(parents=True)
        (root/'research.sqlite3').touch()
        subprocess.run([sys.executable,str(BIN/'preflight.py'),'--install'],cwd=child,check=True,capture_output=True)
        self.assertTrue((root/'INTAKE.md').exists())

    def test_recovery_links(self):
        self.marriage()
        snap=self.call('snapshot')
        db=sqlite3.connect(snap)
        db.execute("DELETE FROM items WHERE kind='sources'")
        db.commit()
        db.close()
        self.call('recover',snap,ok=False)
        self.call('check')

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
