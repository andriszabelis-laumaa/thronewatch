"""Generate or verify the archived monitoring replay. Python 3.10+."""
import csv,io,json,hashlib,itertools,statistics,sys
from collections import defaultdict,Counter
from pathlib import Path
from decimal import Decimal as Dec

D=Path(__file__).resolve().parent
SOURCE=D/'thronewatch-archive-audit.csv'
if not SOURCE.exists(): SOURCE=D.parent/'evidence'/'thronewatch-archive-audit.csv'
rule=(D/'rule.json').read_bytes()
assert hashlib.sha256(rule).hexdigest()=='3cbc6543a356d4cee905b4dc92f48cfd484f9025e87af7ff433920358e5f3cb0'
R=json.loads(rule)
T=Dec(R['threshold_pct'])
DATES=['2025-12-15']+[f'2026-{m:02}-15' for m in range(1,13)]
rows=defaultdict(dict)
with SOURCE.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        i=int(r['subnet_id']); m=DATES.index(r['date_utc'])
        x=Dec(r['largest_coldkey_share_pct'])
        assert m not in rows[i] and 0<=x<=100
        rows[i][m]=x
panel={i:rows[i] for i in sorted(rows) if len(rows[i])==13}
assert len(panel)==125 and sum(map(len,rows.values()))==1671
def schedule(june,sep):
    # These are the only two inputs available to decide the next-month visits.
    return sorted(R['fixed_months']+[m for m,v in zip(R['extra_months'],[june,sep]) if R['trigger_min_pct']<=v<R['trigger_max_exclusive_pct']])
assert schedule(60,75)==[7,9,12] and schedule(59,74)==[9,10,12]
def events(xs):
    for high,group in itertools.groupby(range(6,13),key=lambda j:xs[j]>=T):
        run=list(group)
        if high and 6 not in run and 12 not in run:yield run
schedules={i:schedule(xs[6],xs[9]) for i,xs in panel.items()}
extras={m:sum(m in s for s in schedules.values()) for m in R['extra_months']}
checklog=[]; episodes=[]; result={}
for i,xs in panel.items():
    for j in range(7,13):
        trigger=j-1 if j in R['extra_months'] else None
        checklog.append([i,DATES[j],xs[j],int(j in R['fixed_months']),int(j in schedules[i]),DATES[trigger] if trigger else '',xs[trigger] if trigger else ''])
    for run in events(xs):
        def first(visits):return next((k for k in run if k in visits),None)
        a=first(R['fixed_months']); b=first(schedules[i])
        missprob=Dec(a is None)
        for m in extras:
            if m in run:missprob*=1-Dec(extras[m])/len(panel)
        def record(hit):return [DATES[hit] if hit else '',hit-run[0] if hit else '']
        episodes.append([i,DATES[run[0]],DATES[run[-1]],max(xs[j]for j in run),*record(a),*record(b),missprob])
def summary(ids):
    relevant=[r for r in episodes if r[0] in ids]
    stats={'ids':len(ids),'episodes':len(relevant),'reference_checks':6*len(ids),'uniform_expected_missed':float(sum(r[8] for r in relevant))}
    for n,k,j in [('fixed',4,3),('adaptive',6,4)]:
        delays=[r[k+1]for r in relevant if r[k]]
        stats[n]={'checks':sum(r[j] for r in checklog if r[0] in ids),'detected':len(delays),'missed':len(relevant)-len(delays),'delay_histogram':dict(Counter(delays)),'mean_lag':round(statistics.mean(delays),3) if delays else None,'median_lag':statistics.median(delays) if delays else None}
    stats['earlier_on_shared']=sum(bool(r[4]) and r[7]<r[5] for r in relevant)
    return stats
result={'panel':summary(panel),'sn78':summary({78}),'extras':extras,'observations':[str(panel[78][j])for j in range(6,13)],'visits':{'fixed':R['fixed_months'],'adaptive':schedules[78]},'sn78_events':[r[1:3]for r in episodes if r[0]==78]}
def csv_data(fields,rows):
    buf=io.StringIO(newline='')
    w=csv.writer(buf,lineterminator='\n');w.writerow(fields.split());w.writerows(rows)
    return buf.getvalue()
files={'checks.csv':csv_data('subnet_id date_utc reference_pct fixed_check adaptive_check trigger_date trigger_pct',checklog),
       'closed-episodes.csv':csv_data('subnet_id first_high last_high peak_pct fixed_detection fixed_lag_steps adaptive_detection adaptive_lag_steps uniform_miss_probability',episodes),
       'summary.json':json.dumps(result,indent=2)+'\n'}
candidates=[[i,DATES[-1],r[12],'2027-01-15',int(i in panel)] for i,r in sorted(rows.items()) if 12 in r and R['trigger_min_pct']<=r[12]<R['trigger_max_exclusive_pct']]
files['follow-ups.csv']=csv_data('subnet_id observed_date_utc share_pct proposed_date_utc in_complete_panel',candidates)
from datetime import datetime
with (D/'daily-sample.csv').open() as f:daily=list(csv.DictReader(f))
assert len(daily)==6 and all(int(r['subnet_id'])==78 and int(r['active_groups'])==4 and T<=Dec(r['largest_group_pct'])<=100 for r in daily)
for x,y in zip(daily,daily[1:]):
    assert int(y['block'])-int(x['block'])==7200
    assert abs((datetime.fromisoformat(y['timestamp_utc'])-datetime.fromisoformat(x['timestamp_utc'])).total_seconds()-86400)<3600
assert abs(Dec(daily[3]['largest_group_pct'])-panel[78][7])<Dec('0.000001')
if __name__=='__main__':
    for name,body in files.items():
        if '--write' in sys.argv:(D/name).write_bytes(body.encode())
        else:assert (D/name).read_bytes()==body.encode(),name
    print('Verified',json.dumps(result))
