# HackQuest submission copy | Thronewatch

**Project:** Thronewatch  
**Track:** 2 — Bittensor Developer Tools & Infrastructure  
**Creator:** Andris Zābelis  
**Working demo:** https://thronewatch-peer-jury.epicaster64.chatgpt.site/
**Demo video:** https://thronewatch-peer-jury.epicaster64.chatgpt.site/media/Thronewatch-Demo-v11-EN.mp4

## Project overview

Thronewatch helps Bittensor subnet reporting teams turn historical validator stake data into a monitoring decision: which subnet should we look at again, and when? In a retrospective July–December 2026 replay across 125 archive slots, with episode boundaries restricted to the same subnet generation, fixed quarterly checks found 12 of 24 closed concentration episodes in 250 checks. The targeted follow-up rule found 18 in 313 checks. With the same 63 extra checks, a uniformly randomized schedule would detect an expected 13.776 of 24 episodes on this same historical archive; that is an analytical comparator, not a prospective test. The gain persists when restricting to 104 slots that did not change generation (11 vs. 15 of 21 episodes). Reviewers can replay both schedules, inspect the evidence and open a separate 3D explorer for deeper analysis. The demo describes observed stake shares. It does not predict changes or rate network safety.

## Live demo opening

> My master’s research asks what a single concentration measure can miss. On subnet 53, the largest group’s stake share barely changed, but the second-largest group’s share nearly doubled. Thronewatch lets you see it for yourself and test when an extra check would have made a difference.

Open the main demo (B) and start on **Behind the Crown**, then select **Test an extra monthly check**. Use **Explore in 3D** if the jury wants to inspect the data further.

## Short pitch and adoption plan

The free site shows one measurable monitoring decision. **Operator Weekly** is the proposed commercial next step, not a conclusion of the historical concentration replay. Start with one fixed-fee audit for a Bittensor subnet operator: one validator team, one task type and one 30-day registration cohort. Pair seven-day registration outcomes with the validator team's first-submission and first-evaluation records. The operator decides whether to attract more qualified miners or fix an evaluation delay first. Use existing channels and invite miners only when demand and evaluation capacity are confirmed and qualified submissions are below target. Consider a subscription only if the operator pays for a follow-on period. The offline retention analyzer and decision workbook use synthetic examples; no customer, validated price or paid agreement is claimed.

## Prior work disclosure (paste into the form)

Prior work includes my master’s research, the original Thronewatch prototype and cube concept, Bittensor SDK data collection, concentration calculations and historical datasets. The hackathon additions are the guided monitoring replay, targeted follow-up rule, generation-aware episode comparison, paired stake-share walkthrough, and reproducible evidence package. The N50/K display applies prior research in the optional 3D explorer. Operator Weekly is a proposed commercial extension illustrated with synthetic examples. AI assistance was used for implementation, design, documentation and synthetic narration.

## Before submitting

- Confirm authorship and data rights, choose a license for the repository, and publish the prepared project source to an open-source GitHub repository. Paste the actual GitHub URL into HackQuest.
- Use Thronewatch-Demo-v11-EN.mp4 or the live v12 walkthrough. The video is also available on the demo page. The older v10 recording gives superseded totals. Test repository, demo and video links while signed out.
- Verify Track 2 and paste the prior-work disclosure into the form as well as retaining it in the README.
- Final submission closes **19 January 2027, 17:59 Latvia (15:59 UTC)**. Check your [official HackQuest dashboard](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon) for your account’s submission controls.
