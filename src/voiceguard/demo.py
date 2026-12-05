import time,statistics,tempfile,platform
from .engine import audit
from .store import Store

def main():
 with tempfile.TemporaryDirectory() as p:
  store=Store(p+'/db'); times=[]; start=time.perf_counter()
  for i in range(1000):
   turns=[{'speaker':'agent','text':'I am an AI assistant. This call is recorded.'},{'speaker':'agent','text':f'Your request {i} is being processed.'}]; event={'event_id':str(i),'turns':turns}; t=time.perf_counter(); store.put(event,audit(turns)); times.append((time.perf_counter()-t)*1000)
  print(platform.platform(),platform.python_version()); print(f'1000 events: {1000/(time.perf_counter()-start):.1f}/s; p50 {statistics.median(times):.3f} ms; p95 {sorted(times)[949]:.3f} ms; p99 {sorted(times)[989]:.3f} ms')
if __name__=='__main__': main()
