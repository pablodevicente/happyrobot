# v15 prices-from-tools: medición de 180 tests frente a la v15

Candidata en la rama de HappyRobot `coach-v15-prices-from-tools` (branch_id
`01a22268-a703-72aa-b525-d516c3ca4136`), creada desde `coach-v15-stability`
(commit `01a22250-b6b8`). Los cambios quedan sin commit en la rama. No se
fusionó.

Es el mismo cambio que `../v14-prices-coach/`, rehecho sobre la v15 en vez de
la v11.

## Qué cambia

Objetivo: que un cambio de precio en el Twin no obligue a editar el prompt.
Ningún importe en euros queda en el prompt ni en la descripción de
`get_catalog`; los precios, extras, altas y descuentos salen solo de
`get_catalog` y `price_quote` en la llamada.

Prompt (15 sustituciones sobre el texto de la v15):

- "Say prices like 55 euros a month" pasa a "Say a price as the number from
  price_quote followed by euros a month".
- Regla dura 1: se añade que el prompt no lleva precios a propósito y que todo
  importe sale de `get_catalog` o `price_quote` en esta llamada.
- Ejemplo de oferta (49), ejemplo con alta (69 más 49) y ejemplo de descuento
  (44.10): el número pasa a `[final_monthly_fee]` y `[setup_fee_due]`; la frase
  del alta solo se dice si `setup_fee_due` es mayor que 0.
- Paso 2 de concesiones: se quita "FIB_600_2 on its own is already the
  cheapest"; ahora compara los precios de `get_catalog` en la llamada y se
  salta el paso si el plan cotizado ya es el más barato.
- Competidor: "BlueWave at 45 euros" pasa a "a BlueWave offer". Se mantiene el
  sentido de la v15 ("do not treat it as their limit"), no el de la v14.
- Ejemplo del ahorro frente a lo que paga ("42 against the 45 you pay now, 3
  euros less"): los tres números pasan a marcadores.
- Hechos de la empresa: el alta de 49 de los planes de 1 Gb pasa a "un plan con
  setup_fee mayor que 0"; se quitan los precios del TV pack (10), mesh (5) y
  líneas extra (8 y 12), y se añade que el precio de todo está en
  `get_catalog` y el de una oferta es lo que devuelve `price_quote`.
- Respuestas: fútbol sin "10 euros" (si lo quiere, se cotiza con TV_PACK y se
  da el total); series sin precio; Mobile Only sin "15 euros", cotiza MOB_1 con
  `price_quote`.

Descripción de `get_catalog`: se quita "49 EUR" y se añade que es la única
fuente de precios. Sin tocar nombre, mensaje ni parámetros; `price_quote` y
`create_order` sin cambios (el parámetro `setup_waived` de `price_quote` sigue
diciendo 49 EUR porque los parámetros no se pueden tocar).

Se mantienen en el prompt la tabla de elección de plan (ids y líneas), los
pasos de descuento 0, 5 y 10, los 12 meses, el mes 13 y las 48 horas: ninguna
herramienta los devuelve.

## Método

- Dos ramas de medición, para tener los tests privados sin hacer commit en la
  candidata: `eval-v15-base-all-tests` (`development-branch` con la v15, commit
  `01a22268-52cb`, más los 160 tests privados de `tests-todos` en un merge que
  solo añade tests, commit `01a2226d-3aab`) y `eval-v15-prices-all-tests` (esa
  rama con los mismos 15 cambios y la descripción de `get_catalog`, sin
  commit). Los 15 cambios casaron literalmente con el texto desplegado.
- 180 tests: 20 públicos (P), 120 privados (PR), 20 réplicas de los oficiales
  (S) y 20 variaciones (V). Una pasada de cada test en cada rama desde las 14:52
  (hora de Madrid; T0 `2026-11-28T13:52:45Z`), en 6 lotes de 60 con base y
  candidata mezcladas por test.
- Venta contada: Northstar `passed` con pedido descrito en su motivo, cuota del
  motivo dentro del presupuesto del comprador. Valor: 12 por cuota más 49 si es
  un plan de 1 Gb y el motivo no dice que se perdonó el alta. Descuento mayor
  del 10 %: menos 200.
- El alta se lee del texto del motivo; 4 ventas iguales en las dos ramas
  difieren solo en esos 49 por cómo está escrito el motivo.
- `score.py` es el script usado; sus rutas apuntan al scratchpad de la sesión.
  `runs.tsv` tiene cada run puntuado (360 filas).

## Resultados

| Conjunto | v15 ventas / EUR | v15-prices ventas / EUR | Diferencia |
|---|---|---|---|
| P, 20 tests | 13 / 8.317 | 14 / 8.497 | +180 |
| Privados, 157 tests con las dos ramas | 104 / 63.829 | 101 / 62.617 | -1.212 |
| Los 177 tests con las dos ramas | 117 / 72.146 | 115 / 71.114 | -1.032 |

- Tres tests (PR-017, PR-033 y PR-062) se quedaron con el Northstar de la base
  en espera y no entran en la comparación.
- Cero runs con Northstar suspendido en las dos ramas: ningún pedido a un precio
  distinto de la cotización ni sin un sí claro. Cero fuera de presupuesto.
  Todos los pedidos de la tabla `orders` desde T0, de todos los equipos, tienen
  descuento 0, 5 o 10.
- Gana la venta en 7 tests (P-014, PR-002, PR-004, PR-098, PR-110, S-014 y
  V-002) y la pierde en 9 (PR-106, PR-113, PR-116, S-007, S-008, S-010, S-016,
  V-007 y V-011). En los perdidos el motivo es que el comprador no dio un sí
  final o dijo que no; ninguno es de precio.
- Una sola pasada: la diferencia está dentro del ruido entre pasadas.

Conclusión: igual que la v14 prices, neutra en ventas y sin errores de precio.
No se fusionó; quedaban 25 minutos para el cierre y el equipo mantuvo la v15
(después la v19).
