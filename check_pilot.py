"""Check the pilot independently against the original full-year episode ledger."""
from pathlib import Path
from collections import Counter
import csv, json
d=Path(__file__).resolve().parent/'dist'/'b'
def table(file):
    with (d/file).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
values={(r['subnet_id'],r['date_utc']):float(r['largest_coldkey_share_pct']) for r in table('evidence/thronewatch-archive-audit.csv')}
panel={i for i,n in Counter(i for i,t in values).items() if n==13}
assert len(panel)==125
fixed={(i,t) for i,t in values if i in panel and t in ('2026-09-15','2026-12-15')}
extra={(i,visit) for i in panel for base,visit in [('2026-06-15','2026-07-15'),('2026-09-15','2026-10-15')] if 60<=values[i,base]<75}
assert (len(fixed),len(extra))==(250,63)
checks=table('pilot/checks.csv')
assert len(checks)==len({(r['subnet_id'],r['date_utc']) for r in checks})==750
for plan,visits in [('fixed',fixed),('adaptive',fixed|extra)]:
    assert {(r['subnet_id'],r['date_utc']) for r in checks if r[plan+'_check']=='1'}==visits
ledger={(r['subnet_id'],r['first_high_utc'],r['last_high_utc']) for r in table('evidence/episodes.csv') if r['first_high_utc']>='2026-07-15'}
episodes=table('pilot/closed-episodes.csv')
assert len(episodes)==len(ledger)==34
assert {(r['subnet_id'],r['first_high'],r['last_high']) for r in episodes}==ledger
for plan,visits,expected in [('fixed',fixed,Counter({'':17,'0':9,'1':5,'2':3})),('adaptive',fixed|extra,Counter({'':11,'0':18,'1':5}))]:
    for r in episodes:
        hit=min((t for i,t in visits if i==r['subnet_id'] and r['first_high']<=t<=r['last_high']),default='')
        assert hit==r[plan+'_detection']
        delay=str(int(hit[5:7])-int(r['first_high'][5:7])) if hit else ''
        assert delay==r[plan+'_lag_steps']
    assert expected==Counter(r[plan+'_lag_steps'] for r in episodes)
missed=[r for r in episodes if not r['fixed_detection']]
slots=Counter(t for i,t in extra)
saved=sum(n*sum(r['first_high']<=t<=r['last_high'] for r in missed) for t,n in slots.items())
assert round(len(missed)-saved/len(panel),6)==14.72
review=table('pilot/follow-ups.csv')
assert len(review)==33 and sum(int(r['in_complete_panel']) for r in review)==30
assert {r['subnet_id'] for r in review}=={i for (i,t),v in values.items() if t=='2026-12-15' and 60<=v<75}
# Keep the legacy calculation reproducible, while the current UI uses the corrected data.
import re
corrected=json.loads((d/'generations/generation-results.json').read_text())['generation_split_same_slots']
visible=json.loads(re.search(r'<script id="pilotData" type="application/json">(.*?)</script>',(d/'index.html').read_text(),re.S)[1])
for field in ('checks','detected','missed'):
    assert visible['panel']['fixed'][field]==corrected['fixed_'+field]
    assert visible['panel']['adaptive'][field]==corrected['adaptive_'+field]
print('PASS: legacy visit sets and corrected visible outcomes agree with their respective evidence.')
