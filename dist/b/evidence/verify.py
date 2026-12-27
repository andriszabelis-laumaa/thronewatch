"""Offline verification of Thronewatch aggregate evidence. Python 3.10+."""
from pathlib import Path
import csv, itertools, statistics, math
from collections import defaultdict,Counter
from fractions import Fraction as F

root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def verify():
    rows=read('thronewatch-archive-audit.csv')
    months=defaultdict(dict)
    for r in rows:
        d,i,x=r['date_utc'],int(r['subnet_id']),F(r['largest_coldkey_share_pct'])
        assert 0<=x<=100 and i not in months[d]
        months[d][i]=x
    dates=sorted(months)
    assert dates==['2025-12-15']+[f'2026-{m:02}-15' for m in range(1,13)]
    med=statistics.median
    a,b=months[dates[0]],months[dates[-1]]
    shared=a.keys() & b.keys()
    assert (len(rows),len(a),len(b),len(shared))==(1671,128,137,127)
    result=[med(b.values())-med(a.values()),med(b[i] for i in shared)-med(a[i] for i in shared),med(b[i]-a[i] for i in shared)]
    assert [round(float(x),2) for x in result]==[17.10,16.13,12.20]
    count,above=Counter(),Counter()
    for r in rows:
        d,i=r['date_utc'],int(r['subnet_id'])
        above[i]+=months[d][i]>med(months[d].values())
        count[i]+=1
        assert (months[d][i]>med(months[d].values()))==int(r['above_month_median'])
        assert (i in shared)==int(r['matched_endpoint_id'])
        assert len(months[d])==int(r['month_subnets_measured'])
        assert abs(med(months[d].values())-F(r['month_median_pct']))<=F(1,10**12)
    assert sum(v>=10 for v in count.values())==128 and sum(v>=10 for v in above.values())==33
    complete=[i for i in sorted(count) if count[i]==13]
    assert len(complete)==125
    expected=[]
    for i in complete:
        xs=[months[t][i] for t in dates]
        for high,run in itertools.groupby(range(13),key=lambda j:xs[j]>=75):
            js=list(run)
            if not high or 0 in js or 12 in js:continue
            expected.append((i,dates[js[0]],dates[js[-1]],max(xs[j] for j in js),*[int(all(j%3!=phase for j in js)) for phase in range(3)]))
    actual=[(int(r['subnet_id']),r['first_high_utc'],r['last_high_utc'],F(r['peak_pct']),*[int(r[k]) for k in ('miss_mar','miss_jan','miss_feb')]) for r in read('episodes.csv')]
    assert expected==actual and len(actual)==50
    assert [sum(v[j] for v in actual) for j in range(4,7)]==[23,22,23]
    assert [sum(v[j] for v in actual if v[0]==78) for j in range(4,7)]==[3,0,2]
    snaps=read('snapshots.csv')
    grouped=defaultdict(list)
    for r in read('group-weights.csv'):
        k=(r['date_utc'],r['subnet_id'],r['selection'])
        assert int(r['rank'])==len(grouped[k])+1
        grouped[k].append(int(r['weight_rao']))
    assert len(snaps)==60 and len(grouped)==120
    for row in snaps:
        d,i=row['date_utc'],row['subnet_id']
        assert F(row['archive_top1_pct'])==months[d][int(i)]
        for kind in ('active','permit'):
            ws=grouped[d,i,kind]
            assert ws==sorted(ws,reverse=True) and min(ws)>0
            s=[F(w,sum(ws)) for w in ws]
            n=len(s)
            assert n==int(row[kind+'_groups'])
            hhi=sum(x*x for x in s)
            gini=sum(abs(x-y) for x in s for y in s)/(2*n)
            for name,x in [('top1_pct',100*s[0]),('top2_pct',100*sum(s[:2])),('top3_pct',100*sum(s[:3])),('rank2_pct',100*s[1]),('rest_after_top3_pct',100*sum(s[3:])),('hhi_0_1',hhi),('gini_0_1',gini)]:
                assert abs(x-F(row[kind+'_'+name]))<=F(5,10**9)
            for q in (50,75):
                assert int(row[kind+'_n_ge_'+str(q)+'pct'])==next(j for j in range(1,n+1) if 100*sum(s[:j])>=q)
            assert int(row[kind+'_top1_ge_75pct'])==int(100*s[0]>=75)
        assert abs(F(row['active_top1_pct'])-months[d][int(i)])<F(52,10**6)
        for flag,v in [('threshold75_result_changes','top1_ge_75pct'),('n50_changes','n_ge_50pct')]:
            assert int(row[flag])==int(row['active_'+v]!=row['permit_'+v])
    assert sum(int(r['n50_changes']) for r in snaps)==5
    assert sum(int(r['threshold75_result_changes']) for r in snaps)==1
    print('PASS: 1671 archive rows, 125 complete IDs, 50 episodes, 23/22/23 missed, 60 paired snapshots, all weighted indices.')
if __name__=='__main__':verify()
