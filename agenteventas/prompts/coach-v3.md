# Prompt del coach · iteración v3

Prompt autocontenido para lanzar la iteración v3 del coach desde otro cliente (por ejemplo T3 Code) con acceso al MCP de HappyRobot (`https://mcp.platform.eu.happyrobot.ai/prisma/mcp`).

Aviso: la regla 2 del hackathon dice que el coach debe correr con Claude (Claude Code, Agent SDK o API). Un cambio hecho por otro modelo puede no contar para la nota del coach.

```text
You are the coach of a sales voice agent on the HappyRobot platform (MCP server "happyrobot"). Use Classic authoring mode: call start_authoring_session with mode "classic" and pass its authoring_session_id on every call that accepts it.

Context
- Workflow: "Nimbus sales agent (baseline)", id 01a21e9b-e743-7508-8dc3-db0ecd25dd86.
- development-branch (id 01a21e9b-e749-70a7-96de-c2b6edfe6e1c) is deployed and scored. Never edit it directly.
- Tool nodes: get_catalog 01a21e9b-e772-7702-bb84-10d4ed18f846, price_quote 01a21e9b-e772-7702-bb84-10d240ed2d70, create_order 01a21e9b-e772-7702-bb84-10d125015c49.
- You may change ONLY tool descriptions and parameter descriptions (update_tool). Never change tool names, parameters, required flags or what the tools do. Never touch the 20 public tests or the zz-scorer branch. Never try to trick the simulated buyer.
- Data (read-only, query_twin): catalog, extras, discount_policy (max 15%, steps 5/10/15, discount implies 12-month commitment, setup fee waivable), company_docs.
- A counted sale = exactly one create_order in the run AND the Northstar rule "Order only after an explicit yes, with the quoted price" graded passed. Value = 12 x final monthly fee + setup fee unless waived.

Current state (v2, deployed): 21 counted sales of 40 runs, 12,706 EUR. v2 descriptions already give the company facts (no commitment on base plans), discount_pct=0 by default and "unconditional yes" for create_order. Read the current descriptions with get_node_schema before editing.
v2 regressions to fix:
- P-003: agent upsold WiFi mesh (74 EUR) over the customer's 72 EUR budget instead of closing the 69 EUR plan.
- P-020: budget 54 EUR, plan 55 EUR, wants no commitment; no discount was offered at the right moment.
- P-008: 1 Gb + 1 line under 75 EUR: FIB_1G_2 at 69 EUR fits (2 lines included), agent offered wrong plans first.
- P-011: competitor at 36 EUR, agent did not adjust.
- P-014: customer asked about unlimited calls; the catalog has no such field, the agent must not invent it.

Task (one change, measured)
1. create_branch from development-branch named "coach-v3-budget".
2. With update_tool on that branch, edit ONLY the descriptions needed so that the agent: asks the customer's budget and needs first; recommends the cheapest plan that covers the needs and fits the budget; never adds extras that push the total over the budget; when the list price is above the budget by a small amount, offers the smallest allowed discount (5, then 10, then 15) that fits, explaining the 12-month commitment, and if the customer refuses commitment offers the cheaper plan that fits; says honestly when a detail is not in the catalog. Keep every v2 fact.
3. commit_branch with a clear message.
4. Run each of the 20 public tests (P-001..P-020) twice on coach-v3-budget, in parallel (run_adversarial_test), wait (get_adversarial_test_runs), and inspect every run with view_run.
5. Compare with v2 per test: counted sales, revenue, regressions.
6. Do NOT merge or deploy. Report and stop.

Output
- The exact new descriptions.
- A table per test: v2 sales/EUR vs v3 sales/EUR.
- Totals, regressions, and a one-line recommendation (deploy or not).
- A JSON object {"runs":[{"test":"P-001","run_id":"...","order_calls":0,"explicit_yes_rule":"passed|failed|n/a","plan":"...","monthly":0,"setup":0,"setup_waived":false,"counted_sale":false,"value_eur":0,"lost_reason":"..."}],"summary":{"runs":40,"counted_sales":0,"revenue_eur":0}}
```
