# Thronewatch | Bittensor Finney Stake Atlas

**2026 Bittensor Global Hackathon · Track 2: Bittensor Developer Tools & Infrastructure**  
Project lead: Andris Zābelis

Thronewatch helps subnet reporting teams decide **which subnet to check again and when**. It compares reporting schedules against historical validator stake and provides the evidence needed to reproduce the comparison. It is not a live alerting service, ownership registry, safety rating, or forecast.

**[Open the hosted demo](https://thronewatch-peer-jury.epicaster64.chatgpt.site/) · [Watch the 69-second demo video](https://thronewatch-peer-jury.epicaster64.chatgpt.site/media/Thronewatch-Demo-v11-EN.mp4).** You can also run this repository locally. The default view (B) opens the guided walkthrough. Choose **Explore in 3D (optional)** for the separate interactive cube (A), then return to the main demo whenever you like.

## Run locally

Clone this repository (or extract the release ZIP) and open a terminal in the folder containing this README. Use Python 3.10+ and a browser with JavaScript enabled.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open **http://127.0.0.1:8000/**. On Windows, use `py -3` in place of `python3`. Use the HTTP address rather than opening the HTML inside a chat preview or as a local file. No build, external requests or API keys are needed for the static demo. For static deployment, serve `dist/` from the web origin root.

## Judge walkthrough

1. **Behind the Crown:** in SN 53, the largest group barely changes between April and June 2026 (34.32% to 34.82%), while the second-largest share rises from 16.38% to 31.73%. These are ranks, not tracked owners. Compare HHI, Gini and N50.
2. **When should we check again?** Compare a fixed schedule with one that adds a next-month follow-up after an observed share in the 60% to below 75% band. Expand the workload comparison.
3. **Between Quarters:** reveal SN 22’s monthly readings to see the otherwise-missed July episode within one subnet generation.
4. **Explore in 3D (optional):** rotate and zoom the cube, select a subnet and inspect actual values. Detailed metrics are available only where distribution data exists. N50/K is displayed as a percentage of the observed active coldkey groups, with both raw counts. For SN53, N50 remains 2 while K falls from 13 to 11: 15.38% to 18.18%. HHI rises from 0.181 to 0.239. This illustrates the need to keep the measurement population explicit; the ratio is descriptive, not a safety score.

## Results and coverage

| July–December 2026, 125 archive slots with episodes split by generation | Checks | Of 24 observed closed episodes, detected |
|---|---:|---:|
| Fixed quarterly | 250 | 12 |
| Quarterly + targeted follow-ups | 313 | 18 |
| Monthly reference | 750 | 24 |

That is six additional episodes detected for 63 extra checks, about 25% more checks. This is a retrospective replay, not an estimate of future performance. The 60–75% band and 75% episode line are illustrative. A closed episode is a run at or above 75%, bounded by lower monthly observations within the same registration. See the [generation audit](GENERATION-AUDIT.md). Data cannot establish what happened between readings.

**Equal-budget benchmark:** keeping the same 250 fixed checks, uniformly selecting 32 additional July slots and 31 October slots from the same 125 eligible slots (without replacement within each month) would yield an expected **13.776/24** detections, compared with the targeted rule’s **18/24**. Five previously missed episodes were reachable in July and two in October; the sets are disjoint. The exact expectation is 12 + (32 × 5 + 31 × 2)/125. See the [episode ledger](dist/b/generations/generation-split-episodes.csv). This is an analytical expectation on the same historical data, not a held-out test or evidence of prospective superiority.

The archive contains 1,671 readings across 13 monthly dates, covering 138 distinct subnet IDs overall and 137 on the December 2026 observation date. Historical group distributions and corresponding HHI, Gini and N50 are available for six studied subnets (SN 1, 2, 53, 72, 86 and 128); other histories have only the largest group share. The 3D explorer separately includes a **saved** 141 non-root registered ID roster from Finney block 9,769,574 and saved spot checks for SN 139–141 at block 9,769,579. Neither is a current roster or historical backfill. Coldkey groups do not establish ownership.

The next proposed check is **SN 86 on 15 January 2027**. Its December recorded share was 63.89%; no January value is known and the demo does not schedule anything. Verify that the January registration is the same before comparing.

## Verify the numbers

```sh
python3 check_release.py
python3 check_pilot.py
python3 check_reader.py
python3 operator-pilot/check_retention.py
python3 dist/b/generations/replay_generations.py --verify
python3 dist/b/evidence/verify.py
```

These checks work offline. For details, see [historical methodology](HISTORICAL-METHOD.md) and [generation-aware monitoring methodology](dist/b/generations/METHOD.md). The optional `verify_raw.py` compares the six-subnet aggregates to an original export already held by the reviewer; the private original ZIP is not included.

To read a fresh finalized Finney block for SN 78, SN 53 and SN 86 locally, follow the [reader guide](dist/b/readings/guide.md). This optional Python 3.12 workflow uses the official Bittensor SDK, public read-only data, no wallet and no background polling. The hosted demo presents only saved readings.

## Commercial next step: Operator Weekly

The monitoring replay above is the hackathon's measured result. **Operator Weekly** is a separate, proposed paid pilot, not a feature validated by the replay. One subnet operator, one validator team and one 30-day registration cohort would be enough to test whether operators can decide to recruit more qualified miners or fix delays in first evaluation.

The [operator pilot](OPERATOR-PILOT.md) sets out the offer and the evidence gate for a subscription. An [offline prototype](operator-pilot/README.md) computes seven-day retention from synthetic examples. The [example decision workbook](operator-pilot/Thronewatch-Operator-Weekly.xlsx) uses six synthetic scenarios and illustrates how an operator would interpret the additional validator data. No live cohort, operator agreement, or revenue is claimed.

## Prior work and hackathon scope

Prior work includes my master’s research, the original Thronewatch prototype and cube concept, Bittensor SDK data collection, concentration calculations and historical datasets. The hackathon additions are the guided monitoring replay, targeted follow-up rule, generation-aware episode comparison, paired stake-share walkthrough, and reproducible evidence package. The N50/K display applies prior research in the optional 3D explorer. Operator Weekly is a proposed commercial extension illustrated with synthetic examples. AI assistance was used for implementation, design, documentation and synthetic narration. Original participant data, wallet details and private research material are not bundled.

The [official event page](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon) requires disclosure of prior work in both the README and submission form. See the [submission copy](SUBMISSION.md). The historical source exports are described in [historical methodology](HISTORICAL-METHOD.md); only aggregate evidence and public chain metadata are included.
