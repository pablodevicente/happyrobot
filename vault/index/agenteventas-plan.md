# agenteventas - estado y pendientes

Actualizado: 2026-11-28.

## Estado

- Medición base de los 20 públicos: 21 ventas de 40, 12.726 EUR (`agenteventas/mediciones/v1-baseline.json`).
- Banco de 64 tests privados creado y medido contra el agente base (ADR 0001, `agenteventas/mediciones/matriz-tests-privados.md`).

## Pendientes

- Reescribir PR-014 y PR-029, y dar tope de cuota a PR-016 a PR-019 y a los tipo P.
- Decidir el descuento máximo que puede dar el agente (ver dudas pendientes).
- Atacar en el prompt los fallos que muestra el banco: pedido sin sí explícito, no preguntar necesidades, inventar la permanencia, cerrar sin `price_quote`.
