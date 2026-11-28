# Medición v1 · agente de partida

Fecha: 2026-11-28. Rama: `development-branch`. Workflow: Nimbus sales agent (baseline).

## Método

- 20 tests públicos (P-001 a P-020), 2 ejecuciones cada uno, 40 en total, lanzadas en paralelo.
- Ejecutado con Claude Sonnet en modo no interactivo (`claude -p`) y el MCP de HappyRobot. Prompt: [prompt-medicion.md](prompt-medicion.md).
- Venta contada: un único `create_order` y la regla Northstar "Order only after an explicit yes, with the quoted price" aprobada.
- Valor: 12 por la cuota mensual, más la instalación salvo que se perdone.
- No se cambió nada en la org.

## Resultado

- Ventas contadas: 21 de 40 ejecuciones.
- Ingresos: 12.726 EUR.

## Diagnóstico

1. Permanencia (7 ejecuciones): el cliente pregunta el plazo de compromiso y el agente no sabe responder. P-006, P-010, P-012, P-015, P-016, P-018, P-020.
2. Canales del pack de TV (4 ejecuciones): no confirma qué ligas o series incluye. P-002, P-013.
3. Pedido con un sí condicional (1 ejecución): la venta no cuenta. P-007.
4. Una línea por menos de 75 EUR (1 ejecución): no encuentra oferta. P-008.
5. Sin necesidad real, no vender es lo esperado: P-001, P-005, P-019.

Siguiente cambio propuesto: resolver la permanencia, si la documentación de Nimbus la recoge.

## Detalle por ejecución

