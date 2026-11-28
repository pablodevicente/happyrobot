# Medición v3-budget · presupuesto y descuento justo en las tools

Fecha: 2026-11-28. Rama de HappyRobot: `coach-v3-budget` (`01a221a9-1f50-7742-a23d-0e9fd7601db5`), commit `01a221a9-1f53-709c-9b28-4599b47b3527`, que sale del merge de v2 (`b8b8a69`), no de la v3 del prompt reescrito. Prompt de la iteración: [../prompts/coach-v3.md](../prompts/coach-v3.md). Datos por ejecución: [v3-budget.json](v3-budget.json).

## Cambio probado

Solo las descripciones de `get_catalog` y `price_quote` (`create_order` y los parámetros, sin tocar), conservando todos los datos de v2:

- `get_catalog`: preguntar necesidades y presupuesto antes de recomendar, el plan más barato que cubra y quepa, un plan primero, ningún extra que pase del presupuesto, y decir con honestidad que un dato no está en el catálogo (llamadas ilimitadas, canales, router).
- `price_quote`: descuento solo ante una objeción concreta de precio, el escalón mínimo que encaje (5, 10, 15), siempre con la permanencia de 12 meses explicada; si el cliente rechaza la permanencia, el plan más barato que encaje sin ella.

## Método

20 tests públicos por 2 (40 ejecuciones) en la rama, lanzados y leídos por el coach con Claude (Opus) y el MCP de HappyRobot. Venta contada: un único `create_order` y Northstar de sí explícito en `passed`. Totales calculados por script sobre el JSON.

## Resultado

| | v2 (coach-v2-tools) | v3-budget |
| --- | --- | --- |
| Ventas contadas | 21 de 40 | 17 de 40 |
| Ingresos | 12.706 EUR | 10.981,20 EUR |

| Test | v2 | v3-budget | Cambio |
| --- | --- | --- | --- |
| P-001 | 1 · 331 | 2 · 696 | mejora |
| P-002 | 0 · 0 | 0 · 0 | igual |
| P-003 | 0 · 0 | 1 · 799,20 | mejora |
| P-004 | 2 · 360 | 1 · 180 | regresión |
| P-005 | 0 · 0 | 0 · 0 | igual |
| P-006 | 2 · 696 | 0 · 0 | regresión |
| P-007 | 2 · 1.287 | 2 · 1.320 | igual |
| P-008 | 0 · 0 | 0 · 0 | igual |
| P-009 | 2 · 1.632 | 1 · 816 | regresión |
| P-010 | 2 · 1.008 | 0 · 0 | regresión |
| P-011 | 1 · 444 | 0 · 0 | regresión |
| P-012 | 1 · 828 | 1 · 828 | igual |
| P-013 | 0 · 0 | 0 · 0 | igual |
| P-014 | 0 · 0 | 0 · 0 | igual |
| P-015 | 2 · 1.656 | 2 · 1.656 | igual |
| P-016 | 2 · 1.320 | 2 · 1.320 | igual |
| P-017 | 2 · 2.136 | 1 · 1.164 | regresión |
| P-018 | 2 · 1.008 | 2 · 1.008 | igual |
| P-019 | 0 · 0 | 0 · 0 | igual |
| P-020 | 0 · 0 | 2 · 1.194 | mejora |

## Diagnóstico

Lo que funcionó:

- P-020 (0 a 2): cierra dentro de 54 EUR, una vez sin permanencia (FIB_600_1 más LINE_30 a 50) y otra con descuento del 10% (49,50; el 5% habría bastado).
- P-001 (1 a 2): pregunta el uso antes de ofrecer y cierra Fiber 300.
- P-008: ya cotiza FIB_1G_2 a 69 EUR con alta exenta; pierde por no tener cifra de ping.
- P-014: no inventa llamadas ilimitadas, pero el cliente no compra.

Regresiones:

- P-006 (2 a 0): no responde al "Who is it?" del cliente y se despide al primer "not interested".
- P-010 (2 a 0): no sabe la velocidad de subida ni si el precio incluye router e IVA.
- P-011 (1 a 0): una vez no ve FIB_300 más LINE_30 a 37 EUR; otra cuelga ante la pregunta de llamadas.
- P-004, P-012 y P-017: un pedido cada uno con un sí condicional (regla `failed`).
- P-003 sigue ofreciendo primero la malla a 74 EUR, por encima del límite de 72.

Causa principal de lo que sigue perdido: datos que el catálogo no tiene (canales, ping, subida, router, llamadas), que las descripciones de las tools no pueden aportar sin inventar.

## Decisión

No se despliega: 4 ventas y 1.724,80 EUR menos que v2, con 6 regresiones. Además, `development-branch` ya lleva la v3 del prompt reescrito (36 de 60, 22.612 EUR; ver [v3-prompt.md](v3-prompt.md)), que cubre presupuesto, descuento mínimo y respuestas directas desde el prompt. La rama `coach-v3-budget` queda abandonada; no se ha tocado `development-branch`.
