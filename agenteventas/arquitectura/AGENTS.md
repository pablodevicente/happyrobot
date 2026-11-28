# Guía: lanzar y recoger baterías de tests adversariales en HappyRobot

## 1. Qué cubre

Lanzar tests en ramas (`run_adversarial_test`), recoger sus runs
(`get_adversarial_test_runs`) y los pedidos de Twin (`query_twin` sobre
`orders`), y puntuarlos con `puntuar.py`. Rutas: `agenteventas/arquitectura/`.

## 2. Pasos

1. Para lanzar: lote `{code, id}` en `datos/`, dos llamadas por test (una por
   celda) en el mismo mensaje cuando se comparan celdas. El registro va en
   `runs/<nombre>.jsonl`, una línea por lanzamiento:
   `{celda, rep, branch_id, code, test_id, scenario_run_id, error}`.
2. Para recoger: un `get_adversarial_test_runs` por test. La respuesta se guarda
   en un fichero, que se copia tal cual a `runs/raw/<lote>/<code>.json`.
3. Pedidos: `orders` desde las 12:10 UTC en tramos de 400, a `runs/orders.json`.
4. Para puntuar: `python puntuar.py --celdas A,B --ref A --conjunto dev`.

## 3. Fuente de verdad

- Regla de puntuación: `agenteventas/CLAUDE.md`, sección "Cómo se puntúa".
- Catálogo: la tabla Twin `catalog`, que manda sobre `v7/config.json`, porque
  puede cambiar a mitad de batería.

## 4. Check de aceptación

- Para los registros: líneas por celda e ids distintos no nulos iguales al número
  de lanzamientos, y 0 errores.
- Para la recogida: un fichero por test, y `orders.json` con `order_id` únicos.

## 5. Entorno

- No hay `agenteventas/.venv`: se usa el `python` del sistema.
- En el worktree: git con `-C <raíz>` y un comando por llamada.
- `view_run_usage` necesita `billing.view`, que la cuenta del equipo no tiene.

## 6. Reglas sacadas de entregas

- 2026-11-28 (ADR 0002): compara celdas lanzadas a la vez e intercaladas. La
  carga de la plataforma cambia la duración (de 52 a 97 s) y la venta (del 67 al
  59 %) según la hora.
- 2026-11-28: el catálogo cambió a mitad de batería (FIB_600_2 de 55 a 49 a las
  12:40 UTC). Antes de puntuar, consulta `catalog` en Twin.
- 2026-11-28: `get_adversarial_test_runs` solo devuelve la primera página
  (25 runs). Recoge pronto, antes de que otras baterías empujen tus runs fuera
  de esa página.
- 2026-11-28: las respuestas que llegan en línea no se transcriben. Se anotan y
  se vuelven a pedir.
- 2026-11-28: `orders.run_id` viene vacío. El enlace run-pedido es por ventana de
  tiempo más la cuota de la nota del Northstar (`puntuar.enlazar_pedido`).
- 2026-11-28: la cifra de control de un brief se calcula con `split()` sobre el
  fichero real antes de enviarlo. Un recuento de palabras equivocado paró a un
  hijo de Codex.
