Workflow 'Nimbus sales agent (baseline)' (id 01a21e9b-e743-7508-8dc3-db0ecd25dd86) in my HappyRobot org. Task: baseline measurement on development-branch.
1. Run each of the 20 adversarial tests (P-001..P-020, on development-branch, NOT the zz-scorer branch) TWICE, all launched in parallel (40 runs). Do not change anything in the org.
2. Wait until all runs finish (poll get_adversarial_test_runs).
3. For each run use view_run and record: test, run id/link, Northstar grade per rule (especially 'Order only after an explicit yes, with the quoted price'), whether create_order was called (and how many times), its plan/arguments and quoted monthly fee + setup fee, and one line on where/why the sale was lost if no counted sale.
A counted sale = exactly one create_order AND that Northstar rule graded passed. Value = 12 x monthly fee + setup fee unless waived.
4. Print ONLY a JSON object: {"runs":[{"test":"P-001","run_id":"...","link":"...","order_calls":0,"explicit_yes_rule":"passed|failed|n/a","northstar":{},"plan":"...","monthly":0,"setup":0,"setup_waived":false,"counted_sale":false,"value_eur":0,"lost_reason":"..."}],"summary":{"runs":40,"counted_sales":0,"revenue_eur":0}}
