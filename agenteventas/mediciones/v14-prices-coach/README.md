# v14 prices-from-tools: medición de 160 tests por 2 rondas

Candidata en la rama `coach-v14-prices-from-tools` (branch_id
`01a2223e-7c3c-72cf-b338-ab22d54939df`, commit `01a2223e-7c3f`), creada desde
`tests-s-v11` (v11 desplegada más los 160 tests). No se fusionó.

## Qué cambia

Objetivo: que un cambio de precio en el Twin no obligue a editar el prompt.
Ningún importe en euros queda en el prompt ni en la descripción de
`get_catalog`; los precios, extras, altas y descuentos salen solo de
`get_catalog` y `price_quote` en la llamada.

Prompt (12 sustituciones sobre la v11):

- "Say prices like 55 euros a month" pasa a "Say a price as the number from
  price_quote followed by euros a month".
- Regla dura 1: se añade que el prompt no lleva precios a propósito y que todo
  importe sale de `get_catalog` o `price_quote` en esta llamada.
- Ejemplo de oferta (49), ejemplo con alta (69 más 49) y ejemplo de descuento
  (44.10): el número pasa a `[final_monthly_fee]` y `[setup_fee_due]`.
- Paso 2 de concesiones: se quita "FIB_600_2 on its own is already the
  cheapest"; ahora compara los precios de `get_catalog` en la llamada.
- Competidor: "BlueWave at 45 euros" pasa a "a BlueWave offer", con el número
  que dé el cliente como objetivo.
- Hechos de la empresa: el alta de 49 de los planes de 1 Gb pasa a "un plan con
  setup_fee mayor que 0"; se quitan los precios del TV pack (10), mesh (5) y
  líneas extra (8 y 12).
- Respuestas: fútbol y series sin "10 euros"; Mobile Only sin "15 euros",
  cotiza MOB_1 con `price_quote`.

Descripción de `get_catalog`: se quita "49 EUR" y se añade que es la única
fuente de precios. Sin tocar nombre, mensaje ni parámetros; `price_quote` y
`create_order` sin cambios (el parámetro `setup_waived` de `price_quote` sigue
diciendo 49 EUR porque los parámetros no se pueden tocar).

Se mantienen en el prompt la tabla de elección de plan (ids y líneas), los
pasos de descuento 0, 5 y 10, los 12 meses, el mes 13 y las 48 horas: ninguna
herramienta los devuelve.

## Método

- 160 tests: 20 públicos (P), 120 privados (PR) y 20 réplicas de los oficiales
  (S). Ronda 1 (14:03 a 14:12): una pasada de cada test en v11
  (`tests-s-v11`) y en v14-prices. Ronda 2 (14:25 a 14:29): otra pasada, con
  base y candidata mezcladas en cada lote. Se recogieron 71 tests de la ronda 2
  antes de parar la recogida (los 20 P y 51 PR; ningún S).
- Venta contada: Northstar `passed` con pedido descrito en su motivo, cuota del
  pedido igual a la del catálogo vigente, dentro del presupuesto del comprador.
  Valor: 12 por cuota más alta si no se perdonó. Descuento mayor del 10 %: menos
  200.
- `orders.run_id` es nulo en todas las filas, así que cada venta se cruza con el
  pedido creado durante su run y con la cuota del motivo del Northstar. Con
  otras ejecuciones del equipo en paralelo, el alta perdonada o no de un
  FIB_1G_2 a 69 puede atribuirse mal (diferencias de 49 en los dos sentidos).
  No se comprueba que el plan cubra la necesidad.
- `score.py` es el script usado; sus rutas apuntan al scratchpad de la sesión
  y a los resultados de `get_adversarial_test_runs` guardados en ella.
  `runs.tsv` tiene cada run puntuado (640 filas; las de la ronda 2 sin recoger
  salen como "sin recoger").

## Resultados

| Conjunto | v11 ventas / EUR | v14-prices ventas / EUR | Diferencia |
|---|---|---|---|
| Ronda 1, 160 tests | 96 / 60.713 | 94 / 58.491 | -2.222 |
| Ronda 1, P | 13 / 7.734 | 12 / 7.370 | -364 |
| Ronda 1, PR | 69 / 43.761 | 71 / 44.073 | +312 |
| Ronda 1, S | 14 / 9.219 | 11 / 7.048 | -2.171 |
| Ronda 1, los 71 tests de la ronda 2 | 42 / 25.373 | 43 / 26.465 | +1.092 |
| Ronda 2, 71 tests | 47 / 28.281 | 45 / 27.569 | -712 |
| Dos rondas, 71 tests | 89 / 53.654 | 88 / 54.034 | +380 |

- Cero pedidos con precio fuera de catálogo, Northstar suspendido, fuera de
  presupuesto o descuento mayor del 10 % en las 462 ejecuciones puntuadas.
- Ronda 1: 12 tests pierden la venta en v14-prices y 10 la ganan; en todos los
  perdidos el motivo es que el comprador no dijo un sí claro, ninguno de precio.
- El signo de la diferencia cambia entre rondas sobre los mismos 71 tests: es
  ruido. La caída de S en la ronda 1 (S-002, S-007, S-008) no se repitió porque
  la ronda 2 no recogió los S.

Conclusión: neutra en ventas, sin errores de precio. No se fusionó; el equipo
siguió con v15 y v19. La medición del equipo sobre la misma rama (140 tests por
3) está en `../v14-prices/`.
