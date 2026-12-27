"""Optional check against the original local ZIP. Reads a single CSV member."""
import csv, zipfile, io, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
ev=Path(__file__).resolve().parent/'dist'/'b'/'evidence'
with zipfile.ZipFile(sys.argv[1]) as z:
    source,=[n for n in z.namelist() if n.endswith('examples/validators_six_subnets.csv')]
    with z.open(source) as fh:
        rows=list(csv.DictReader(io.TextIOWrapper(fh,encoding='utf-8-sig')))
assert len(rows)==2187 and len(set((r['date'],r['netuid'],r['uid']) for r in rows))==2187
groups=defaultdict(Counter)
blocks={}
for r in rows:
    if r['validator_permit']!='1' or int(r['total_stake_rao'])<=0:continue
    k=r['date'],r['netuid']
    assert blocks.setdefault(k,r['block'])==r['block']
    for kind in (['permit','active'] if r['active']=='1' else ['permit']):
        groups[k+(kind,)][r['coldkey']]+=int(r['total_stake_rao'])
assert len(blocks)==112 and sum(k[-1]=='active' for k in groups)==111
def table(n):
    with (ev/n).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
ranks=defaultdict(list)
for r in table('group-weights.csv'):
    ranks[r['date_utc'],r['subnet_id'],r['selection']].append(int(r['weight_rao']))
for k,weights in ranks.items():assert sorted(groups[k].values(),reverse=True)==weights
assert len(ranks)==120
for r in table('snapshots.csv'):assert r['block']==blocks[r['date_utc'],r['subnet_id']]
seen=0
for i in (1,2,53,72,86,128):
    for r in table(f'thronewatch-sn{i}-extended.csv'):
        weights=groups[r['date_utc'],str(i),'active'].values()
        assert len(weights)==int(r['active_subnet_coldkey_groups'])
        assert abs(Fraction(100*max(weights),sum(weights))-Fraction(r['subnet_largest_coldkey_share_pct']))<=Fraction(1,200)
        seen+=1
assert seen==111
print('PASS: all 111 active histories and 120 overlapping distributions agree with the local CSV.')
