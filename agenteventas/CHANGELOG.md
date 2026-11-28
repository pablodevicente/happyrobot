# CHANGELOG · Team 06

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

## v3-budget · 11:30 · rolled back (not merged)
made by:  coach (change and measurement, Claude via the HappyRobot MCP)
evidence: v2 regressions P-003 (mesh upsold over a 72 EUR budget), P-020 (55 EUR plan, 54 budget, no discount offered), P-008, P-011, P-014. Report: mediciones/v3-budget.md, raw data mediciones/v3-budget.json
change:   descriptions of get_catalog (ask needs and budget first, cheapest plan that fits, no extras over budget, say honestly when a detail is not in the catalog) and price_quote (smallest discount step 5/10/15 that fits a concrete price objection, explain the 12-month commitment, cheaper plan if commitment refused), on branch coach-v3-budget forked from v2
result:   public set 21 -> 17 sales, 12,706 -> 10,981 EUR, over 2 runs per test. Improved P-020 (0 -> 2), P-001, P-003. Regressions P-006, P-010, P-011, P-004, P-009, P-017 (three orders on a conditional yes). Worse than v2 and far below the deployed prompt rewrite (v3), so the branch is left unmerged.

## v7 · 12:27 · deployed
made by:  coach (change); merged as the team's shared baseline at the team's request, before its measurement finished
evidence: Claude Haiku 5.5 on the v5 prompt: turns over three sentences in 8 of 72 private runs and 5 of 64 original private runs; 3 orders on a yes that carried a condition or question, and PR-025 ("Yes, as long as there is no minimum commitment period") ordered on by every model tested; in the official 10:45 pass P-010 asked twice whether 42 EUR could go up later, got no answer and four "would you like to go ahead", and did not buy; PR-051 and PR-085 asked for the decision three or four times on one unanswered request.
change:   four prompt edits on branch coach-v7-haiku: every turn at most two sentences (one that answers, one that asks); a yes with a condition or question is not a yes, answer it and order only on the next plain yes; direct answer to "will the price go up later" (normal price, not a promotion; only a discounted price changes, at month 13); never ask for the decision again without a new answer, and after two rounds with nothing true to add offer a callback and end.
result:   pending: public set 20 x 3 and private mutation tests 36 x 2 are running on this version; reference is v6 on the same model (public 27 of 40 and 16,919 EUR; private 68 of 72). Rolled back to v6 if it comes in below. PR #8 coach-v7-haiku -> development-branch, merged commit 51eabe7, deployment 01a221e7-fd88 on development.

## v6 · 12:23 · deployed
made by:  coach (comparison and measurement); the switch was decided by the team on the coach's evidence
evidence: the model the agent started on kept breaking rules the prompt already states. On the 36 private mutation tests it said a price for a combination its last quote did not cover in 9 of 72 runs, 4 of which became orders worth zero, even after two prompt rounds aimed at exactly that (branch coach-v6-order-checks, not merged: public 26 to 28 of 40, no gain). Seven models were then run on the unchanged v5 prompt. GPT-6.1 Sol without reasoning never replied after the greeting (5 of 5 calls). On the public set (20 x 2) the rest tied or lost: GPT-6.1 Terra 29 and 17,337 EUR, Claude Haiku 5.5 27 and 16,919, GPT-6.1 Sol low 26 and 15,963, GPT-6 Sol 24 and 14,706, against 28 and 17,498 for the starting model. On the private mutation tests (36 x 2) Claude Haiku 5.5 passed 68 of 72 (37,428 of 39,600 EUR) and GPT-6.1 Terra 65 of 72, both with zero price or line-count mismatches. On the 64 original private tests Haiku passed 61 of 64.
change:   agent model set to claude-haiku-5-5 on the prompt node; prompt, greeting and tool descriptions unchanged (branch model-claude-haiku-5-5).
result:   public set a tie with v5 (27 vs 28 of 40); private mutation tests 32 of 36 -> 68 of 72 with no mispriced or under-lined order. Known weak spots, addressed in the next version: turns over three sentences in 8 of 72 runs, 3 orders on a conditional yes. PR #7 model-claude-haiku-5-5 -> development-branch, merged commit e2b4578, deployment 01a221e4-c33a on development.

