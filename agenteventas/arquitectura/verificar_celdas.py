"""Comprueba la estructura y los literales de las celdas del experimento."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
source = json.loads((ROOT / "v7/config.json").read_text(encoding="utf-8"))["herramientas"]
names = {k: {p["name"] for p in v["parameters"]} for k, v in source.items()}
literals = ("MOB_1", "FIB_300", "FIB_600_1", "FIB_600_2", "FIB_1G_2", "FIB_1G_4", "TV_PACK", "LINE_30", "LINE_UNL", "MESH", "48 hours", "49", "month 13", "discount_pct", "setup_waived", "create_order", "price_quote", "get_catalog")

def descriptions(tools):
    return "\n".join([v["description"] + "\n" + "\n".join(v.get("parameters", {}).values()) for v in tools.values()])

def reference():
    return {k: {"description": v["description"], "parameters": {p["name"]: p["description"] for p in v["parameters"]}} for k, v in source.items()}

def check(label, prompt, tools, errors):
    desc = descriptions(tools)
    if set(tools) != set(names):
        errors.append("tool names")
    for name in set(tools) & set(names):
        if set(tools[name].get("parameters", {})) != names[name]:
            errors.append(name + " parameters")
    missing = [s for s in literals if s not in prompt + "\n" + desc]
    if missing:
        errors.append("missing " + ",".join(missing))
    if label == "v7" and len(prompt.split()) != 2828:
        errors.append("baseline != 2828")
    print(f"{label:<6} | {len(prompt.split()):>15} | {len(desc.split()):>19} | " + ("FALLO: " + "; ".join(errors) if errors else "OK"))
    return bool(errors)

print("celda  | palabras prompt | palabras descripciones | resultado")
print("-------+-----------------+---------------------+----------")
failed = check("v7", (ROOT / "v7/prompt.md").read_text(encoding="utf-8"), reference(), [])
for i in range(1, 7):
    label = f"C{i:02}"
    folder = ROOT / "celdas" / label
    errors = ["missing " + name for name in ("prompt.md", "herramientas.json", "notas.md") if not (folder / name).is_file()]
    try:
        prompt = (folder / "prompt.md").read_text(encoding="utf-8")
        tools = json.loads((folder / "herramientas.json").read_text(encoding="utf-8"))
        failed |= check(label, prompt, tools, errors)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"{label:<6} | {'-':>15} | {'-':>19} | FALLO: {type(exc).__name__}: {exc}")
        failed = True
raise SystemExit(1 if failed else 0)
