"""Reproduce the generation-aware comparison from captured public Finney metadata."""
from collections import defaultdict, Counter
from decimal import Decimal as D
from pathlib import Path
import csv, json, itertools, sys
p=Path(__file__).resolve().parent
arch=p/'thronewatch-archive-audit.csv'
if not arch.exists():arch=p/'Thronewatch/dist/b/evidence/thronewatch-archive-audit.csv'
reg=json.loads((p/'finney-registrations.json').read_text())['snapshots']
dates=[x['date'] for x in reg]
assert len(dates)==13 and dates==sorted(set(dates))
raw=list(csv.DictReader(arch.open()))
assert len(raw)==1671
ids=sorted(set(int(r['subnet_id']) for r in raw))
x=defaultdict(dict)
for r in raw:
 i=int(r['subnet_id']);j=dates.index(r['date_utc'])
 assert j not in x[i]
 x[i][j]=(D(r['largest_coldkey_share_pct']),None)
unresolved=[]
for i in ids:
 k=str(i)
 for j,(value,_) in x[i].items():
  shot=reg[j]
  birth=shot['registrations'].get(k)
  if birth is None or any(b['registrations'].get(k)!=birth for b in shot['bounds']):
   unresolved.append([i,dates[j],birth,[b['registrations'].get(k) for b in shot['bounds']]])
   birth=None
  x[i][j]=(value,birth)
complete=[i for i in ids if len(x[i])==13]
assert len(complete)==125
def stable(i,span):
 births={x[i].get(j,(None,None))[1] for j in span}
 return len(births)==1 and None not in births
def profile(i,j):return x[i][j]
def events(i,split=True,lo=6,hi=12):
 for key,seq in itertools.groupby(range(lo,hi+1),key=lambda j:(profile(i,j)[1] if split else 0,profile(i,j)[0]>=75)):
  birth,high=key
  a=list(seq)
  if not high or birth is None or a[0]==lo or a[-1]==hi:continue
  left,right=[profile(i,k) for k in (a[0]-1,a[-1]+1)]
  if left[0]>=75 or right[0]>=75 or (split and (birth!=left[1] or birth!=right[1])):continue
  yield a
def calc(cohort,split):
 ledger=[];checks=Counter();follow=Counter()
 for i in cohort:
  fixed=[9,12]
  extra=[j+1 for j in [6,9] if 60<=profile(i,j)[0]<75]
  follow.update(extra);checks['fixed']+=len(fixed);checks['with_followups']+=len(fixed+extra)
  for ep in events(i,split):
   ledger.append(dict(netuid=i,registration_block=profile(i,ep[0])[1] if split else None,first_high=dates[ep[0]],last_high=dates[ep[-1]],fixed_detected=any(m in ep for m in fixed),adaptive_detected=any(m in ep for m in fixed+extra),left_flank=dates[ep[0]-1],right_flank=dates[ep[-1]+1]))
 n=len(ledger)
 a=sum(l['fixed_detected'] for l in ledger);b=sum(l['adaptive_detected'] for l in ledger)
 out=dict(slot_count=len(cohort),closed_episodes=n,reference_checks=6*len(cohort),fixed_checks=checks['fixed'],fixed_detected=a,fixed_missed=n-a,adaptive_checks=checks['with_followups'],adaptive_detected=b,adaptive_missed=n-b,extra_checks=sum(follow.values()),extra_july=follow[7],extra_october=follow[10],extra_detected=b-a)
 return out,ledger
same=[i for i in complete if stable(i,range(6,13))]
whole=[i for i in complete if stable(i,range(13))]
r0,l0=calc(complete,False)
r1,l1=calc(complete,True)
r2,l2=calc(same,True)
assert (r0['closed_episodes'],r0['fixed_detected'],r0['adaptive_detected'],r0['adaptive_checks'])==(34,17,23,313)
s=dict(old_slot_comparison=r0,generation_split_same_slots=r1,stable_june_december=r2,stable_year_slot_count=len(whole),same_june_december_ids=same,excluded_from_stable_june_december=sorted(set(complete)-set(same)),unresolved_readings=unresolved)
s['slot_78']=[(dates[j],str(profile(78,j)[0]),profile(78,j)[1]) for j in range(6,13)]
s['slot_53']=[(dates[j],str(profile(53,j)[0]),profile(53,j)[1]) for j in [4,6]]
s['slot_86']=[(dates[j],str(profile(86,j)[0]),profile(86,j)[1]) for j in range(6,13)]
s['same_generation_full_year']={}
episodes=[r for i in whole for r in events(i,True,0,12)]
s['same_generation_full_year']=dict(closed_episodes=len(episodes),missed_by_quarterly_phases=[sum(not set(r).intersection(range(a,13,3)) for r in episodes) for a in (3,1,2)])
from statistics import median
s['stable_full_year_median_endpoints_pct']=[str(median([profile(i,k)[0] for i in whole])) for k in (0,12)]
corrected_keys={(r['netuid'],r['first_high'],r['last_high']) for r in l1}
s['removed_or_split_legacy_episodes']=[(r['netuid'],r['first_high'],r['last_high']) for r in l0 if (r['netuid'],r['first_high'],r['last_high']) not in corrected_keys]
s['replacement_example_candidates']=[]
for i in same:
 es=[e for e in l2 if e['netuid']==i]
 if es and any(e['adaptive_detected'] and not e['fixed_detected'] for e in es):
  s['replacement_example_candidates'].append(dict(netuid=i,observations=[str(profile(i,j)[0]) for j in range(6,13)],episodes=es))
for filename,obj in [('generation-results.json',s),('generation-split-episodes.json',l1),('stable-cohort-episodes.json',l2)]:
 body=json.dumps(obj,indent=2)+'\n'
 if '--verify' in sys.argv:assert (p/filename).read_text()==body,filename
 else:(p/filename).write_text(body)
print(json.dumps(s,indent=2))
