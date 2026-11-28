# How we coached Pablo, the Nimbus sales agent

Team 06 · Claude Community x HappyRobot · Madrid, 28 Nov 2026

We studied how good salespeople close, built a test bench that tells a real
improvement from luck, and let a Claude coach iterate against it. Every round
is in `CHANGELOG.md`, including the ones we threw away.

| | |
|---|---|
| Versions built | 20 |
| Rolled back after measuring | 10 |
| Tests in our set | from 20 to 180 |
| Sales training studied | 3 h 21 min |

## 1. Understand the agent before touching it

The coach read the workflow through the HappyRobot MCP, wrote up 36
improvements and found the traps in the tools.

- `price_quote` applied the maximum discount when the discount field was empty.
- `create_order` validated nothing: a wrong plan or price went straight through.
- The facts buyers ask about (commitment, fees, installation) were in the
  company data, but no tool gave them to the agent.

## 2. Study the craft: a sales course, watched by a model

Gemini 2.5 Flash on Vertex AI watched a 3 hour 21 minute sales training by
Alex Hormozi straight from the YouTube video, in 15-minute segments, keeping
every framework, script and number. Four ideas went into the prompt:

- **Discover before you offer.** Learn the need, then make one offer, not a menu.
- **Answer, then ask.** Give the fact that answers the concern and ask for the decision.
- **Concede from the bottom.** The smallest thing that solves the objection; a discount last.
- **"Can you do it for less?"** is a buying question. Name the gap in euros before discounting.

The notes are the model's output and were not checked against the video.

## 3. Fix the tools first (teammates)

Our teammates measured the baseline (21 sales in 40 runs) and adjusted the
tool descriptions, keeping names and parameters as the rules require.
Everything after was built on this.

- `get_catalog` carries the company facts: no commitment on base plans, 12
  months only with a discount, no other fees, free portability, installation
  in 48 hours.
- `price_quote`: pass discount 0 unless deliberately discounting.
- `create_order`: only on an unconditional yes, with the values of the last quote.

They also wrote the first private tests, and later explored reading prices
only from the tools so a catalog change cannot leave stale numbers in the
prompt.

## 4. Build a test bench that can be trusted

Twenty public buyers could not tell us whether a change helped. We grew our
own set in layers, each for a different question.

| Tests | Layer | What it is for |
|---|---|---|
| 64 | Private bank | One expected outcome per buyer, with traps: people who need nothing and must not be sold to |
| 36 | Edge cases | Real buyers pushed to the boundary: budgets one euro off, three and five lines, unrequested extras, a conditional yes |
| 12 + 8 | New situations | Questions the catalog cannot answer, and the competitor, written the minute it appeared |
| 20 | Official buyers | The scoring personas recreated, text identical, so we could run them three times instead of once |
| 20 | Variations | The same buyers with other people, amounts and wording. A win only on the originals is overfitting |

- **Environment:** all tests live on one branch; for each candidate we copy
  it, rebase it onto the candidate and run there, so nothing touches what is
  deployed.
- **Scoring:** sub-agents read every transcript. A sale counts only with one
  order, after an unconditional yes, at the fee of the last quote, for a plan
  that covers the need.
- **Calibration:** our count matched the official board within 100 EUR on
  every pass we checked.

## 5. The main versions

In the format of `CHANGELOG.md`. The other eleven versions are there too.

### v2 · 11:15 · deployed (teammates)
- evidence: 7 baseline runs lost because the agent could not answer the commitment question; maximum discount applied by default.
- change: descriptions of the three tools: company facts, discount 0 by default, order only on a clear yes.
- result: 21 of 40 before and after. Kept as the base: the agent now had the facts.

### v3 · 11:20 · deployed
- evidence: no discovery question before the offer in 20 of 20 runs; discounts and waivers before any objection.
- change: prompt rewritten as a call flow, from the sales study: hard rules, one plan per offer, concession steps, new greeting.
- result: from 21 of 40 runs to 42 of 60 in the head-to-head, about double per pass.

### v5 · 11:42 · deployed
- evidence: 36 new edge-case buyers: 4 orders with fewer lines than the buyer needed, invisible on the public score.
- change: lines included per plan stated; plan table by speed and number of lines; count before quoting.
- result: private set from 26 to 32 of 36, no bad orders.

