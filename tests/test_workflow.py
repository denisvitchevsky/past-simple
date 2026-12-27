"""Synthetic offline provider, interruption, replay and review tests."""
import concurrent.futures
import json
import test_core
import unittest


class Workflow(unittest.TestCase):
    setUp=test_core.Case.setUp
    seed=test_core.Case.seed
    start=test_core.Case.start
    call=test_core.Case.call

    def answer(self,*args,obj=None):
        return json.loads(self.call(*args,obj=obj))

    def plan(self,lead,token,**kwargs):
        return self.answer('begin',lead,'-',obj=dict(request_id=token,query=token,**kwargs))

    def test_atomic(self):
        self.seed()
        plan=dict(request_id='op1',query='private query',source='Vol',start=1,end=5,step=2)
        first=self.answer('begin','@next','-',obj=plan)
        ticket=first['ticket']
        self.assertTrue(self.answer('begin','@next','-',obj=plan)['replay'])
        self.call('begin','@next','-',obj=dict(plan,query='changed'),ok=False)
        self.assertNotIn(plan['query'],self.call('resume'))
        self.assertIn(plan['query'],self.call('resume','--queries'))
        rows=[dict(through=1,outcome='no-match',result='a'),dict(through=3,outcome='missing',result='b'),
              dict(through=5,outcome='candidate',result='c',sources=['new'])]
        body=dict(request_id='op2',task_rev=first['task_rev'],observations=rows)
        self.call('complete',ticket,'-',obj=body,ok=False)
        self.assertEqual(self.answer('get','events'),[])
        body.update(records=dict(sources=[dict(id='new',title='entry',kind='index',locator='5')]))
        self.call('complete',ticket,'-',obj=dict(body,task_rev='stale'),ok=False)
        self.call('get','sources','new',ok=False)
        result=self.answer('complete',ticket,'-',obj=body)
        self.assertTrue(self.answer('complete',ticket,'-',obj=body)['replay'])
        self.assertEqual(self.answer('begin','@next','-',obj=plan)['state'],'closed')
        self.assertEqual(len(self.answer('get','events')),3)
        self.assertEqual(self.answer('get','leads','A')['dry'],0)
        event=self.answer('get','events',result['events'][-1])
        self.call('correct',event['id'],'-',obj=dict(_rev=event['_rev'],outcome='unreadable',result='a',change_reason='faded'))
        self.assertEqual(self.answer('get','leads','A')['dry'],1)
        runs=self.answer('coverage','A','Vol','--runs')
        self.assertEqual([(x['start'],x['step'],x['corrected']) for x in runs],[(1,2,False),(3,2,False),(5,2,True)])
        self.assertEqual(self.answer('resume')['recent'][0]['outcome'],'unreadable')

    def test_pause(self):
        self.seed()
        for n in range(3):
            t=self.plan('A','plan'+str(n))
            self.answer('complete',t['ticket'],'-',obj=dict(request_id='end'+str(n),task_rev=t['task_rev'],
                observations=[dict(outcome='no-match',result=str(i)) for i in range(3)]))
        self.assertEqual(self.answer('resume')['review'],['A'])
        self.assertEqual(self.answer('resume')['assess'],['A'])
        self.assertEqual(json.loads((self.root/'QUEUE.json').read_text())['ready'],['B'])
        test_core.Case.pivot(self)
        self.assertEqual(self.answer('next')[0]['id'],'A')

    def test_provider(self):
        self.seed()
        tickets={}
        for worker in ['A','B']:
            tickets[worker]=self.answer('begin',worker,'-','--worker',worker,obj=dict(request_id=worker,query=worker))
        key=dict(archive='Vol',collection='births',edition='1',item='12',side='page',permission='local',version='scan')
        def acquire(w,**opts):
            return self.answer('asset',tickets[w]['ticket'],'-','--worker',w,obj=dict(key,**opts))
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            replies=dict(zip('AB',pool.map(acquire,'AB')))
        self.assertEqual(sorted(r['status'] for r in replies.values()),['fetch','wait'])
        owner=next(w for w in replies if replies[w]['status']=='fetch')
        other='B' if owner=='A' else 'A'
        self.assertEqual(acquire(owner)['status'],'pending')
        self.call('record',tickets[owner]['ticket'],'-','--worker',owner,obj=dict(outcome='cancelled',result='x'),ok=False)
        path=self.root/'Research'/'scan.txt'
        path.write_text('synthetic')
        self.call('put','sources','-',obj=dict(id='scan',title='Synthetic',locator='12',kind='original',path='Research/scan.txt'))
        self.assertEqual(acquire(owner,source_id='scan')['status'],'registered')
        self.assertEqual(acquire(other)['status'],'reuse')
        for opts in [dict(edition='2'),dict(side='front'),dict(version='ocr'),dict(permission='changed')]:
            self.assertEqual(acquire(other,**opts)['status'],'fetch')
            acquire(other,abandon=True,**opts)
        acquire(owner)
        acquire(owner,source_id='scan')
        path.write_text('changed')
        self.assertEqual(acquire(other)['status'],'fetch')
        pending=next(p for p in self.answer('resume')['pending'] if p['worker']==other)
        self.answer('asset',pending['id'],'-','--worker',other,obj=dict(claim=pending['claims'][0],abandon=True))
        path.write_text('synthetic')
        for w in 'AB':
            self.answer('complete',tickets[w]['ticket'],'-','--worker',w,obj=dict(request_id='end'+w,
                task_rev=tickets[w]['task_rev'],observations=[dict(outcome='candidate',result=w,sources=['scan'])]))
        self.assertEqual({e['lead'] for e in self.answer('get','events')},{'A','B'})

    def test_legacy_and_long_task(self):
        self.seed()
        t=self.plan('A','long')
        rev=t['task_rev']
        for n in range(3):
            result=self.answer('progress',t['ticket'],'-',obj=dict(task_rev=rev,outcome='no-match',result=str(n)))
            rev=result['task_rev']
        self.assertTrue(self.answer('resume')['pending'][0]['reassess'])
        self.assertFalse(result['review'])
        self.call('record',t['ticket'],'-',obj=dict(task_rev=rev,outcome='cancelled',result='unexamined rest'))
        self.call('release','A')
        j=test_core.Journal(self.root)
        lead=j.one('leads','A')
        lead['dry']=3
        j.save('leads',lead)
        j.db.close()
        self.assertEqual(self.answer('refresh','--recount')['next'][0],'A')
        self.assertEqual(self.answer('get','leads','A')['dry'],1)

    def test_interview_launch(self):
        self.assertEqual(self.answer('resume')['phase'],'interview')
        self.call('draft','-',obj=dict(people=dict(id='P',name='First',public=True)),ok=False)
        self.call('draft','-',obj=dict(people=dict(id='P',name='First'),
            leads=dict(id='A',title='Identity',next='Index')))
        page=self.root/'reference.html'
        self.assertIn('Start research',page.read_text(encoding='utf-8'))
        self.call('claim','A',ok=False)
        self.call('confirm')
        self.assertEqual(self.answer('resume')['phase'],'awaiting_launch')
        self.call('start',ok=False)
        self.call('begin','A','-',obj=dict(request_id='t',query='x'),ok=False)
        row=self.answer('get','people','P')
        self.call('draft','-','--lang','he',obj=dict(people=dict(row,name='Second',change_reason='witness correction')))
        self.assertIn('להתחיל במחקר',page.read_text(encoding='utf-8'))
        self.call('start','--user-ready',ok=False)
        self.start()
        self.assertEqual(self.answer('resume')['phase'],'research')
        self.call('draft','-',obj=dict(people=row),ok=False)
        self.call('put','notes','-',obj=dict(id='q',kind='question',title='Later',text='Private follow-up'))
        self.assertEqual(self.answer('resume')['question_count'],1)
        self.call('html')
        html=page.read_text(encoding='utf-8')
        data=json.loads(html.split('id="family-data" type="application/json">')[1].split('</script>')[0])
        history=data['people'][0]['history']
        self.assertLess(history['added']['seq'],history['updated']['seq'])
        self.assertEqual(history['updated']['why'],'witness correction')
        self.assertNotIn('session',history['added'])
        self.assertNotIn('Private follow-up',html)
        self.assertNotIn('Start research',page.read_text(encoding='utf-8'))
        self.call('finish')
        self.assertEqual(self.answer('resume')['phase'],'closed')
