# CHANGELOG · Team 06

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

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
