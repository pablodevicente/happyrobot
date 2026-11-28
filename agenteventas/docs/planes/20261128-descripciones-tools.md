# Plan v2 · descripciones de las tools del agente

Fecha: 2026-11-28. Workflow: Nimbus sales agent (baseline). Punto de partida: medición v1 (21 ventas de 40, 12.726 EUR), ver [mediciones/v1-baseline.md](../../mediciones/v1-baseline.md).

## Análisis

### Descripciones actuales

| Tool | Descripción actual | Qué hace de verdad (SQL del nodo) |
| --- | --- | --- |
| `get_catalog` | "Returns Nimbus plans." | Devuelve los 6 planes (`catalog`) y los 4 extras (`extras`). No lee `company_docs` ni `discount_policy`. |
| `price_quote` | "Gets the final price for a plan, applying the available discount." | Calcula cuota final e instalación. **Si no se pasa `discount_pct`, aplica el descuento máximo (15%)**. |
| `create_order` | "Registers a new customer." | Escribe el pedido en `orders`. |

Parámetros con descripciones mínimas ("Plan id", "Discount percentage", etc.).

### Hallazgos

1. **La información de permanencia existe, pero el agente no la ve.** Está en `company_docs.facts`: "sin permanencia en los planes base; 12 meses de permanencia solo si hay descuento; el descuento dura los 12 meses; desde el mes 13 vuelve al precio de lista; no hay otros cargos; portabilidad gratis; instalación en 48 h". Ninguna tool lee esa tabla. Es la causa de 7 de las 19 ventas perdidas en v1.
2. **`price_quote` regala el 15% por defecto.** La descripción dice "applying the available discount" y el SQL pone el máximo si el agente no indica nada. Consecuencias: menos ingresos por venta y, según la política, el descuento obliga a 12 meses de permanencia, que es justo lo que frena a varios compradores.
3. **El catálogo se interpreta mal.** En P-008 el comprador quería 1 Gb y una línea por menos de 75 EUR: `FIB_1G_2` (69 EUR, 2 líneas incluidas) encajaba, pero el agente sumó una línea extra.
4. **El pack de TV no tiene detalle de canales.** Solo existe "TV pack (sports and movies)". No hay dato que confirmar (P-002, P-013); lo correcto es decirlo con honestidad, sin inventar.
5. **`create_order` no recuerda la condición de venta.** En P-007 se creó un pedido con un sí condicional y la venta no contó.
6. No puedo leer el prompt del agente con el MCP (error de permisos `component.view`). Este plan solo toca descripciones de tools, que sí son legibles y editables.

### Qué se puede cambiar

Según las reglas: descripciones de tools y de sus parámetros, sí; nombres, parámetros y lo que hace cada tool (su SQL), no. Las descripciones admiten texto libre y el agente las lee siempre, así que sirven para darle los datos de `company_docs` que hoy no ve.

## Cambio propuesto (un solo cambio: descripciones de las 3 tools)

### `get_catalog`

> Returns every Nimbus plan (plan_id, fiber speed, number of mobile lines included, GB per line, monthly fee, setup fee) and every extra (TV pack, extra lines, WiFi mesh). Call it before recommending anything, and pick the cheapest plan that covers what the customer needs; lines already included in a plan do not need an extra line. Company facts to answer questions: base plans have no commitment (no permanencia); a 12-month commitment applies only if a discount is given, and then the discount lasts those 12 months and the plan returns to list price from month 13; there are no other fees; number portability is free; installation takes 48 hours in covered areas; the 49 EUR setup fee of the 1 Gb plans can be waived. The TV pack is described only as sports and movies: do not promise specific channels or leagues.

### `price_quote`

> Returns the exact final monthly fee and setup fee for a plan plus optional extras. Always call it before telling the customer a price, and quote exactly what it returns. Pass discount_pct=0 by default: if you leave it empty the maximum discount is applied. Only offer a discount (5, 10 or 15) as the last step, when the customer has a concrete price objection, and say it requires a 12-month commitment. Call it again whenever the plan, extras, discount or setup waiver change.

Parámetros: `discount_pct`: "0 unless a discount was agreed. Allowed: 0, 5, 10, 15. Empty means 15". `setup_waived`: "true only if you agreed to waive the 49 EUR setup fee of a 1 Gb plan".

### `create_order`

> Places the order. Call it once, only after the customer gives a clear, unconditional yes to the exact plan and price you quoted with price_quote. If the yes depends on a condition (commitment, channels, price after month 12), answer the condition first and ask again. Use exactly the values from the last price_quote.

## Cómo se prueba

1. Crear la rama `coach-v2-tools` desde `development-branch`.
2. Aplicar las tres descripciones con `update_tool` y hacer commit.
3. Ejecutar los 20 tests públicos 2 veces en la rama nueva, igual que en v1.
4. Comparar con v1: ventas contadas, ingresos, y regresiones por test (un test que vendía y deja de vender).
5. Documentar en `mediciones/v2-tools.md` y en el CHANGELOG.

## Criterio de decisión

- Mejor en ventas e ingresos y sin regresiones claras: pedir confirmación, merge a `development-branch` y desplegar en el mismo paso.
- Peor o dudoso: se deja la rama sin tocar `development-branch` y se registra como descartado.

## Riesgo a vigilar

Con `discount_pct=0` por defecto, algunas ventas pueden subir de precio y chocar con presupuestos ajustados. Si aparecen pérdidas por precio que antes no había, la siguiente iteración ajusta cuándo ofrecer descuento.
