"""Check de aceptación del lote base-a: filas, ids frente al lote, filas por rep y ventas y euros por rep."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

DIR = Path(__file__).resolve().parent
lote = json.loads((DIR / "lote-base-a.json").read_text(encoding="utf-8"))
raw = (DIR / "resultado-base-a.tsv").read_bytes()
bom = raw.startswith(b"\xef\xbb\xbf")
rows = list(csv.DictReader(raw.decode("utf-8").splitlines(), delimiter="\t"))

def a(s):
    return s.encode("ascii", "replace").decode("ascii")

print("BOM:", "si" if bom else "no")
print("filas:", len(rows))
for r in rows:
    print(a("\t".join([r["id"], r["rep"], r["run_id"], r["order_calls"], r["quote_calls"], r["plan_y_extras"],
                       r["fee_pedido"], r["northstar"], r["venta_contada"], r["valor_eur"], r["errores"]])))

ids_lote = {t["id"] for t in lote}
ids_tsv = {r["id"] for r in rows}
print("ids lote:", len(ids_lote), "ids tsv:", len(ids_tsv))
print("ids que faltan:", sorted(ids_lote - ids_tsv), "ids de mas:", sorted(ids_tsv - ids_lote))

por_test = Counter(r["id"] for r in rows)
mal = {k: v for k, v in por_test.items() if v != 3}
print("tests sin 3 filas:", mal if mal else "ninguno")
sin_terminar = [r for r in rows if "sin terminar" in r["nota"]]
print("sin terminar:", len(sin_terminar))

reps = Counter(r["rep"] for r in rows)
ventas = defaultdict(int)
euros = defaultdict(int)
for r in rows:
    if r["venta_contada"] == "si":
        ventas[r["rep"]] += 1
        euros[r["rep"]] += int(r["valor_eur"])
for rep in sorted(reps):
    print(f"rep {rep}: filas {reps[rep]} ventas {ventas[rep]} euros {euros[rep]}")
print(f"total: ventas {sum(ventas.values())} euros {sum(euros.values())}")

ok = not bom and len(rows) == 30 and not mal and ids_lote == ids_tsv
print("CHECK:", "OK" if ok else "FALLO")
sys.exit(0 if ok else 1)
