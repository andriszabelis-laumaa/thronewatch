"""Offline smoke checks for the packaged public demo and evidence paths."""
import json,re
import csv
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parent/'dist'
b=(root/'index.html').read_text()
a=(root/'a/index.html').read_text()
assert b==(root/'b/index.html').read_text()
assert b.index('id="publicIntro"')<b.index('id="story"')<b.index('id="pilot"')
assert 'What did the largest group’s share hide?' in b
assert 'href="/a/"' in b
assert 'let page=1, revealed=false' in b
assert all(x in b for x in ('34.32%', '34.82%', '16.38%', '31.73%', '12 of 24 closed episodes in 250 checks', '18 of 24 in 313 checks'))
assert "'/b/evidence/'+link.download" in b
assert 'Subnet concentration cube' in a and 'Back to the main demo' in a
assert "openVersion('A',false);" in a
assert 'aria-label="Choose a version"' not in a+b
assert 'id="publicIntro"' not in a
for page in [a,b]:
    anchors=set(re.findall(r'id="([^"]+)"',page))
    for url in re.findall(r'href="([^"]+)"',page):
        if url.startswith(('/b/evidence/','/b/pilot/','/b/readings/','/b/generations/')):
            assert (root/urlsplit(url).path.lstrip('/')).is_file(),url
with (root/'b/evidence/thronewatch-archive-audit.csv').open() as f:
    rows=list(csv.DictReader(f))
coverage=Counter(r['subnet_id'] for r in rows)
assert (len(rows), len(coverage), sum(n==13 for n in coverage.values()))==(1671,138,125)
roster=json.loads((root/'a/network-roster.json').read_text())
assert roster['block']==9769574 and roster['registered_ids']==list(range(1,142))
assert set(roster['registered_ids'])-{int(x) for x in coverage}=={139,140,141}
spot=json.loads((root/'a/network-gap-spot.json').read_text())
assert spot['block']==9769579
assert '63.89%' in b and '15 January 2027' in b and 'Result pending' in b
sample=json.loads(re.search(r'<script type="application/json" id="peerData">(.*?)</script>',a,re.S)[1])['sample']
rows={(x['subnet_id'],x['date_utc']):x for x in csv.DictReader((root/'b/evidence/snapshots.csv').open())}
assert len(sample)==6 and sum(map(len,sample.values()))==12
for sn, dates in sample.items():
    for date, row in dates.items():
        expected=rows[(sn,date)]
        assert row[4:]==[int(expected['active_groups']),int(expected['active_n_ge_50pct'])]
        assert 1<=row[5]<=row[4]
assert 'p(n50/n)' in a and 'This is not a safety score.' in a
assert 'No N50/K value is inferred' in a
assert f"{sample['53']['2026-04-15'][5]/sample['53']['2026-04-15'][4]:.2%}"=='15.38%'
assert f"{sample['53']['2026-06-15'][5]/sample['53']['2026-06-15'][4]:.2%}"=='18.18%'
print('PASS: normalized N50/K agrees with all 12 audited observations.')
print('PASS: guided B opens first; optional A, evidence routes, roster and archive coverage verified.')