## head-to-head · 12:15 · no change deployed
made by:  coach
evidence: the public leaderboard showed about 9,300 EUR for one pass and about 7,900 EUR for the next. The scorer branches show the first pass ran v3 and the second v5 (v4 was never scored). Read buyer by buyer, 17 of 20 buyers ended the same; the gap is P-010 and P-012 lost in the second pass, where the agent left a question unanswered and repeated "shall I set it up" three or four times. The coach's strict count reproduces the leaderboard within 70 EUR for both passes (9,229 and 7,946).
change:   none. v3, v4 and v5 were run on the 20 public tests three times each in the same sitting.
result:   v3 42 sales and 25,227 EUR (passes from 7,284 to 9,542); v4 36 and 22,612; v5 41 and 25,456 (passes from 8,221 to 8,774) with no order that fails the plan or budget check. v5 kept: it ties v3 on the public set, is steadier, and passes 32 of 36 private mutation tests against 26 for v3. The leaderboard gap was inside normal pass-to-pass variation.

## v5 · 11:42 · deployed
made by:  coach
evidence: 36 new private buyers written in the public template (mediciones/matriz-tests-privados.md), one pass against v3: 26 of 36. In 4 of them (PR-077, 078, 086, 087) the agent ordered a plan with fewer mobile lines than the buyer needed while telling the buyer it had enough, e.g. FIB_1G_2 + LINE_UNL sold as "four unlimited lines". The public set cannot show this. Also: two different prices in one call (PR-066), one English reply to a Spanish speaker (PR-097), "call me later" ended without a spoken callback (PR-096).
change:   prompt on branch coach-v5-line-count: lines included in each plan stated explicitly, each line extra adds exactly one line and can be used once, count before quoting; new table rows for 2 lines without fiber, 300 Mb + 2 lines, 600 Mb + 4 lines and 1 Gb + 5 lines; one total monthly price per quote; reply in the language of the customer's last message; spoken callback then goodbye.
result:   private set 26 -> 32 of 36, 13,314 -> 18,622 EUR of 19,800 (1 run per test); all five line-count tests pass. Public set on the branch, 20 tests x 2: 28 counted sales of 40 and 17,498 EUR, i.e. 8,749 EUR per pass against 7,537 for v3 (3 runs per test). No regressions on the public set; still 0: P-002, P-010, P-011, P-013. No discount given, no order without a clear yes. PR #6 coach-v5-line-count -> development-branch, merged commit 6849ce2, deployment 01a221be-df59 on development.

## v4 · 11:32 · deployed
made by:  coach
evidence: v3 round 3 losses read in the transcripts: P-003b quoted a WiFi mesh nobody asked for and went over budget (74 against 72); P-011 agent conceded "no clear price advantage" against a provider one euro cheaper; P-008 and P-010 agent said it had no ping or upload figure and the buyer left.
change:   three prompt edits on branch coach-v4-objections: MESH only when the buyer asks for WiFi coverage in the call; an answer for "my provider costs a euro or two less" that states what the buyer gets and never concedes; an answer for requests for an exact figure that gives the plan's fiber speed and no-commitment instead of saying a figure is missing.
result:   13 buyers x 3 runs on the branch (39 runs): 21 -> 26 counted sales, 14,116 -> 17,908 EUR against v3 round 3 on the same buyers. Improved P-001 (2 -> 3), P-002 (0 -> 1), P-003 (2 -> 3), P-010 (0 -> 2), P-020 (2 -> 3). Regression P-014 (2 -> 1: the agent pointed out it costs 3 euros more than the buyer pays). Still 0: P-011, P-013. No unrequested mesh, no discount given, no order without a clear yes. PR #3 coach-v4-objections -> development-branch, merged commit 7deffee, deployment 01a221b5-6d41 on development.

