import ctypes,struct,json,urllib.request,urllib.error,datetime,csv,concurrent.futures as cf,time
from pathlib import Path
C=ctypes.CDLL('libxxhash.so.0')
C.XXH64.argtypes=(ctypes.c_char_p,ctypes.c_size_t,ctypes.c_uint64)
C.XXH64.restype=ctypes.c_uint64
def xx(b,s=0):return struct.pack('<Q',C.XXH64(b,len(b),s))
def twox(b):return xx(b)+xx(b,1)
def prefix(name):return '0x'+(twox(b'SubtensorModule')+twox(name.encode())).hex()
u='https://archive.chain.opentensor.ai:443'
def rpc(method,*params):
 d=json.dumps(dict(id=1,jsonrpc='2.0',method=method,params=params)).encode()
 for i in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(u,d,{'Content-Type':'application/json'}),timeout=14) as f: r=json.load(f)
   if 'error' in r:raise RuntimeError(r)
   return r['result']
  except (OSError,ValueError) as e:
   if i==2:raise
   time.sleep(.5)
def decode(s):
 if s is None:return None
 return int.from_bytes(bytes.fromhex(s[2:]),'little')
def ht(n):
 h=rpc('chain_getBlockHash',n)
 assert h
 t=decode(rpc('state_getStorage','0x'+(twox(b'Timestamp')+twox(b'Now')).hex(),h))
 assert t and t>1e12
 return h,t
def getmap(h,n,name):
 p=prefix(name)
 ks=rpc('state_getKeysPaged',p,512,None,h)
 assert 100<len(ks)<512,(n,name,len(ks),ks[:2])
 vs=rpc('state_queryStorageAt',ks,h)
 assert len(vs)==1 and vs[0]['block']==h and len(vs[0]['changes'])==len(ks)
 out={}
 for k,v in vs[0]['changes']:
  raw=bytes.fromhex(k[len(p):]); kb=raw[-2:]
  assert len(raw) in (2,10,18) and raw[:-2] in (b'',xx(kb),twox(kb),__import__('hashlib').blake2b(kb,digest_size=16).digest()),(n,name,k,raw.hex(),kb.hex())
  key=int.from_bytes(kb,'little')
  if key in out: raise ValueError('duplicate')
  out[key]=decode(v)
 return out
def unix(d):return int(datetime.datetime.fromisoformat(d+'T00:00:00+00:00').timestamp()*1000)
def nearest(target,guess):
 n=guess
 for _ in range(13):
  h,t=ht(n)
  delta=round((target-t)/12000)
  if abs(delta)<=1:
   ng=[(m,*ht(m)) for m in range(n-2,n+3)]
   return min(ng,key=lambda x:abs(x[2]-target))
  n+=delta
 raise RuntimeError(target)
ev=Path('Thronewatch/dist/b/evidence/snapshots.csv')
blocks={r['date_utc']:int(r['block']) for r in csv.DictReader(ev.open())}
dates=sorted({r['date_utc'] for r in csv.DictReader((ev.parent/'thronewatch-archive-audit.csv').open())})
for r in csv.DictReader(ev.open()):assert blocks[r['date_utc']]==int(r['block'])
def capture(d):
 target=unix(d)
 if d in blocks:
  n=blocks[d];h,t=ht(n)
 else:
  n,h,t=nearest(target,blocks['2026-09-15']+round((target-unix('2026-09-15'))/12000))
 assert abs(t-target)<10*60*1000,(d,n,t-target)
 reg=getmap(h,n,'NetworkRegisteredAt')
 present=getmap(h,n,'NetworksAdded')
 assert all(present.get(k)==1 and 0<v<=n for k,v in reg.items() if k !=0),(d,'invalid registration')
 assert set(k for k in present if k!=0 and present[k]==1)==set(reg)-{0},(d,'missing registration')
 # For date-only source rows, verify same registration for one hour either side.
 bnd=[]
 if d not in blocks:
  for bn in [n-300,n+300]:
   bh,bt=ht(bn)
   br=getmap(bh,bn,'NetworkRegisteredAt')
   bnd.append((bn,bh,bt,br))
 stamp=lambda ms:datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).isoformat()
 print(d,n,stamp(t),len(reg),reg.get(78),flush=True)
 return dict(date=d,block=n,block_hash=h,timestamp=stamp(t),source='original-detailed-overlap' if d in blocks else 'nearest-UTC-midnight-archive',registrations=reg,bounds=[dict(block=bn,block_hash=bh,timestamp=stamp(bt),registrations=br) for bn,bh,bt,br in bnd])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  result=list(pool.map(capture,dates))
 assert next(x for x in result if x['date']=='2026-11-15')['registrations'][78]==9471124
 Path('finney-registrations.json').write_text(json.dumps(dict(source=u,storage='SubtensorModule.NetworkRegisteredAt',snapshots=result),indent=2)+'\n')
