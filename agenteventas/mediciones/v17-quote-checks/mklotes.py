import csv, json, collections
rows = list(csv.DictReader(open("runs.tsv", encoding="utf-8"), delimiter="\t"))
assert len(rows) == 120, len(rows)
assert len({r["run_id"] for r in rows}) == 120
groups = {"cand-a": ("cand", 1, 10), "cand-b": ("cand", 11, 20), "base-a": ("base", 1, 10), "base-b": ("base", 11, 20)}
for name, (rama, lo, hi) in groups.items():
    tests = collections.OrderedDict()
    for r in rows:
        n = int(r["id"][2:])
        if r["rama"] == rama and lo <= n <= hi:
            t = tests.setdefault(r["id"], {"id": r["id"], "test_id": r["test_id"], "scenario_run_ids": {}})
            t["scenario_run_ids"][r["rep"]] = r["run_id"]
    lote = sorted(tests.values(), key=lambda t: t["id"])
    assert all(len(t["scenario_run_ids"]) == 3 for t in lote)
    json.dump(lote, open(f"lote-{name}.json", "w", encoding="utf-8"), indent=1)
    print(name, len(lote), "tests", sum(len(t["scenario_run_ids"]) for t in lote), "runs")