### v6 · 12:23 · deployed
- evidence: the original model said a price its quote did not cover in 9 of 72 private runs, after two prompt fixes.
- change: model set to Claude Haiku 5.5, chosen from six on the same prompt. Prompt unchanged.
- result: private set from 32 of 36 to 68 of 72, zero mispriced orders.

### v8 · 12:37 · deployed
- evidence: three trap tests failed on every model: order on a conditional yes, fee not equal to the last quote.
- change: tool descriptions: the price is valid only for the extras passed; answer a condition before ordering.
- result: from 41 to 42 of 60, 26,008 EUR; the three traps pass 9 of 9.

### v10 · 13:15 · deployed
- evidence: prompt checked against Anthropic's Haiku 5.5 prompting guide: one recommended text missing, one rule phrased as a ban.
- change: "The rules hold for the whole call"; the missing-detail rule stated positively with its reason.
- result: from 42 to 45 of 60, 28,038 EUR, every pass above the previous best. Measured on all 132 tests.

### 13:15 · market update (event)
A competitor launches at 45 EUR. One plan drops from 55 to 49; maximum
discount from 15% to 10%. Re-score at 13:45.

### v11 · 13:43 · deployed
- evidence: live data checked: our prompt still allowed 15%, now penalised, and recommended a "cheaper" combination that now cost more.
- change: discounts 0, 5 and 10; the stale combination removed; how to answer a competitor's price.
- result: published two minutes before the re-score. First on the board, 8,600 EUR.

### v15 · 14:42 · deployed
- evidence: buyers who could afford the list price refused a discount with a commitment and left; two orders did not match their quote.
- change: compare with what they pay today before any discount; never end the call while the buyer is still asking.
- result: level with v11 on 500 runs; no mismatched order in 280.

### v19 · 15:42 · deployed (final)
- evidence: on a voice call the agent sounded dry: two-sentence turns of bare facts.
- change: one paragraph on tone: contractions, a few warm words that pick up what the customer said, a warm goodbye.
- result: level with v15 on 280 runs. Official pass 14 orders, 8,317 EUR.

## 6. What the bench showed: most of the difference is noise

EUR per pass of the 20 official buyers, on our own copies. The same prompt,
run again, moves by more than most of our changes.

| Version | Passes (EUR) | Official pass on that version |
|---|---|---|
| v11 | 10,995 · 10,107 · 8,307 · 8,078 · 8,522 · 7,394 | 8,600 |
| v12 | 8,677 · 7,814 · 7,466 | |
| v13 | 8,426 · 8,991 · 7,790 | |
| v14 | 10,047 · 8,366 · 7,694 | |
| v15 | 10,107 · 9,410 · 8,113 | 7,400 and 8,402 (our count) |
| v16 | 9,399 · 8,922 · 8,126 | |
| v17 | 8,233 · 8,078 · 8,906 | |
| v18 | 7,658 · 8,222 · 8,198 | |
| v19 | 8,642 · 7,574 · 9,750 | 8,317 |
| v20 | 9,410 · 6,914 · 8,677 | |

- One pass swings by about 1,000 EUR; three passes of an unchanged prompt
  moved by 5,000.
- So every candidate ran three passes on two sets and we stopped merging on
  small gaps. One candidate scored worst on the official buyers and best on
  the variations: a single set would have decided it on a coin flip.
- Ten of twenty versions were rolled back on measurement, each logged with
  its evidence.

## 7. Where we finished

| Official pass | Version live | Orders | EUR |
|---|---|---|---|
| 13:45, new buyers and prices | v11 | 15, one rejected | 8,600 |
| 15:00 | v15 | 13 | 7,400 |
| 15:15 | v15 | 13 | 8,402 by our count |
| 15:30 | v19 | 14 | 8,317 |

- **Not solved:** the agent ends most replies with "shall I set it up?" (a
  rule, removing the conflicting instructions and a worked example all
  failed), and buyers who want a detail the catalog does not hold remain the
  largest block of lost sales.
- **Next:** enforce the order rules in the workflow instead of asking for them
  in the prompt.

Every version: `CHANGELOG.md`. Result files: `mediciones/`.
