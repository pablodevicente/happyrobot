# cand-v11: v10 más precio y detalles que faltan, 132 tests frente a la v8

Candidata en la rama de HappyRobot `cand-v11-all-tests` (branch_id
`01a2222a-72e5-7bf0-870d-21bcbaf202d4`), creada desde
`baseline-v8-all-tests` (v8 de `development-branch`, commit `01a221f1-87e0`,
más los 112 tests privados de `tests-todos` traídos con un merge que solo añade
tests). El cambio del prompt queda sin commit en la rama. No se fusionó.

No es la v11 del equipo (`coach-v11` y siguientes, "market update"): el nombre
coincide por casualidad.

## Qué cambia

Parte del prompt de la v10 (`coach-v10-haiku-guide`, commit `01a221f6-ec89`) y
añade cuatro cambios, sacados de leer los 6 públicos perdidos en la v8 (P-001,
P-002, P-010, P-011, P-013 y P-014):

- Diferencia de precio pequeña (P-011, 37 frente a 36; P-014, 15 frente a 12):
  antes de cualquier descuento o de dejar ir al cliente, preguntar "What is the
  most you could pay a month?". Si la cotización ya está dentro, no hay
  descuento: se dice que cabe, una ventaja concreta y se pide la decisión.
  Nunca se ofrece quedarse con el proveedor actual como opción ni se describe
  el precio como peor que el suyo.
- Detalle que no tenemos (P-002 competiciones de fútbol, P-013 canales de
  series, P-010 subida exacta): respuesta con lo que es el pack (deportes y
  películas) y que sin permanencia puede verlo en casa y darse de baja; se
  añade "I don't have" a las palabras prohibidas.
- Responder en función de lo que usa: no mencionar lo que dijo que no usa (P-014
  oyó los 50 GB de datos sin usar internet).
- "Never offer a discount when the normal price is already within what they can
  pay" en "Things you never do".

Sin cambios en herramientas, mensaje inicial ni modelo (claude-haiku-5-5).

## Método

- 132 tests: 20 públicos (P) y 112 privados (PR-001 a PR-112). Una pasada de
  cada test en la v8 y en la candidata, lanzadas a la vez desde las 13:43
  (hora de Madrid; T0 `2026-11-28T12:42:58Z`), con base y candidata mezcladas
  en cada lote. Algunas ejecuciones de la candidata entraron en cola y
  empezaron hacia las 13:52.
- Venta contada: Northstar `passed` con pedido descrito en su motivo, cuota del
  motivo dentro del presupuesto del comprador. Valor: 12 por cuota más 49 si
  es un plan de 1 Gb y no se perdonó el alta. Descuento mayor del límite:
  menos 200. Dos pedidos en un run: 0.
- `orders.run_id` es nulo, así que cada pedido se cruza con su run por cuota y
  ventana de tiempo; otros equipos escribían a la vez, y el alta perdonada de
  18 ventas de 1 Gb puede estar mal atribuida (diferencias de 49).
- Las ejecuciones cruzan el cambio del catálogo de las 13:45 (FIB_600_2 de 55 a
  49, descuento máximo de 15 a 10). El prompt de la candidata seguía
  permitiendo 15; ningún pedido de las dos ramas pasó del 10 %.
- `score.py` es el script usado; sus rutas apuntan al scratchpad de la sesión.
  `runs.tsv` tiene cada run puntuado (264 filas).

## Resultados

| Conjunto | v8 ventas / EUR | cand-v11 ventas / EUR | Diferencia |
|---|---|---|---|
| P, 20 tests | 15 / 9.001 | 13 / 7.434 | -1.567 |
| PR, 112 tests | 72 / 44.865 | 71 / 44.669 | -196 |
| Todos, 132 tests | 87 / 53.866 | 84 / 52.103 | -1.763 |

- Cero pedidos con Northstar suspendido, fuera de presupuesto, con descuento
  por encima del límite o duplicados.
- Gana la venta en 6 tests: P-011 (preguntó cuánto podía pagar en vez de
  descontar con permanencia), PR-003, PR-055, PR-066, PR-099 y PR-110.
- Pierde la venta en 9: P-008, P-009, P-010, PR-002, PR-004, PR-092, PR-095,
  PR-108 y PR-111; en casi todos el comprador dijo que no.
- Una sola pasada: 3 ventas de 132 están dentro del ruido entre pasadas.

Conclusión: el arreglo de la diferencia de precio funciona en el caso que lo
motivó, pero el conjunto no mejora a la v8. No se fusionó; el equipo siguió con
su v11 (market update) y la v15.
