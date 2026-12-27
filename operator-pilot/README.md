# Seven-day cohort audit prototype

Python 3.10+ and standard library only. Run locally; no network, wallet or credentials are used by the analyzer.

```sh
python3 retention_audit.py SAMPLE-SYNTHETIC.csv --dataset synthetic --cohort-end 2026-12-10T00:00:00Z --as-of 2026-12-17T00:00:00Z
python3 check_retention.py
```

The example is synthetic and not a Bittensor result. An operator-provided dataset defaults to `operator_supplied_unverified`; the tool does not verify its provenance. Schema: one row per de-identified registration episode; no wallet address or names. `verified_through_utc` must be the last timestamp with continuous, verified event coverage for that episode or a confirmed exit time. A blank exit is not proof of retention without coverage through seven days. The registration cohort uses a start-inclusive, end-exclusive window. An exit at exactly seven days counts as an exit by day seven. All dates are timezone-aware UTC. The protection-end column is optional per row; do not infer it from today's parameters. Multiple registrations by one operator or miner remain distinct episodes.

The main outcome is exited by day seven / retained at day seven / unresolved. The bounds treat all unresolved outcomes as retained or exited respectively; they are not a confidence interval. Before any business claim, confirm event completeness with a consenting operator and agree what operational question the report must answer.
