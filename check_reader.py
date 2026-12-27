"""Run offline with python check_reader.py. Use --online only for a single fresh read."""
import csv, json, sys, threading, http.client, re, time
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from types import SimpleNamespace as S
from unittest.mock import patch
from datetime import datetime, timezone
import serve
from read_finney import aggregate, IDS, LITE, ARCHIVE, METRIC

dist=serve.DIST/'b'
def read(name):return json.loads((dist/'readings'/name).read_text())
saved=read('saved.json')
v=read('verification.json')
assert read('browser-export.json')['reading']==saved
assert v['lite']['source']==LITE and v['archive']['source']==ARCHIVE
for key in ['block','block_hash','metric','utc','rows']:
    assert v['lite'][key]==v['archive'][key]
for sample in [saved,v['loopback'],v['lite'],v['archive'],v['july']]:
    assert tuple(r['id'] for r in sample['rows'])==IDS and sample['metric']==METRIC
    for row in sample['rows']:
        q=Decimal(row['largest_rao'])*100/Decimal(row['total_rao'])
        assert q.quantize(Decimal('.000001'),rounding=ROUND_HALF_UP)==Decimal(row['share_pct'])
        assert 0<q<=100 and 1<=row['groups']<=row['eligible']
with (dist/'evidence/thronewatch-archive-audit.csv').open() as f:
    raw={(r['date_utc'],int(r['subnet_id'])):r['largest_coldkey_share_pct'] for r in csv.DictReader(f)}
for r in v['july']['rows']:
    assert abs(Decimal(r['share_pct'])-Decimal(raw['2026-07-15',r['id']]))<=Decimal('0.00000051')
assert v['july']['block']==8623139
with (dist/'evidence/group-weights.csv').open() as f:
    weights=list(csv.DictReader(f))
for r in v['july']['rows']:
    if r['id']==78:continue
    a=[int(x['weight_rao']) for x in weights if x['date_utc']=='2026-07-15' and int(x['subnet_id'])==r['id'] and x['selection']=='active']
    assert (len(a),max(a),sum(a))==(r['groups'],int(r['largest_rao']),int(r['total_rao']))
html=(serve.DIST/'index.html').read_text()
embedded=json.loads(re.search('<script id="finData" type="application/json">(.+?)</script>',html).group(1))
assert embedded['saved']==saved and embedded['proof']==v
assert embedded['dec']=={str(i):raw['2026-12-15',i] for i in IDS}
assert [i for i in IDS if 60<=Decimal(raw['2026-12-15',i])<75]==[86]
def sample(uid,group,w,active=True,permit=True):
    return S(uid=uid,coldkey=group,total_stake=S(rao=w),active=active,validator_permit=permit)
# Unit-test rows are confined to this test. No generated readings enter the product.
result=aggregate(78,[sample(0,1,3),sample(1,1,4),sample(2,2,3),sample(3,2,500,False),sample(4,2,100,True,False),sample(5,3,0)])
assert result['share_pct']=='70.000000' and result['groups']==2 and result['eligible']==3
try:
    serve.validate(dict(saved,metric='invalid'))
    raise AssertionError('A mismatched metric was accepted')
except ValueError:pass
def call(app,path,post=False,origin=None):
    conn=http.client.HTTPConnection('127.0.0.1',app.server_port,timeout=85)
    headers={'Origin':origin or 'http://'+app.authority,'X-Thronewatch':'read'}
    conn.request('POST' if post else 'GET',path,headers=headers)
    r=conn.getresponse()
    data=r.read()
    conn.close()
    return r.status,data
with serve.server(0,0.001) as app:
    threading.Thread(target=app.serve_forever,daemon=True).start()
    try:
        status,b=call(app,'/')
        assert status==200 and b'data-reader="local"' in b and 'data-reader="static"' in html
        for name in ['pilot/monitoring-evidence.zip','evidence/episodes.csv','readings/saved.json','readings/verification.json','readings/guide.md']:
            assert call(app,'/b/'+name)==(200,(dist/name).read_bytes())
        assert b'Subnet concentration cube' in call(app,'/a/')[1]
        assert call(app,'/api/read',True,'http://invalid.example')[0]==403
        s,b=call(app,'/api/read',True)
        assert s==504 and json.loads(b)['error']=='timeout'
        assert call(app,'/api/read',True)[0]==429
        app.until=0
        with patch.object(serve,'fetch',side_effect=RuntimeError()):
            assert call(app,'/api/read',True)[0]==503
        if '--online' in sys.argv:
            app.until=0
            app.limit=72
            s,b=call(app,'/api/read',True)
            assert s==200,(s,b)
            data=json.loads(b)
            serve.validate(data)
            print(json.dumps(data,indent=2))
    finally:
        app.shutdown()
print('PASS: pinned source agreement, July weights and shares, December rule, saved copy, filtering, downloads, origin, timeout, cooldown and unavailable source.')
