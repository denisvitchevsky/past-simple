"""Disposable offline family project shared by CLI tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BIN = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(BIN))


class ProjectCase(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(prefix='offline family ')
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name).resolve()
        self.root=self.base/'genealogy-journal'
        self.call('preflight','--install')
        (self.root/'INTAKE.md').write_text('Approved synthetic private scope',encoding='utf8')

    def call(self,*args,obj=None,ok=True):
        pre=args[0]=='preflight'
        result=subprocess.run([sys.executable,str(BIN/('preflight.py' if pre else 'work.py')),*args[int(pre):]],
             cwd=self.base,input=json.dumps(obj) if obj is not None else '',capture_output=True,encoding='utf8',
             env=dict(os.environ,HOME=str(self.base/'home'),CODEX_HOME=str(self.base/'.codex'),PYTHONIOENCODING='ascii'))
        self.assertEqual(result.returncode==0,ok,(args,result.stderr,result.stdout))
        self.assertNotIn('Traceback',result.stderr)
        return result.stdout.strip()

    def start(self):
        self.call('confirm')
        self.call('start','--user-ready')

    def seed(self):
        self.start()
        self.call('load','-',obj=dict(
            leads=[dict(id=i,title='Question',next='Read image',person='P') for i in ('A','B')],
            people=[dict(id='P',name='טסט'),dict(id='Q',name='Anonymous')],
            archives=[dict(id=i,title='Test') for i in ('Vol','vol')],
            sources=[dict(id='S',title='Register',kind='original',locator='folio 1')]))

    def pivot(self, label='Check a different register'):
        lead=json.loads(self.call('get','leads','A'))
        return self.call('assess','A','-',obj=dict(_rev=lead['_rev'],scope='strategy',
            strategy='Surname index',reason='The index omits spouses',next=label,
            reopen_when='The missing index supplement becomes available'))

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

    def reserve(self):
        self.seed()
        return json.loads(self.call('begin','A','-',obj=dict(request_id='first',query='check')))
