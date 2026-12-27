"""One pinned public Finney observation. Run as a separate, short-lived process."""
import asyncio, json, sys, re, time
from datetime import datetime, timezone
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

IDS = (78, 53, 86)
LITE = 'wss://lite.chain.opentensor.ai:443'
ARCHIVE = 'wss://archive.chain.opentensor.ai:443'
SDK = '11.3.15'
METRIC = 'active-permit-positive-total_stake.rao-by-coldkey-v1'
def aggregate(netuid, neurons):
    weights = Counter()
    included = 0
    seen = set()
    for row in neurons:
        if row.uid in seen:
            raise ValueError('Invalid subnet rows')
        seen.add(row.uid)
        if not row.validator_permit or not row.active:
            continue
        value = row.total_stake.rao
        if type(value) is not int:
            raise ValueError('Incompatible weight')
        if value <= 0:
            continue
        if not row.coldkey:
            raise ValueError('Missing group')
        weights[row.coldkey] += value
        included += 1
    if not weights:
        raise ValueError('No eligible stake')
    top, total = max(weights.values()), sum(weights.values())
    share = (Decimal(100*top)/total).quantize(Decimal('0.000001'),rounding=ROUND_HALF_UP)
    return dict(id=netuid, eligible=included, groups=len(weights), largest_rao=str(top),
                total_rao=str(total), share_pct=str(share))

async def read(block=None):
    import bittensor as bt
    from bittensor._transport.rpc import RpcSession
    if bt.__version__ != SDK:
        raise RuntimeError('SDK version mismatch')
    endpoint = LITE if block is None else ARCHIVE
    # Isolated process. Space every SDK call and expand batches in order.
    lock = asyncio.Lock()
    original = RpcSession.request
    count = 0
    last = 0
    async def paced(self,method,params=None):
        nonlocal last,count
        async with lock:
            if count >= 38:
                raise RuntimeError('RPC budget')
            await asyncio.sleep(max(0,1.22-(time.monotonic()-last)))
            count += 1
            last = time.monotonic()
            return await original(self,method,params)
    async def serial(self,requests):
        return [await paced(self,m,p) for m,p in requests]
    RpcSession.request, RpcSession.request_batch = paced, serial
    async with bt.Client(network=endpoint,retry_forever=False,fallback_endpoints=[],archive_endpoints=[endpoint]) as client:
        if block is None:
            block = await client.finalized_block()
        h = await client._block_hash(block)
        if not re.fullmatch('0x[0-9a-fA-F]{64}',h):
            raise ValueError('Bad block')
        stamp = await client.timestamp(block=block)
        items = []
        for uid in IDS:
            graph = await client.subnets.metagraph(netuid=uid,block=block,commitments=False)
            if not graph or graph.netuid != uid or graph.block != block:
                raise ValueError('Missing subnet')
            items.append(aggregate(uid,graph))
        if await client._block_hash(block) != h:
            raise ValueError('Block mismatch')
        now = datetime.now(timezone.utc)
        return dict(source=endpoint,sdk=SDK,metric=METRIC,block=block,block_hash=h,
                    utc=stamp.isoformat(),read_utc=now.isoformat(),rpc=count,rows=items)

if __name__=='__main__':
    try:
        arg=sys.argv[1:]
        if arg and not (len(arg)==2 and arg[0]=='--archive' and arg[1].isdigit()):
            sys.exit('Expected --archive BLOCK or no arguments')
        print(json.dumps(asyncio.run(asyncio.wait_for(read(int(arg[1]) if arg else None),65)),indent=2))
    except Exception as exc:
        print(type(exc).__name__,file=sys.stderr)
        sys.exit(2 if isinstance(exc,TimeoutError) else 1)