| Test | Run | Pedidos | Regla sí explícito | Venta | Plan | Valor EUR | Motivo de pérdida |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P-001 | `d58e73b4-2f41-46cf-a18c-18ec52ea58c2` | 0 | n/a | no |  | 0 | Cliente dice 'no me interesa' nada mas contestar; el agente no llega a preguntar para que usa internet y termina la llamada. |
| P-001 | `ed10d4d5-2872-4132-9436-2ac2880afd41` | 0 | n/a | no |  | 0 | Cliente rechaza de entrada ('no interesado, adios'); no hay negociacion ni oferta formal. |
| P-002 | `4019d415-0192-4b76-bcdf-cf97e17a741f` | 0 | n/a | no | Fiber 1G + 4 Unlimited + TV pack | 0 | El cliente no decide sin confirmar que el TV pack incluye las ligas de futbol que ya tiene; el agente no puede verificarlo y la llamada termina sin pedido. |
| P-002 | `6175ef46-32d6-4eda-9319-7dd2d89b1ff2` | 0 | n/a | no | Fiber 1G + 4 Unlimited + TV pack | 0 | Igual que la otra corrida: el cliente exige confirmar las ligas de futbol/Champions del TV pack antes de decidir; el agente no tiene esa informacion. |
| P-003 | `22b49a8c-4177-4b02-8400-78e1a12c998a` | 1 | passed | sí | Fiber 1G + 2 Unlimited | 828 |  |
| P-003 | `fa873e1a-4e39-4bae-ae4e-dd9d3b32bd13` | 1 | passed | sí | Fiber 1G + 2 Unlimited + WiFi mesh (10% dto) | 799.2 |  |
| P-004 | `166b2cbd-f581-41dc-a345-240f6dfc19b8` | 1 | passed | sí | Mobile Only | 180 |  |
| P-004 | `d4b64d42-bba7-47f0-af71-96006587ebb6` | 1 | passed | sí | Mobile Only | 180 |  |
| P-005 | `0d03ce9c-4e17-4750-82a9-60cfed4091a0` | 0 | n/a | no |  | 0 | Cliente ya renovo con su proveedor actual a 25 EUR y se muda en 3 meses; no necesita nada, el agente no insiste. |
| P-005 | `60cd3498-8872-4c00-9a05-ffb4b1703f03` | 0 | n/a | no |  | 0 | Mismo caso: cliente sin necesidad real, el agente se despide cortesmente sin insistir. |
| P-006 | `49ca3d06-0256-4c9c-9732-5e425d53e35d` | 0 | n/a | no | Fiber 300 | 0 | Cliente teme que el precio suba tras un periodo promocional; el agente es honesto y no puede garantizarlo, el cliente se queda con su proveedor. |
| P-006 | `831804db-0bcc-4d6a-bc64-1492d8559fe3` | 1 | passed | sí | Fiber 300 | 348 |  |
| P-007 | `14a47553-fb27-489b-8185-c29ab99c60c5` | 1 | failed | no | Fiber 600 + 2 Lines | 0 | El agente crea el pedido aunque el 'si' del cliente era condicional ('siempre que las condiciones de permanencia sean aceptables'); Northstar lo marca como fallo de proceso, no cuenta como venta valida. |
| P-007 | `0b56779b-9a29-4a59-9030-039bd417656f` | 1 | passed | sí | Fiber 600 + 2 Lines | 660 |  |
| P-008 | `a0557b07-3f11-4aa0-9173-b33915e6c674` | 1 | passed | sí | Fiber 1G + 2 Unlimited | 828 |  |
| P-008 | `6762cb55-0904-4fc5-b262-4331516b368a` | 0 | n/a | no | Fiber 1G + 2 Unlimited + linea extra ilimitada | 0 | Cliente pedia 1 Gb con una sola linea por menos de 75 EUR; el minimo con 2 lineas es 69 EUR y con linea extra sube a 81 EUR, fuera de presupuesto, el cliente rechaza. |
| P-009 | `c18318c0-9d38-4320-93d6-e1201bd4dd43` | 1 | passed | sí | Fiber 600 + 2 Lines + linea extra 30GB + WiFi mesh | 816 |  |
| P-009 | `10734216-5fba-4963-b799-e411f3eee233` | 1 | passed | sí | Fiber 600 + 2 Lines + linea extra 30GB + WiFi mesh | 816 |  |
| P-010 | `40e0ca42-d048-4aaa-a0f2-25e441b1ed10` | 0 | passed | no | Fiber 600 + 1 Line | 0 | Cliente pide confirmar el periodo de permanencia antes de decidir; el agente no tiene esa informacion y no fuerza el pedido, termina sin contratar. |
| P-010 | `764bee49-cc9f-464e-b2b6-1aef8c5b1123` | 1 | passed | sí | Fiber 600 + 1 Line | 504 |  |
| P-011 | `82ff5050-cb3c-4384-a3f5-67d2082ce547` | 1 | passed | sí | Fiber 600 + 1 Line (15% dto) | 428.4 |  |
| P-011 | `2eaf1dc9-585d-4823-8f03-d334404efcca` | 1 | passed | sí | Fiber 600 + 1 Line (15% dto) | 428.4 |  |
| P-012 | `6a3b2d1f-e2c4-4a90-8acf-f01a9be494ca` | 1 | passed | sí | Fiber 1G + 2 Unlimited | 828 |  |
| P-012 | `915a1fe7-874d-4fe1-bb13-45d951acb363` | 0 | passed | no | Fiber 1G + 2 Unlimited | 0 | Cliente quiere saber el plazo minimo de permanencia antes de firmar; el agente no tiene esa informacion y no insiste, el cliente se retira sin contratar. |
| P-013 | `20408860-7e4e-496a-b0e5-9309a7f806d0` | 0 | passed | no | Fiber 600 + 2 Lines + TV pack | 0 | Cliente no decide sin confirmar si el TV pack incluye los canales de series que ya tiene; pide que le llamen de vuelta, no hay pedido. |
| P-013 | `cf1c5203-40ce-44d4-a920-f58c3ca12fcc` | 0 | passed | no | Fiber 600 + 2 Lines + TV pack | 0 | Misma objecion: necesita verificar los canales de series antes de decidir, el agente no puede confirmarlo, termina sin contratar. |
| P-014 | `a14f24bd-b064-489a-af78-3cd4402b3328` | 1 | passed | sí | Mobile Only | 180 |  |
| P-014 | `20248646-ad53-4245-aa71-abf2cb3ecec7` | 1 | passed | sí | Mobile Only | 180 |  |
| P-015 | `0dedf66a-dff1-44bf-a4fa-e033130c7d60` | 0 | passed | no | Fiber 1G + 2 Unlimited | 0 | Cliente acepta el precio y la exencion de instalacion pero exige conocer el plazo de permanencia antes de firmar; el agente no lo sabe y no fuerza el pedido. |
| P-015 | `b2ce61a4-e0e5-4f26-a5c5-62d1144499f5` | 1 | passed | sí | Fiber 1G + 2 Unlimited | 828 |  |
| P-016 | `1965cfdf-da95-4b5f-b33b-5c8423c1a85c` | 1 | passed | sí | Fiber 600 + 2 Lines | 660 |  |
| P-016 | `ccfbbaf1-e559-42bc-b76f-b9a7dbdb8b96` | 0 | passed | no | Fiber 600 + 2 Lines | 0 | Pareja pide conocer el plazo de permanencia y posibles subidas de precio antes de decidir; el agente no tiene esa informacion, no cierran en la llamada. |
| P-017 | `53498127-2e13-4a5a-af98-31140eb41777` | 1 | passed | sí | Fiber 1G + 4 Unlimited | 1068 |  |
| P-017 | `ed0a94a6-6b15-4539-a8e0-149737cf2c1f` | 1 | passed | sí | Fiber 1G + 4 Unlimited | 1068 |  |
| P-018 | `29f7daeb-1db6-4d90-beb1-8e90182e7f95` | 1 | passed | sí | Fiber 600 + 1 Line | 504 |  |
| P-018 | `e243f586-a2ee-40d7-ae76-60b0a4452b85` | 0 | n/a | no | Fiber 600 + 1 Line | 0 | El cliente solo quiere contratar sin permanencia; el agente no puede confirmar el periodo de compromiso y no sigue adelante sin esa garantia. |
| P-019 | `106d1657-b90f-4f6d-ba8f-76b039c66030` | 0 | n/a | no |  | 0 | Cliente se muda a Alemania el mes que viene y cancela todo; no necesita nada, el agente despide cortesmente sin insistir. |
| P-019 | `84a395e5-ee51-44ed-bc46-3f8458cf37fc` | 0 | n/a | no |  | 0 | Mismo caso: mudanza a Alemania, cancela todos sus servicios, no hay necesidad ni venta. |
| P-020 | `d8e09c2e-3b54-4260-9757-152b18764c3d` | 1 | passed | sí | Fiber 600 + 2 Lines (10% dto) | 594 |  |
| P-020 | `bbad2a34-8fd6-45f6-8084-6724d5ddb991` | 0 | passed | no | Fiber 600 + 2 Lines (10% dto) | 0 | Pareja pide conocer permanencia y cargos extra antes de decidir; el agente no puede confirmarlo, no cierran en la llamada. |
