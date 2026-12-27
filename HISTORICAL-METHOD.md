# Historical sources and measures

> **v11 correction:** This page documents legacy slot-level archives. The corrected headline comparison separates generations; see [Generation-aware replay](GENERATION-AUDIT.md). Do not use the legacy slot counts as counts of continuous subnet histories.

## Reproduce the evidence

Run these checks from the extracted project directory without Python's optimization flag.

```sh
python3 dist/b/evidence/verify.py
```

Alternatively, extract the in-app evidence ZIP and run `python3 verify.py` inside it. The verifier checks the underlying data, every episode and calendar flag, the ABC totals, weights, indices and selection sensitivity. It uses rational arithmetic. An optional independent source check is available if you already hold the original archive.

```sh
python3 verify_raw.py /path/to/thronewatch-v3.3.zip
```

The optional script opens only the member ending in `examples/validators_six_subnets.csv`. The original ZIP and participant keys are excluded from the package.

| Evidence file | Scope and interpretation |
|---|---|
| `thronewatch-archive-audit.csv` | 1,671 monthly top-share rows for 138 unique subnet IDs. Input from the supplied Finney history export, identified as `docs/live/history_lab.html`. |
| `episodes.csv` | All 50 closed episodes, first and last high readings, peak, adjacent observations and three flags. Filter `miss_mar`, `miss_jan` or `miss_feb` to 1 to recover the selected omissions. |
| `group-weights.csv` | Descending aggregate group weights in rao for each selection, subnet and day. Rank is local to each distribution. It cannot be used to track a group across dates. |
| `snapshots.csv` | 60 shared subnet-date pairs, two inclusion rules, block numbers, indices and sensitivity flags. Shares are percentages. The archive discrepancy is in percentage points. |
| `thronewatch-network.csv` and per-ID files | Atlas downloads for the network, 138 individual archive series and six extended histories. Values are rounded to two decimals. Use the audit CSV for the full-precision analysis. |

### Between Quarters

Each date is the 15th of the month in UTC, from December 2025 through December 2026. We use the 125 IDs with all 13 observations for this exercise. A closed episode contains consecutive observations at or above 75% with an observed lower reading immediately before and after. Runs touching either endpoint are excluded. This gives 50 episodes across 39 IDs. The December 2025 observation is a baseline.

All calendars use the same events and four 2026 dates. March, June, September and December miss 23. January, April, July and October miss 22. February, May, August and November miss 23. An episode is missed if none of its high readings falls on a selected date. A single selected high reading counts as detection even if other readings in the episode were missed. The three schedules share the same underlying history. Their results cannot establish a universal miss rate.

### Behind the Crown

The six-subnet input consists of 2,187 rows for SN 1, 2, 53, 72, 86 and 128 from February 2025 to September 2026. Of 112 observed subnet-months, 111 contain positive active validator weight. Ten dates per ID overlap the broad archive. Only these 60 comparisons include downloadable distributions under both rules. The active top share agrees with the broad archive to two decimal places for each shared row. The maximum unrounded discrepancy is below 0.000052 percentage points.

For each subnet and date, select rows with a validator permit and positive `total_stake_rao`. The active selection also requires `active=1`. Sum this weight by coldkey before ranking. For group weights w and total W, let s = w / W. Report 100 × s as a percentage.

- **HHI** is the sum of squared shares s on the 0–1 scale.
- **Gini** sums absolute differences between all ordered pairs of shares and divides by twice the group count. It covers observed positive weights.
- **N50 and N75** are the minimum number of descending shares whose sum reaches at least 0.50 or 0.75. Equality counts. The thresholds answer different descriptive questions.
- **N50/K** divides N50 by the count K of positive active validator coldkey groups in the same distribution. It is displayed as a percentage with the numerator and denominator. For SN53 the ratio is 2/13 (15.38%) on April 15 and 2/11 (18.18%) on June 15; the absolute N50 remains 2. A higher ratio can reflect a smaller denominator and is not evidence of improved safety. This implements the research recommendation in Table 3.3, question 6, without estimating attack probability. Missing distribution data is not imputed.
- **Pyramid geometry** uses area for share. Each boundary’s distance from the tip equals the total height times the square root of the cumulative stake fraction. Both triangles share the same dimensions. The base combines ranks three and below.

The SN 53 comparison uses April 15 and June 15, 2026. The 0.49 percentage point difference uses unrounded data. Rounded endpoints can give a different subtraction. In the detailed study, SN 86 on August 15 has a 94.07% largest share under the active rule and 53.67% under the broader permit rule. Across 60 shared rows, inclusion changes the 75% top-share classification once and N50 five times.

### ABC and historical atlas

Take the median top share across IDs on each date. The endpoint difference is +17.10 percentage points using all 128 initial and 137 final observations. Restricting both dates to 127 shared IDs gives +16.13 points. Computing each ID's change first, then taking the median of those changes, gives +12.20 points. The review queue includes 128 IDs with at least ten readings. Of these, 33 were strictly above the same month's full cross-sectional median at least ten times. Missing observations do not count.

Use the directory to open a specific subnet. The Trend, 3D Cube and 3D Pyramid views remain available. The atlas pyramid counts subnets by top-share band. The two guided pyramids show weights inside one subnet.

## Limits and submission scope

A coldkey group is an observed grouping of stake. It does not establish independent ownership. Monthly readings cannot establish continuous duration, cause or safety. The 75% line is an example for reporting. Active versus permit results describe sensitivity to a filter. Only the six selected IDs have distribution evidence. Do not infer HHI or N50 for other IDs from their largest share.

The supplied historical data and earlier atlas are prior work. The guided calendar comparison, paired distribution view, selection checks and reproducible evidence workflow are the additions in this package. Document actual development dates and ownership before submitting. The archive analysis makes no claims of real-time monitoring, adoption or measured time savings.

