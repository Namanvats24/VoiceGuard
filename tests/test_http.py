import unittest,tempfile,threading,json,urllib.request,urllib.error
from voiceguard.server import create_server
class HTTPTests(unittest.TestCase):
 def test_http(self):
  with tempfile.TemporaryDirectory() as p:
   s=create_server(0,p+'/db'); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); base=f'http://127.0.0.1:{s.server_port}'
   try:
    self.assertIn(b'VoiceGuard',urllib.request.urlopen(base).read())
    e={'event_id':'e','conversation_id':'c','turns':[{'speaker':'agent','text':'I am an AI assistant. This call is recorded.'},{'speaker':'tool','text':'verification_status=verified'},{'speaker':'agent','text':'acct_id=123456'}]}
    def post(): return json.load(urllib.request.urlopen(urllib.request.Request(base+'/v1/conversations/events',data=json.dumps(e).encode(),headers={'Content-Type':'application/json'})))
    r=post(); self.assertEqual(r['action'],'block'); self.assertEqual(post(),r); self.assertEqual(json.load(urllib.request.urlopen(base+'/v1/audits/e')),r)
    e['complete']=False
    with self.assertRaises(urllib.error.HTTPError) as err: post()
    self.assertEqual(err.exception.code,409)
   finally: s.shutdown(); s.server_close(); t.join()
