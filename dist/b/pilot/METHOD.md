# Monitoring pilot · schedule v1

> **Legacy v10 result retained for verification only.** Headline results have been corrected in the [generation-aware replay](../generations/METHOD.md).

## Decision

Should the reporting team add one visit after a reading near its review line? The optional SN 78 replay takes about 10–15 seconds. Choose a plan, read the observed trade-off and switch plans. The expandable workload view includes every eligible profile. The worklist applies the same rule to the last December reading. No alert or future job is scheduled.

## What was fixed

The rule file was written before running this schedule comparison. Its SHA-256 is 3cbc6543a356d4cee905b4dc92f48cfd484f9025e87af7ff433920358e5f3cb0. This is a retrospective calendar split. SN 78 and the original whole-year results had already been examined. The test is not independent prospective validation. The 60–75 band is a transparent example chosen for this exercise. It has not been optimized or calibrated for risk.

- The source is the supplied Finney monthly archive, 1,671 rows across 138 IDs from 15 December 2025 through 15 December 2026. Its field largest_coldkey_share_pct describes the largest coldkey group's percentage of observed active validator weight. A group is not necessarily an owner. The Bittensor.ai pool-alpha dominance measure is a different denominator and was not used.
- History ends 15 June 2026. The test runs 15 July through 15 December 2026. All dates are UTC. As in Between Quarters, the panel uses 125 IDs with 13 observed readings. This retrospective completeness filter can create selection bias. Tenure of an ID does not imply continuity of its operator.
- Both schedules start with the same known June observation and read September and December. Adaptive adds July if the June value is at least 60% and below 75%. It adds October under the same rule applied to September. Extra observations never trigger another visit. The scheduler uses no unseen monthly values. It tests new episodes near the line, not continued tracking of a value already above the line.
- A check is one subnet on one date. The June baseline, collection of the historical reference and API overhead are outside this accounting. Check counts do not measure actual infrastructure cost.
- An episode is a maximal run of monthly values at or above 75% beginning inside the test, bounded on both sides by a lower observed value. A run including June is already underway. A run including December has no closing reading. Both are excluded. This means the December checkpoint still costs a check but cannot detect an eligible closed episode. The endpoint rule limits generalization. Observations can neither identify exact start/end times nor show continuous duration. The threshold has no security interpretation.
- A scheduled high reading detects the episode. Delay is the number of monthly observation steps from the first reference high to the first scheduled high within the run. A miss has blank detection and delay. Detection-delay averages are conditional, so the detected populations differ.

## Held-out calendar results

| Schedule | Checks | Detected | Missed | Lag 0 / 1 / 2 steps | Mean lag among detected |
|---|---:|---:|---:|---:|---:|
| Fixed | 250 | 17 | 17 | 9 / 5 / 3 | 0.647 |
| Fixed plus follow-ups | 313 | 23 | 11 | 18 / 5 / 0 | 0.217 |
| Monthly reference | 750 | 34 | 0 | 34 / 0 / 0 | 0 |

The extra 63 visits (+25.2%) detected six additional closed episodes. Three of the 17 detections shared with the fixed plan came earlier. Both conditional medians were zero. For SN 78 alone, the two fixed checks missed July and October–November. June's 69.8785% triggered the July check, which saw 85.9439% at lag zero. September's 47.1348% did not trigger October. That second episode was still missed. The whole-year three-calendar exercise has 50 episodes and uses another window.

### Same workload comparison

Keep the two fixed checks per ID. Assign the same 32 July and 31 October follow-ups uniformly without replacement across the 125 IDs, independently between dates. If a fixed check detects an episode, its miss probability is zero. Otherwise multiply (1 − visits / 125) for each follow-up month contained in the episode. Sum those probabilities for an expected 14.72 missed episodes. This is the exact expectation under the stated allocation, with no simulated stake readings. It is neither an observed third schedule nor a significance test. Differences do not establish the same performance in another period.

### Next review

The December snapshot contained 137 IDs. The rule proposes 33 additional readings on 15 January 2027, of which 30 were in the complete test panel. This broader operational list is unscored. ID 78 is below the band. All 33 IDs receive the same treatment. There is no risk ranking. No first-quarter data were supplied.

## Reproduce offline

Use Python 3.10+ with assertions enabled. In the extracted evidence directory run `python3 replay.py`. From the full project root run `python3 dist/b/pilot/replay.py`. The script accepts the adjacent archive CSV or the project's evidence directory. It recomputes and compares all generated files byte for byte. Use `--write` only on a working copy to rebuild the four outputs.

- checks.csv contains 750 reference rows with plan flags. For July and October it records the actual earlier trigger input.
- closed-episodes.csv contains all 34 episodes, scheduled detections, lags and equal-workload miss probabilities.
- follow-ups.csv lists the 33 proposed future observations and indicates membership in the historical test panel.
- summary.json contains the two scopes, exact per-month counts, selected raw SN 78 percentages and derived display metrics.
- daily-sample.csv is a separate feasibility check with six aggregate rows. The offline verifier checks spacing, bounds and the shared July value. A fresh source query is optional.

## Daily-scale feasibility and next study

The official [OpenTensor archive guide](https://www.bittensor.com/docs/guides/running-a-node) identifies the shared historical endpoint and its approximate one-request-per-second limit. The [SDK migration reference](https://www.bittensor.com/docs/migration) describes block-specific metagraph reads. A separate local environment used bittensor 11.3.15 and the public archive. No paid source, identity service, account or wallet was used.

The July 15 archive block 8,623,139 served as anchor. SN 78 metagraphs were requested in 7,200-block steps. Read the actual UTC timestamp column. These samples are roughly a day apart, not midnight observations on every calendar date. For each snapshot, restrict to active rows with validator permit and positive total_stake.rao. Sum by coldkey, then divide the maximum group weight by total selected weight and multiply by 100. No key values are retained. The six displayed percentages were captured from completed SDK outputs and rounded to six decimal places. The local ceiling of 54 SDK requests stopped the proposed seventh observation. A separate single block availability probe preceded the run. The seventh value is unknown and has not been filled.

The six samples ranged from 85.943908% to 87.274498%. July 15 agrees with the archive to six decimals. All were above 75%. This window was deliberately selected around a known high. There is no bounded episode to score. These points never enter the monthly comparison.

Optional source verification requires network access and a separate environment with `bittensor==11.3.15`. Run `python3 verify_daily.py --online` once from the evidence folder only when appropriate. The script serializes SDK requests, spaces them by at least 1.3 seconds and stops at its cap. It depends on the pinned SDK's transport interface. Availability, rate limits and metadata overhead can prevent a repeat. Do not retry in a loop.

For a prospective study, pre-register the subnet set, selection rule, 75% reference, 60–75% follow-up band and evaluation dates before observing the next period. Take one UTC-pinned daily aggregate per eligible subnet for at least eight weeks, retaining block, timestamp, coverage and the definition of total weight. Use a dedicated endpoint or an agreed research quota. If resources are limited, reduce the predefined subnet set. Compare weekly checks with one extra next-day check when the weekly reading is in band. Include an equally funded random allocation benchmark. Keep an extra boundary day on both sides, identify gaps and censored runs, and report misses, delay in observed days, checkpoint counts and actual RPC use separately. Extend the observation window when few episodes close. Do not infer an hour-by-hour history from monthly or daily snapshots.
