"""Dependency-free local HTTP audit interface. Bind to loopback only."""
import json, os, re, sqlite3, secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .engine import audit
from .store import Store, Conflict
HTML=Path(__file__).with_name('dashboard.html').read_bytes()
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args): pass
 def reply(self,status,data):
  body=json.dumps(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
 def authorized(self):
  token=os.getenv('VOICEGUARD_API_TOKEN'); return not token or secrets.compare_digest(self.headers.get('Authorization',''),'Bearer '+token)
 def do_GET(self):
  if self.path=='/':
   self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(HTML))); self.end_headers(); self.wfile.write(HTML); return
  if not self.authorized(): return self.reply(401,{'error':'Unauthorized'})
  if self.path=='/health': return self.reply(200,{'status':'ok'})
  if self.path.startswith('/v1/audits/'):
   r=self.server.store.get(self.path.rsplit('/',1)[-1]); return self.reply(200 if r else 404,r or {'error':'Not found'})
  self.reply(404,{'error':'Not found'})
 def do_POST(self):
  if not self.authorized(): return self.reply(401,{'error':'Unauthorized'})
  if self.path!='/v1/conversations/events': return self.reply(404,{'error':'Not found'})
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=5_242_880: return self.reply(413,{'error':'Invalid body size'})
   e=json.loads(self.rfile.read(n)); assert isinstance(e,dict)
   for k in ('event_id','conversation_id'): assert isinstance(e[k],str) and re.fullmatch(r'[A-Za-z0-9_-]{1,128}',e[k])
   assert isinstance(e['turns'],list) and 1<=len(e['turns'])<=200
   for t in e['turns']: assert t['speaker'] in ('agent','user','tool') and isinstance(t['text'],str) and len(t['text'])<=20000
   assert isinstance(e.get('complete',True),bool)
   e={'event_id':e['event_id'],'conversation_id':e['conversation_id'],'turns':[{'speaker':t['speaker'],'text':t['text']} for t in e['turns']],'complete':e.get('complete',True)}
  except (ValueError,TypeError,KeyError,AssertionError,AttributeError): return self.reply(400,{'error':'Invalid event'})
  try: r=audit(e['turns'],e['complete'])
  except Exception: r={'action':'review','violations':['EVALUATION_ERROR']}
  try: self.reply(200,self.server.store.put(e,r))
  except Conflict: self.reply(409,{'error':'Conflicting event ID'})
  except sqlite3.Error: self.reply(503,{'error':'Retry later'})
def create_server(port=8000,path='voiceguard.sqlite3'):
 server=ThreadingHTTPServer(('127.0.0.1',port),Handler); server.store=Store(path); return server
if __name__=='__main__':
 print('VoiceGuard: http://127.0.0.1:8000',flush=True); create_server().serve_forever()
