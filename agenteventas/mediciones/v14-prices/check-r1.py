import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "runs-r1.jsonl"
lines = 0
codes = set()
run_ids = set()
errors = 0
with open(path, encoding="utf-8") as fh:
    for raw in fh:
        raw = raw.strip()
        if not raw:
            continue
        rec = json.loads(raw)
        lines += 1
        codes.add(rec["code"])
        if rec.get("scenario_run_id"):
            run_ids.add(rec["scenario_run_id"])
        if rec.get("error") is not None:
            errors += 1
print("lineas: %d" % lines)
print("codigos distintos: %d" % len(codes))
print("scenario_run_id distintos no nulos: %d" % len(run_ids))
print("errores: %d" % errors)
