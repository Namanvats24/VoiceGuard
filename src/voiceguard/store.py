import sqlite3,json,hashlib
class Conflict(Exception): pass
class Store:
 def __init__(self,path):
  self.path=path
  with sqlite3.connect(path) as db:
   db.execute('PRAGMA journal_mode=WAL'); db.execute('CREATE TABLE IF NOT EXISTS audits(id TEXT PRIMARY KEY, digest TEXT, result TEXT)')
 def put(self,event,result):
  digest=hashlib.sha256(json.dumps(event,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  with sqlite3.connect(self.path,timeout=10) as db:
   db.execute('BEGIN IMMEDIATE'); row=db.execute('SELECT digest,result FROM audits WHERE id=?',(event['event_id'],)).fetchone()
   if row:
    if row[0]!=digest: raise Conflict()
    return json.loads(row[1])
   db.execute('INSERT INTO audits VALUES(?,?,?)',(event['event_id'],digest,json.dumps(result))); return result
 def get(self,id):
  with sqlite3.connect(self.path) as db:
   row=db.execute('SELECT result FROM audits WHERE id=?',(id,)).fetchone(); return json.loads(row[0]) if row else None
