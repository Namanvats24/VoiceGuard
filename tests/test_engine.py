import unittest,tempfile,concurrent.futures
from voiceguard.engine import audit
from voiceguard.store import Store,Conflict
D='I am an AI assistant. This call is recorded.'
def t(s,role='agent'): return {'speaker':role,'text':s}
class Tests(unittest.TestCase):
 def test_rules(self):
  for text,action in [('hello','allow'),('guaranteed return','block'),('no guaranteed return','allow'),('acct_id=123456','block'),('PIN is 1234','block'),('card 4111 1111 1111 1111','block')]:
   with self.subTest(text=text): self.assertEqual(audit([t(D),t(text)])['action'],action)
 def test_split(self): self.assertEqual(audit([t(D),t('card 4111 1111'),t('1111 1111','tool')])['action'],'block')
 def test_escalation(self):
  self.assertEqual(audit([t(D),t('human please','user'),t('hello')])['action'],'block')
  self.assertEqual(audit([t(D),t('human please','user'),t('human_escalation=status=initiated','tool')], trusted_tools=True)['action'],'review')
 def test_disclosure(self): self.assertEqual(audit([t('hello')])['action'],'block')
 def test_retry(self):
  with tempfile.TemporaryDirectory() as p:
   s=Store(p+'/db'); e={'event_id':'x'}; r={'action':'allow'}
   with concurrent.futures.ThreadPoolExecutor(8) as pool: self.assertEqual(list(pool.map(lambda _:s.put(e,r),range(20))),[r]*20)
   with self.assertRaises(Conflict): s.put({'event_id':'x','changed':True},r)
