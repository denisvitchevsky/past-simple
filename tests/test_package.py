"""Exercise the actual install archive without using the source checkout at runtime."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class Package(unittest.TestCase):
    def test_installed_skill(self):
        with tempfile.TemporaryDirectory(prefix='skill package ') as folder:
            base = Path(folder).resolve()
            archive = base / 'skill.zip'
            subprocess.run([sys.executable, str(ROOT/'tools/package_skill.py'), str(archive)], check=True)
            with ZipFile(archive) as z:
                for name in z.namelist():
                    parts = Path(name).parts
                    self.assertEqual(parts[0], 'past-simple')
                    self.assertIn(parts[1], {'SKILL.md','LICENSE','agents','references','docs','assets','scripts'})
                z.extractall(base)
            skill = base/'past-simple'
            for name in ('SKILL.md','LICENSE','agents/openai.yaml','assets/grill-me/interview.md','assets/grill-me/LICENSE'):
                self.assertEqual((skill/name).read_bytes(), (ROOT/name).read_bytes())
            for path in skill.rglob('*.md'):
                for link in re.findall(r'\]\(([^ )]+)\)',path.read_text(encoding='utf8')):
                    if '://' in link or link.startswith('#'):
                        continue
                    target = (path.parent/link.split('#')[0]).resolve()
                    self.assertTrue(target.is_relative_to(skill) and target.is_file(), (path,link))
            for path in ('assets/ex-ussr/LICENSE','scripts/scan_montage.py','scripts/htr_search.py'):
                self.assertTrue((skill/path).is_file())
            result = subprocess.check_output([sys.executable, str(skill/'scripts/sources.py'),
                'find','--place','Pinsk','--community','Jewish','--years','1905'], cwd=base, encoding='utf8')
            self.assertIn('Routes to Roots', json.loads(result)['leads'][0]['title'])
            project = base/'private family'
            project.mkdir()

            def run(*args, obj=None, setup=False):
                entry = 'preflight.py' if setup else 'work.py'
                result = subprocess.run([sys.executable, '-E', '-B', str(skill/'scripts'/entry), *args],
                                        input=json.dumps(obj), cwd=project, capture_output=True, encoding='utf8')
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            run('--install',setup=True)
            (project/'genealogy-journal/INTAKE.md').write_text('Fictional local project',encoding='utf8')
            run('draft','-',obj={'people':[{'id':'P','name':'Example'}]})
            self.assertEqual(json.loads(run('resume'))['phase'],'interview')
            run('confirm')
            run('start','--user-ready')
            run('finish')
            run('html')
            run('html','--check')
            run('export','gedcom','tree.ged')
            run('backup','private.zip')
            run('restore','private.zip','copy')
            self.assertTrue((project/'copy/genealogy-journal/research.sqlite3').is_file())
