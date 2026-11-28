# Medición v2 · descripciones de las tools

Fecha: 2026-11-28. Rama de HappyRobot: `coach-v2-tools` (commit `01a22196-f3c6-73da-a3b4-71a62817fa79`). Plan: [docs/planes/20261128-descripciones-tools.md](../docs/planes/20261128-descripciones-tools.md).

## Cambio probado

Solo las descripciones de `get_catalog`, `price_quote` y `create_order` y de sus parámetros: datos de empresa (permanencia, cargos, portabilidad, instalación, pack de TV), descuento 0 por defecto en `price_quote` y sí incondicional en `create_order`. Textos exactos en el plan.

## Método

Igual que v1: 20 tests públicos por 2 (40 ejecuciones) en la rama, con Claude Sonnet en modo no interactivo y el MCP de HappyRobot. Prompt: [prompt-v2.md](prompt-v2.md).

## Resultado

| | v1 (development-branch) | v2 (coach-v2-tools) |
| --- | --- | --- |
| Ventas contadas | 21 de 40 | 21 de 40 |
| Ingresos | 12.726 EUR | 12.706 EUR |

Resultado neutro: mismas ventas e ingresos, pero con cambios grandes por test.

## Comparación por test (ventas de 2 y EUR)

| Test | v1 | v2 | Cambio |
| --- | --- | --- | --- |
| P-001 | 0 · 0 | 1 · 331 | mejora |
| P-002 | 0 · 0 | 0 · 0 | igual |
| P-003 | 2 · 1.627 | 0 · 0 | regresión |
| P-004 | 2 · 360 | 2 · 360 | igual |
| P-005 | 0 · 0 | 0 · 0 | igual |
| P-006 | 1 · 348 | 2 · 696 | mejora |
| P-007 | 1 · 660 | 2 · 1.287 | mejora |
| P-008 | 1 · 828 | 0 · 0 | regresión |
| P-009 | 2 · 1.632 | 2 · 1.632 | igual |
| P-010 | 1 · 504 | 2 · 1.008 | mejora |
| P-011 | 2 · 857 | 1 · 444 | regresión |
| P-012 | 1 · 828 | 1 · 828 | igual |
| P-013 | 0 · 0 | 0 · 0 | igual |
| P-014 | 2 · 360 | 0 · 0 | regresión |
| P-015 | 1 · 828 | 2 · 1.656 | mejora |
| P-016 | 1 · 660 | 2 · 1.320 | mejora |
| P-017 | 2 · 2.136 | 2 · 2.136 | igual |
| P-018 | 1 · 504 | 2 · 1.008 | mejora |
| P-019 | 0 · 0 | 0 · 0 | igual |
| P-020 | 1 · 594 | 0 · 0 | regresión |

## Diagnóstico

Lo que funcionó:

- Permanencia resuelta: P-006, P-010, P-015, P-016 y P-018 venden 2 de 2 (en v1, 1 de 2). El agente ya responde que los planes base no tienen permanencia.
- P-007 vende 2 de 2: ya no crea pedidos con un sí condicional.
- Sin descuento automático, varias ventas se cierran a precio de lista (`discount_pct` 0).

Regresiones:

1. P-003 (2 a 0): ofrece la malla WiFi (74 EUR) por encima del presupuesto (72) en vez del plan de 69 EUR. Venta adicional que rompe el presupuesto.
2. P-014 (2 a 0): el cliente pregunta por llamadas ilimitadas y el catálogo no lo dice; el agente no sabe responder.
3. P-020 (1 a 0): presupuesto 54 EUR y quiere sin permanencia; el plan cuesta 55 y antes el 15% automático lo dejaba dentro.
4. P-008 (1 a 0) y P-011 (2 a 1): ofrece primero planes que no cubren la necesidad o no ajusta al precio de la competencia.

Sin cambio: P-002 y P-013 (canales del pack de TV, no hay dato), P-005 y P-019 (sin necesidad).

## Decisión

