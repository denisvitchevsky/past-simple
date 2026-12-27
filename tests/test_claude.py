"""Offline host and distribution checks. No Claude account required."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Claude(unittest.TestCase):
    def test_distribution(self):
        skill = (ROOT/'SKILL.md').read_text(encoding='utf8')
        for script in ('work', 'preflight'):
            self.assertIn('${CLAUDE_SKILL_DIR}/scripts/' + script + '.py', skill)
        credit = ROOT/'assets/grill-me'
        for path in (ROOT/'README.md', credit/'interview.md'):
            body = path.read_text(encoding='utf8')
            self.assertIn('Matt Pocock', body)
            self.assertIn('grill-me', body)
        notice = (credit/'LICENSE').read_text(encoding='utf8')
        self.assertIn('Copyright (c) 2026 Matt Pocock', notice)
        self.assertIn('Permission is hereby granted', notice)
        self.assertIn('THE SOFTWARE IS PROVIDED', notice)

    def test_probe(self):
        with tempfile.TemporaryDirectory(prefix='fictional project ') as folder:
            for host, expected in [('auto', 'Host claude-code'), ('generic', 'Host generic'),
                                   ('claude-api', 'unavailable in API code execution'),
                                   ('cowork', 'durable storage'), ('claude-ai', 'durable storage')]:
                result = subprocess.run([sys.executable, str(ROOT/'scripts/preflight.py'),
                                         '--check-host', '--host', host], cwd=folder,
                                        env=dict(os.environ, CLAUDECODE='1'),
                                        capture_output=True, encoding='utf8')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)
                self.assertEqual(list(Path(folder).iterdir()), [])


if __name__ == '__main__':
    unittest.main()
