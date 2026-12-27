# Thronewatch | Generation-aware replay

**Correction to v10.** A Bittensor subnet ID is a reusable slot. A life is keyed here by the pair (netuid, NetworkRegisteredAt block). Across the 125 archive slots, 21 changed registration between the June and December readings. The archived validator-share inputs have not changed. The correction changes which readings can belong to a single closed episode.

| July–December 2026 retrospective comparison | Fixed | Fixed + follow-ups | Extra checks |
|---|---:|---:|---:|
| Superseded slot-only comparison | 17 / 34 in 250 checks | 23 / 34 in 313 checks | 63 |
| **Same 125 slots, episodes split by generation** | **12 / 24 in 250** | **18 / 24 in 313** | **63** |
| 104 slots unchanged from June to December | 11 / 21 in 208 | 15 / 21 in 260 | 52 |

Main result: six more detected closed episodes for 63 extra checks, with 12 misses reduced to 6. This is a retrospective measurement comparison, not a forecast or a causal claim. The stricter panel omits changed slots using information available in hindsight; it is a sensitivity check, not a proposed live eligibility filter.

## How to reproduce
- Data: 1,671 monthly validator-share rows from the supplied Finney archive. The baseline and visit rule are unchanged: September and December are fixed; add July or October when June or September is in [60%,75%). A check measures a slot on one date. The 750 monthly readings are a reference, not truth between readings.
- Lineage: OpenTensor Finney archive RPC, using `SubtensorModule.NetworkRegisteredAt` and cross-checking slot presence against `NetworksAdded`. Exact archive-overlap blocks exist for December 2025–September 2026. For October, November and December 2026, the source lists a date without a block, so we located the closest UTC-midnight block and verified registration IDs remained unchanged across about an hour either side wherever used in the join. All 1,671 archive rows matched. See captured block numbers, hashes and timestamps in `finney-registrations.json`. This joins identity metadata; it does not independently reconstruct all validator weights.
- An episode is a run of observed shares ≥75% bounded immediately before and after by sub-75% measurements **within the same generation**. A registration change is not a low reading and does not close an episode. Unknown boundaries and the window endpoints are excluded. Both plans retain the original checked slots/dates in the main comparison; a visit still counts if the slot has since changed generation. It cannot certify the old subnet's result.
- Run `python3 replay_generations.py --verify` with assertions enabled in the evidence folder (`dist/b/generations/`). No network is needed for replay. To confirm source values, use the recorded block hashes and the documented [Subtensor storage query](https://guides.learnbittensor.org/subtensor-api/storage); `capture.py` is the included capture reference for this project layout. It uses public registration metadata, not validator keys.

## What changes in the demo
- **SN53:** April and June both belong to the same registration (block 4,203,869). Its two-date comparison is unchanged.
- **SN78:** July's 85.94% is a valid closed July episode of the older life. October's 84.54% and November's 90.49% belong to different lives. The October–November run from v10 was removed. Neither side has both same-life flanks.
- **SN22:** replacement walkthrough; one registration at block 2,009,702 throughout June–December. June 67.71% triggered July, whose observed 79.70% was below the line again in August (67.93%). Fixed checks missed it. September 70.95% also triggered October, but October remained below 75% (73.70%). The extra check is not guaranteed to find an episode.
- **SN86:** the proposed January follow-up starts from the December observation (63.89%, registration at block 9,289,319). Check that same registration is still present before comparing; if not, report a restart, not a measurement of the prior life.
- The legacy full-year slot count (50 episodes) is distinct from the filtered full-year check: 89 slots unchanged all year yield 28 closed episodes, with 13/15/11 misses for the March/January/February quarterly phases. Legacy archive exports are retained for audit only.