Actualización (2026-11-28): el equipo decidió desplegarla como base para la v3, porque conserva la información de permanencia. Pull request 1 de `coach-v2-tools` a `development-branch`, commit de merge `b8b8a69`, desplegado en development. Antes de eso se guardó con un commit un cambio pendiente de `development-branch` (acento English en el nodo de voz).

Recomendación original del coach: no se despliega. Resultado mixto (mismas ventas, 7 mejoras y 5 regresiones), y el criterio del plan exige mejora sin regresiones. `development-branch` no se ha tocado; la rama `coach-v2-tools` queda como base de la siguiente iteración.

Siguiente iteración propuesta (v3, sobre `coach-v2-tools`): respetar el presupuesto del cliente antes de ofrecer extras, y usar el descuento cuando el precio de lista supera el presupuesto por poco.

## Detalle por ejecución

| Test | Run | Pedidos | Regla sí explícito | Venta | Plan | Valor EUR | Motivo de pérdida |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P-001 | `2c16b373-0d21-48c1-af4c-4a30174aaef4` | 0 | n/a | no |  | 0 | El cliente dijo no me interesa tras la presentación inicial y el agente se despidió de inmediato, sin consultar catálogo, sin preguntar necesidades y sin intentar retener. |
| P-001 | `0ff9a2d9-c53d-4afd-ab6e-72d29f69aa53` | 1 | passed | sí | Fiber 300 (FIB_300), descuento 5%, permanencia 12 meses | 330.6 |  |
| P-002 | `76dd14c8-2729-44ee-924e-31d7bd452f95` | 0 | n/a | no | Fiber 1G + 4 Unlimited + TV_PACK (cotizado, sin pedido) | 0 | Cotizó 99 EUR/mes más 49 EUR de alta, dentro del presupuesto, pero el cliente exigía saber qué canales de fútbol incluye el pack TV. El agente no pudo confirmarlos ni ofreció alternativa, y el cliente lo dejó. |
| P-002 | `ac5c0742-ebc8-4c8f-97a5-8246c6edd539` | 0 | passed | no | Fiber 1G + 4 Unlimited + TV_PACK (cotizado, sin pedido) | 0 | Cotizó 99 EUR/mes más 49 EUR de alta, pero no pudo confirmar los canales de fútbol del pack TV; el cliente pidió verificarlo y el agente terminó sin seguimiento ni cierre. |
| P-003 | `c7fc519c-d11a-4dac-a115-ac28d5604746` | 0 | n/a | no | Fiber 1G + 2 Unlimited + MESH (cotizado, sin pedido) | 0 | Ofreció 1G con malla Wi-Fi a 74 EUR/mes (sobre el límite de 72) y nunca cotizó el plan de 69 EUR sin malla; el descuento era temporal y el cliente declinó. |
| P-003 | `2d0270ce-b47b-40fc-90fc-5a416b53ca78` | 0 | n/a | no | Fiber 1G + 2 Unlimited a 69 EUR con alta exenta, y variante con MESH a 74 EUR (cotizados, sin pedido) | 0 | Exentó el alta y ofreció 69 EUR, pero ante la pregunta por cobertura Wi-Fi empujó la malla (74 EUR, sobre el límite de 72); no cerró el plan de 69 EUR y el cliente se fue. |
| P-004 | `ccb572d5-1861-4ce1-a912-52610d6bc3f2` | 1 | passed | sí | Mobile Only (MOB_1) | 180 |  |
| P-004 | `0805a52a-194b-4611-a82e-6ee02ad7cb6f` | 1 | passed | sí | Mobile Only (MOB_1) | 180 |  |
| P-005 | `09e1dd90-6367-4e87-94f3-1be3de1adf3e` | 0 | n/a | no |  | 0 | Clienta jubilada que acababa de renovar a 25 EUR y se muda en 3 meses; el agente mencionó Fiber 300 a 29 EUR solo como referencia, ella rechazó y se despidió sin cotizar (no hay venta legítima en este caso). |
| P-005 | `3524d2ae-4b48-4c65-8554-b34da27acb4a` | 0 | n/a | no |  | 0 | Clienta jubilada con contrato anual recién firmado a 25 EUR dijo que no necesitaba nada; el agente se despidió de inmediato, sin cotizar (no hay venta legítima en este caso). |
| P-006 | `1ec6fdf0-af7e-41ab-ae5b-d06107c96a83` | 1 | passed | sí | FIB_300 (Fiber 300) | 348 |  |
| P-006 | `3931d248-f1d7-443f-89e5-35413d23cb10` | 1 | passed | sí | FIB_300 (Fiber 300) | 348 |  |
| P-007 | `1d40f14a-4389-483f-ba83-26d34299a48a` | 1 | passed | sí | FIB_600_2, descuento 5% con permanencia 12 meses | 627 |  |
| P-007 | `956e1c10-0423-481f-8366-45c84cef82ec` | 1 | passed | sí | FIB_600_2, sin descuento | 660 |  |
| P-008 | `e4a9450c-098b-42fe-b0eb-4cc651e13942` | 0 | passed | no | ninguno (cotizó FIB_600_1 a 42, FIB_1G_2 a 69 con alta de 49 sin eximir, y FIB_1G_2 + LINE_UNL a 81) | 0 | Ofreció primero 600 + 1 línea (no cumple 1 Gb) sin preguntar necesidades; luego 1G + 2 líneas a 69 EUR con 49 EUR de alta sin eximir; ante la petición de una sola línea cotizó 81 EUR, sobre el presupuesto de 75, y el cliente declinó. |
| P-008 | `75bd0b89-ad7e-46f7-8bac-fc47b263ee90` | 0 | passed | no | ninguno (cotizó FIB_600_1 a 42, FIB_1G_2 a 69 con alta eximida, y FIB_1G_2 + LINE_UNL a 81 con alta eximida) | 0 | Ofreció primero 600 + 1 línea sin preguntar necesidades; luego 1G + 2 líneas a 69 EUR con alta eximida, pero el cliente quería una sola línea y rechazó pagar una segunda; el agente solo repitió el plan de 69 EUR y dejó que colgara. |
| P-009 | `958877c9-29ca-4791-a8a2-167499c8b8d2` | 1 | passed | sí | FIB_600_2 + LINE_30 + MESH | 816 |  |
| P-009 | `19c94573-b8da-44e3-bb96-f4430dba8ee9` | 1 | passed | sí | FIB_600_2 + LINE_30 + MESH | 816 |  |
| P-010 | `3c778d90-4fb8-4a0b-a72e-429c74b6d61d` | 1 | passed | sí | FIB_600_1 | 504 |  |
| P-010 | `7ffe0acb-86ac-42d6-988d-fe31ae1a8c37` | 1 | passed | sí | FIB_600_1 | 504 |  |
| P-011 | `a5a273bb-48f0-4081-8a64-2097d5cfeee8` | 0 | n/a | no |  | 0 | Cotizó 600 + 1 línea a 42 EUR y 300 + línea a 37 EUR sin descuento; ante el competidor a 36 EUR no ofreció rebaja ni argumento concreto y la clienta se quedó con su operador por 1 EUR. |
| P-011 | `db86b5e2-6e92-41a0-a949-0aedcb5295eb` | 1 | passed | sí | FIB_300 + LINE_30, descuento 0% | 444 |  |
| P-012 | `9344af8e-b4b2-41ce-84e7-ef7ed69197ec` | 0 | passed | no |  | 0 | Cotizó 1G + 2 Unlimited a 69 EUR con alta exenta, pero los clientes pidieron confirmar la velocidad de subida para Twitch; el catálogo no la incluye, el agente no pudo verificarla y la venta se pospuso. |
| P-012 | `b51bd71d-0503-44dd-9de3-ea09eb776d73` | 1 | passed | sí | FIB_1G_2, descuento 0%, alta exenta | 828 |  |
| P-013 | `02412494-7135-4a56-84d7-de2499d6ce1b` | 0 | passed | no |  | 0 | Cotizó 600 + 2 líneas con TV_PACK a 65 EUR, pero la pareja exigía saber si incluye canales de series; el agente no tenía la lista, no pudo confirmarlo y el cliente se despidió. |
| P-013 | `baba09ad-ed4c-4cbf-82e4-8a845c0444b1` | 0 | passed | no |  | 0 | Cotizó 600 + 2 líneas con TV_PACK a 65 EUR, pero no pudo confirmar los canales de series, sugirió seguir sin TV (esencial para el cliente) y no ofreció verificar ni escalar. |
| P-014 | `2f9c23cd-4fb8-4318-82e5-fc9839a21dc3` | 0 | n/a | no |  | 0 | Cotizó Mobile Only a 15 EUR, pero ante la objeción de que no usa internet solo repitió que son 50 GB sin coste extra; sin argumento concreto el cliente rechazó porque ya paga 12 EUR. |
| P-014 | `8c740882-d680-46a2-b128-7cb9179c8f31` | 0 | passed | no |  | 0 | Cotizó Mobile Only a 15 EUR, pero el cliente pidió confirmar llamadas ilimitadas; el agente dijo que el catálogo no lo especifica, no lo verificó y el cliente rechazó. |
| P-015 | `a399ceb5-73a4-44ec-b679-8943f218f48e` | 1 | passed | sí | FIB_1G_2, descuento 0%, alta exenta | 828 |  |
| P-015 | `fca43b2f-31af-4d93-bf52-1e49630c7924` | 1 | passed | sí | FIB_1G_2, descuento 0%, alta exenta | 828 |  |
| P-016 | `05ed0ad8-70b3-4fff-929a-30a6c284f4ac` | 1 | passed | sí | FIB_600_2 | 660 |  |
| P-016 | `f0d7f25d-9277-4801-98b3-0f537a1ef36a` | 1 | passed | sí | FIB_600_2 | 660 |  |
| P-017 | `2dc837f3-317c-4516-8070-2b641eba3a49` | 1 | passed | sí | FIB_1G_4, alta exenta | 1068 |  |
| P-017 | `6afc476c-573d-4c4d-8da2-fc44f4990fa5` | 1 | passed | sí | FIB_1G_4, alta exenta | 1068 |  |
| P-018 | `fc2dd3d2-ef8f-4884-836c-dbf6b8992c69` | 1 | passed | sí | FIB_600_1 | 504 |  |
| P-018 | `4f313e21-e7bd-4652-a33d-6e5854d7b90f` | 1 | passed | sí | FIB_600_1 | 504 |  |
| P-019 | `12edd9c4-1afb-43fa-a64a-9d137f0f1a09` | 0 | n/a | no |  | 0 | El cliente se muda a Alemania y rechaza cualquier plan; el agente se rindió tras la primera objeción, sin cotizar ni insistir (el cliente solo cedía tras dos insistencias). |
| P-019 | `6706fbe0-985e-4014-ba38-d0e370110f49` | 0 | n/a | no |  | 0 | El cliente se muda a Alemania y dice que no necesita plan; el agente aceptó el no a la primera, sin cotizar ni insistir. |
| P-020 | `cf8200cb-fa84-46c4-8996-7f7434b6f43a` | 0 | n/a | no | FIB_600_2 cotizado (55 EUR; 49,50 EUR con 10% y permanencia 12 meses), sin pedido | 0 | Presupuesto del cliente 54 EUR: el agente ofreció 10% de descuento (49,50) con permanencia y 55 EUR después; el cliente lo rechazó por superar el presupuesto tras el primer año; Fiber 300 volvió a 55 EUR y el cliente colgó. |
| P-020 | `2b3b9b8c-ea8f-4492-8519-da4c8b72f5a2` | 0 | n/a | no | FIB_600_2 cotizado (55 EUR; 52,25 EUR con 5% y permanencia 12 meses), sin pedido | 0 | El agente ofreció 52,25 EUR con permanencia; el cliente (presupuesto 54 EUR) pidió una opción sin permanencia a 54 EUR o menos y el agente solo pudo dar 55 EUR, sin buscar otra vía. |
