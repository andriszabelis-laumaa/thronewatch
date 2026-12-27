"""Read-only, offline audit of operator-supplied, anonymized registration episodes."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
KEYS={'episode_id','registered_utc','deregistered_utc','verified_through_utc','protection_ends_utc'}
WEEK=timedelta(days=7)
DAY=timedelta(days=1)

def ts(v):
    x=datetime.fromisoformat(v)
    if x.tzinfo is None or x.utcoffset()!=timedelta(0):
        raise ValueError('Timestamps must explicitly be UTC')
    return x.astimezone(timezone.utc)

def run(file, end, as_of, dataset, days):
    if not 1<=days<=366 or as_of<end:
        raise ValueError('Invalid cohort length or observation cutoff')
    start=end-timedelta(days=days)
    seen=set(); status=Counter(); timing=Counter(); cohort_outside=0
    with file.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f)
        if set(rd.fieldnames or [])!=KEYS or len(rd.fieldnames or [])!=len(KEYS):
            raise ValueError('CSV does not match the five-field episode schema')
        for n,r in enumerate(rd,2):
            try:
                if set(r)!=KEYS or any(v is None for v in r.values()):raise ValueError('Malformed row')
                ident=r['episode_id'].strip()
                if not ident or ident in seen:raise ValueError('Missing or duplicate episode ID')
                seen.add(ident)
                reg=ts(r['registered_utc'])
                out=ts(r['deregistered_utc']) if r['deregistered_utc'] else None
                through=ts(r['verified_through_utc'])
                protection=ts(r['protection_ends_utc']) if r['protection_ends_utc'] else None
                if not reg<=through<=as_of or (out and not reg<=out<=through) or (protection and protection<reg):
                    raise ValueError('Inconsistent event order or data beyond as-of cutoff')
                if not start<=reg<end:
                    cohort_outside+=1
                    continue
                horizon=reg+WEEK
                if out is not None and out<=horizon:
                    status['exited_by_day_7']+=1
                    if protection is None:
                        timing['protection_unknown']+=1
                    elif out<protection:
                        timing['before_protection_end']+=1
                    elif out<protection+DAY:
                        timing['within_24h_after_protection_end']+=1
                    else:
                        timing['later']+=1
                elif through>=horizon:
                    status['retained_at_day_7']+=1
                else:
                    status['day_7_unknown']+=1
            except ValueError as exc:
                raise ValueError(f'Row {n}: {exc}') from exc
    exited,retained,unknown=(status[k] for k in ('exited_by_day_7','retained_at_day_7','day_7_unknown'))
    known=exited+retained; total=known+unknown
    assert sum(timing.values())==exited
    return {'dataset':dataset,'cohort_start_utc':start.isoformat(),'cohort_end_exclusive_utc':end.isoformat(),
            'observed_as_of_utc':as_of.isoformat(),'entered':total,'known_day_7_outcomes':known,
            'exited_by_day_7':exited,'retained_at_day_7':retained,'day_7_unknown':unknown,
            'exit_share_of_known':round(exited/known,6) if known else None,
            'exit_share_all_lower_upper':[round(exited/total,6),round((exited+unknown)/total,6)] if total else None,
            'exits_by_protection_timing':{k:timing[k] for k in ('before_protection_end','within_24h_after_protection_end','later','protection_unknown')},
            'excluded_outside_cohort':cohort_outside,
            'caveat':'Registration episodes, not unique people. Coverage is operator-supplied and not independently authenticated by this tool. Not a causal estimate.'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',type=Path)
    p.add_argument('--cohort-end',required=True)
    p.add_argument('--as-of',required=True)
    p.add_argument('--days',type=int,default=30)
    p.add_argument('--dataset',choices=('synthetic','operator_supplied_unverified'),default='operator_supplied_unverified')
    a=p.parse_args()
    try:print(json.dumps(run(a.csv,ts(a.cohort_end),ts(a.as_of),a.dataset,a.days),indent=2))
    except (ValueError,OSError) as exc:p.error(str(exc))
if __name__=='__main__':main()
