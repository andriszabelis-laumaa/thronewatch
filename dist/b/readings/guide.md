# Thronewatch · one Finney block, three subnets

## Use the reader

For the recorded view, extract the ZIP and serve `dist/` as described in the README. It starts from the latest saved block in this package. It does not contact the chain. Keep the folders beside the HTML for downloads.

For a fresh reading, use a local terminal in the extracted project root. The tested interpreter was Python 3.12 on Linux. Install the official SDK in an isolated environment.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python serve.py
```

On Windows use `py -3.12 -m venv .venv` and replace `.venv/bin/python` with `.venv\Scripts\python.exe`. The Windows procedure was not tested.

Open **http://127.0.0.1:8765/** in that computer’s browser, then select **Read one block**. A page load never requests chain data. Use **Save displayed reading** to download the aggregate JSON with its status, block hash, block timestamp, retrieval time, counts, integer weights and previous checkpoint. Select **Try a monitoring plan** to replay the earlier experiment. Stop the server with Ctrl+C. A different port can be passed with `--port 8768`.

The server accepts the read only from the exact local origin with a dedicated request header. The request has no wallet, key, account, user-supplied network, subnet or command parameters. Only the three public metagraphs, headers and related SDK metadata are requested. The application never signs or submits anything. Do not expose this development server to a public network.

## What the block measures

The [official Finney endpoints](https://www.bittensor.com/docs/concepts/network) are the lite node at `wss://lite.chain.opentensor.ai:443` and the historical archive at `wss://archive.chain.opentensor.ai:443`. The server uses only lite. Archive verification is a separate optional command. [OpenTensor’s node guide](https://www.bittensor.com/docs/guides/running-a-node) describes the shared public quota. The SDK is pinned at 11.3.15. The adapter serializes SDK RPCs at least 1.22 seconds apart, limits the worker to 38 calls and permits a single read attempt per minute, with no background polling. SDK transport and block hash helpers are version specific.

The worker selects the finalized height when it starts. It checks the block hash before and after the reads. All three metagraphs must report the same block number and their expected subnet IDs. The timestamp is the block’s UTC time. A finalized block may already trail the moving head. The local server rejects timestamps over five minutes old or over 30 seconds ahead of its clock. Keep the computer clock correct.

For each subnet, retain only active rows with a validator permit and positive integer total_stake.rao. Add those weights by coldkey. The percentage is 100 times the largest group weight divided by the sum of all selected weights for that same subnet. No addresses are saved or displayed. A group need not represent an independent owner. Percentages are stored to six decimal places and shown to two. The unit is a share within the subnet. Do not sum the weights across subnets. The pool-alpha dominance series is excluded.

The browser replaces all three values together. If the worker fails, times out, reports a stale block, or returns incompatible data, the previous valid snapshot stays in view with a **Saved snapshot** label. The SDK time limit is 65 seconds, the process limit 72 and the browser limit 75. The success label expires after a minute. A reload restores the packaged sample. Fresh responses remain in the tab unless downloaded.

## What to measure next

The dates use **15 December 2026**, the last scheduled observation in the supplied archive. Use the unrounded largest share. At a quarterly checkpoint, 60% inclusive to 75% exclusive adds one check on the 15th of the next month. The next ordinary check remains 15 March 2027. Nothing is scheduled by this demo.

| Subnet | 15 Dec checkpoint | Saved block 9,769,147 | Groups in block | Suggested visit |
|---|---:|---:|---:|---|
| SN 78 | 46.49% | 48.25% | 3 | 15 Mar 2027 · ordinary |
| SN 53 | 42.16% | 59.13% | 13 | 15 Mar 2027 · ordinary |
| SN 86 | 63.89% | 63.03% | 3 | 15 Jan 2027 · extra |

The new reading is an unscheduled observation. It never creates another visit. If a date has passed, the interface asks the reviewer to verify that observation first. Without newer scheduled data the dates cannot roll forward reliably. The band illustrates reporting effort only. The three subnets were chosen for continuity with the historical examples and are not representative.

## Reproduce

Offline checks from the project root require Python with assertions enabled. They make no chain requests.

```sh
python3 check_reader.py
python3 check_pilot.py
python3 dist/b/pilot/replay.py
python3 dist/b/evidence/verify.py
```

The reader test checks aggregate arithmetic, group selection, the embedded copy and the source comparisons. It also starts a temporary loopback server to check downloads, origin handling, timeout, unavailable-source and cooldown responses. For a manual timeout check start `python serve.py --timeout-test` and press **Read one block**. Its short process limit terminates the worker before a chain read. Use normal mode to resume.

With the SDK installed, `python check_reader.py --online` adds one real loopback request. To verify one historical block, use `python read_finney.py --archive 9769147`. Compare block, block_hash, utc and rows. Endpoint, retrieval time and RPC count can differ. Public access can fail intermittently. Avoid repeated requests.

### Evidence in dist/b/readings

- `browser-export.json` is the original successful browser download. `saved.json` is its reading, also embedded in the HTML. Block 9,769,147 at 2026-12-21 06:23:36 UTC came from the lite endpoint.
- `verification.json` contains the lite and archive responses for block 9,769,098 at 06:13:48 UTC on the same day. Their block hash, timestamp, group counts and all weight aggregates matched. Both endpoints are operated by OpenTensor. This checks consistency across endpoints, not independent providers.
- The same file contains a local HTTP test reading at block 9,769,135, 06:21:12 UTC, and the archive read at block 8,623,139, 2026-07-15 00:00:00 UTC. All three July shares agree with the supplied archive CSV to six decimals. For SN 53 and SN 86, the July group counts, largest weight and total also match the original study’s aggregate CSV exactly. For SN 78 the historical comparison covers its largest share only.
- `dist/b/pilot/METHOD.md` describes the original retrospective comparison, its exclusions and the next prospective study. Its evidence remains separate from these spot checks.
