"""Optional online check, separate from scoring. Requires bittensor==11.3.15."""
import asyncio, time, csv, sys
from collections import Counter
from datetime import date
from pathlib import Path
from fractions import Fraction
import bittensor as bt
from bittensor._transport.rpc import RpcSession
assert bt.__version__=='11.3.15'
endpoint='wss://archive.chain.opentensor.ai:443'
limit=54
last=0
count=0
lock=asyncio.Lock()
single=RpcSession.request
async def slow(self,method,params=None):
    global count,last
    async with lock:
        if count>=limit:raise RuntimeError('Public request budget exhausted')
        await asyncio.sleep(max(0,1.3-(time.monotonic()-last)))
        count+=1
        last=time.monotonic()
        return await single(self,method,params)
async def sequential(self,requests):
    return [await slow(self,m,p) for m,p in requests]
RpcSession.request=slow
RpcSession.request_batch=sequential
async def main():
    with Path(__file__).with_name('daily-sample.csv').open() as f:
        evidence={int(row['block']):row for row in csv.DictReader(f)}
    assert len(evidence)==6
    async with bt.Client(network=endpoint,retry_forever=False,fallback_endpoints=[],archive_endpoints=[endpoint]) as client:
        anchor=8623139
        start=await client.timestamp(block=anchor)
        print('Anchor',start.isoformat(),count,flush=True)
        assert start.date()==date(2026,7,15)
        for offset in [0,-3,-2,-1,1,2]:
            b=anchor+7200*offset
            ts=start if not offset else await client.timestamp(block=b)
            g=await client.subnets.metagraph(netuid=78,block=b,commitments=False)
            if not g:raise RuntimeError('No historical metagraph')
            weights=Counter()
            for x in g:
                if x.validator_permit and x.active and x.total_stake.rao>0:
                    weights[x.coldkey]+=int(x.total_stake.rao)
            a=max(weights.values());s=sum(weights.values())
            top=float(Fraction(100*a,s))
            print('Aggregate',b,ts.isoformat(),len(weights),round(top,6),'requests',count,flush=True)
            if offset==0:assert abs(top-85.943907511558)<0.0001, 'July anchor mismatch'
            assert abs((ts-start).total_seconds()-offset*86400)<3600
            assert evidence[b]['timestamp_utc']==ts.isoformat()
            assert int(evidence[b]['active_groups'])==len(weights)
            assert evidence[b]['largest_group_pct']==format(top,'.6f')
    print("PASS: all six daily-scale aggregate checks agree")
if __name__=='__main__':
    if sys.argv[1:]!=['--online']:sys.exit('Pass --online only for an explicit public archive verification.')
    try:asyncio.run(asyncio.wait_for(main(),timeout=110))
    except Exception as e:print(type(e).__name__,str(e)[:140],'requests',count);sys.exit(1)
