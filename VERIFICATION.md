# Verification | v12 publication package

The v12 optional cube includes the N50/K values checked against all 12 detailed observations. The main v12 demo retains the generation-aware v11 figures and video. The README and submission text add the same-budget random allocation expectation calculated from the episode ledger.

The offline checks below verify packaged evidence, not an independent full chain recapture:

- `python3 check_release.py`
- `python3 check_pilot.py`
- `python3 check_reader.py`
- `python3 operator-pilot/check_retention.py`
- `python3 dist/b/generations/replay_generations.py --verify`
- `python3 dist/b/evidence/verify.py`

Legacy slot-only replay and source arithmetic remain available for audit. They are superseded by the generation-aware result in the main demo; see [GENERATION-AUDIT.md](GENERATION-AUDIT.md).