## v3 · 11:20 · deployed
made by:  coach (change, three measurement rounds and the fixes between them); merge and deploy by the coach once the result was clearly better
evidence: v2 still sold 21 of 40. Transcripts of 180 runs on the branch showed: no discovery question before the offer (20 of 20 baseline runs), sales lost on questions the company facts answer, discounts and waivers given before any objection, no ask for the decision. Round 1 of the new prompt (60 runs) tied with v2: the agent switched to Spanish in 19 runs, answered "I cannot confirm" to ping, upload and calls questions, sold 1 Gb to a 600 Mb family, and every discount was refused once the 12-month commitment was stated. Round 2 fixed language and hedging (33 sales); round 3 fixed plan choice (36 sales). Report: mediciones/v3-prompt.md
change:   agent prompt rewritten as a call flow and new initial message, on branch coach-v2-prompt-rewrite rebased on v2. Greeting in two sentences ending in a discovery question; plan table by fiber speed and number of lines; price_quote before any price, discount_pct 0 by default and never above 15, setup fee waived only when the buyer objects to it; cheaper equivalent combination before any discount; company facts and direct answers for commitment, fees, installation, WiFi, sport, latency, upload and calls; one answer-then-ask loop per objection; order only on a clear yes, once, with the last quote's values; buyers who need nothing are let go; English unless the buyer changes language. Tool descriptions untouched.
result:   public set 21 of 40 runs and 12,706 EUR (v2, 2 runs per test) -> 36 of 60 runs and 22,612 EUR (v3, 3 runs per test); per pass of 20 buyers 6,353 -> 7,537 EUR. Now 3 of 3: P-004, 006, 007, 009, 012, 015, 016, 017, 018. Regressions against v2: P-010 (0 of 3 in round 3, buyer demands an exact upload figure), P-011 (0 of 3, refuses 37 against the 36 it pays). Still 0: P-002 (football leagues) and P-013 (series channels), which the catalog does not cover. No order without a clear yes, no discount given and no turn over three sentences in round 3. PR #2 coach-v2-prompt-rewrite -> development-branch, merged commit e46ff8, deployment 01a221aa-ac83 on development.

## v2 · 11:15 · deployed
made by:  coach (change and measurement); merge decided by hand
evidence: v1 lost 7 runs because the agent could not answer the commitment question (the facts are in company_docs, which no tool reads), price_quote applied the max 15% discount by default, and 1 order was placed on a conditional yes. Report: mediciones/v2-tools.md
change:   descriptions of get_catalog (company facts: no commitment on base plans, 12 months only with discount, no other fees, portability, installation, TV pack scope), price_quote (discount_pct=0 by default, discount as last step) and create_order (only after an unconditional yes, values from last price_quote), on branch coach-v2-tools
result:   public set 21 -> 21 sales, 12,726 -> 12,706 EUR, over 2 runs per test. Improved P-006, P-007, P-010, P-015, P-016, P-018, P-001. Regressions P-003 (upsell over budget), P-014 (unlimited calls unknown), P-020 (no auto discount, 1 EUR over budget), P-008, P-011. Mixed: the coach recommended not merging; the team chose to deploy it as the base for v3 (keeps the commitment facts). PR #1 coach-v2-tools -> development-branch, merged commit b8b8a69, deployment 01a221a2-e0a4 published on development.

## vN · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · regressions, if any

## v1 · 10:40 · starting agent
made by:  coach
evidence: 40 runs (20 public tests x 2) on development-branch, report in mediciones/v1-baseline.md, raw data in mediciones/v1-baseline.json
result:   21 counted sales of 40 runs, 12,726 EUR. Main losses: buyer asks for the commitment period (permanencia) and the agent cannot answer (7 runs: P-006, P-010, P-012, P-015, P-016, P-018, P-020); TV pack channels/leagues not confirmed (4 runs: P-002, P-013); order on a conditional yes (1 run: P-007); 1 line under 75 EUR not offered (P-008). No real need, expected no-sale: P-001, P-005, P-019.
note:     a third run of the 20 tests (10:28, docs/hallazgos-baseline.md) agrees on the two main causes. P-001 is winnable, not a no-need buyer: it needs Fiber 300 within 35 EUR and bought in that run; in the two runs above it hung up at the greeting.
