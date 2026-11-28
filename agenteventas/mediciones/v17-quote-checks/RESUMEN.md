# v17 quote-checks frente a v15: 20 tests públicos por 3 pasadas

Ventas / euros. Checks `check-*.py`: los cuatro OK (Python del sistema; `agenteventas/.venv` no existe).

| Rama | Pasada 1 | Pasada 2 | Pasada 3 | Total |
|---|---|---|---|---|
| Base v15 | 12 / 6757 | 15 / 9050 | 14 / 8546 | 41 / 24353 |
| Candidata v17 | 14 / 8546 | 13 / 7685 | 13 / 8042 | 40 / 24273 |

- Base P-016 pasada 1: Northstar sin calificar, contada como no venta (+1 / +588 si pasa: 42 / 24941).
- Recotizaciones por las comprobaciones nuevas en v17: 1 en 60 runs (P-008 pasada 1). Sin pedidos dobles, cuotas distintas ni descuentos vacíos en ninguna rama.
- Fallos de v17 en la conversación, no en la cotización: P-011 sin ofrecer el 5 % ante objeción de precio (x3), P-013 dice que el pack de TV no tiene series (x3), P-010 esquiva subida e IVA, P-003 pasada 3 no baja a 69.
- E7 "49 no es promoción" en las dos ramas (el catálogo la marca PROMO).

Conclusión: empate dentro del ruido; las comprobaciones nuevas no aportan porque la v15 ya no tenía errores de cotización.
