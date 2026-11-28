# agenteventas - estado y pendientes

Actualizado: 2026-11-28.

## Estado

- Medición base de los 20 públicos: 21 ventas de 40, 12.726 EUR (`agenteventas/mediciones/v1-baseline.json`).
- Banco de 64 tests privados creado y medido contra el agente base (ADR 0001, `agenteventas/mediciones/matriz-tests-privados.md`).

## Pendientes

- Hecho (v2): PR-014, PR-029 y PR-016 a PR-019 reescritos; piso de cuota provisional en los tipo P. Fallos que quedan, todos del agente: PR-034, PR-038, PR-039 siempre; PR-025, PR-053, PR-055, PR-057 a veces.
- Decidir el descuento máximo que puede dar el agente (ver dudas pendientes).
- Atacar en el prompt los fallos que muestra el banco: pedido sin sí explícito, no preguntar necesidades, inventar la permanencia, cerrar sin `price_quote`.
- Hecho (v8 candidata, descartada): la redacción de la respuesta de TV no gana ventas; P-002, P-013 y los tests de TV PR-101 a PR-112 siguen en 0 con la v7 y con la candidata (agenteventas/mediciones/v8-grounded-tv.md). No insistir en esa vía.
- Siguiente propuesta a probar: guardas en la descripción de create_order (propuesta 2 de agenteventas/docs/propuestas-arquitectura-v7.md).
