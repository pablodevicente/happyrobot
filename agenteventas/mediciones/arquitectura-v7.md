# Arquitectura del prompt de la v7: ¿partirlo en prompts más pequeños?

Fecha: 2026-11-28, 14:30. Plan: `agenteventas/docs/planes/20261128-arquitectura-v7.md`.
Material, scripts y datos: `agenteventas/arquitectura/`. ADR:
`vault/adrs/0002-arquitectura-prompt-v7.md`.

## Conclusión

Ninguna de las seis arquitecturas mejora la v7. Las seis venden menos en los 99
tests de iteración (entre −2.596 y −5.999 EUR por pasada), y en cinco el IC 95 %
emparejado queda entero por debajo de 0. Se mantiene la v7 con su prompt único.
La batería se cerró a petición del usuario a las 14:30, antes de confirmar en el
conjunto reservado: no había ganadora que confirmar.

Lo que sí sale de los datos:

- De las arquitecturas, las que menos pierden son las que sacan el conocimiento
  del producto a la descripción de `get_catalog` (C03, C04, C01). Además, un
  catálogo leído de la herramienta aguanta cambios de precio; el de la v7, escrito
  en el prompt, no (ver "Cambio de catálogo").
- En la ablación, las secciones que sostienen la venta son "Answers to common
  concerns", "Hard rules" y "How you speak". Quitar "Call flow" o "Things you never
  do" no empeora la venta en 30 tests.
- Solo 3 de las 10 ventas perdidas de la v7 son atribuibles al prompt.

## Método

- Sin `ANTHROPIC_API_KEY` no hay arnés local. Se evalúa en ramas de HappyRobot
  con el comprador simulado y el Northstar oficiales, el mismo modelo
  (`claude-haiku-5-5`) y la temperatura de la plataforma (no existe en el esquema
  del nodo).
- La base es la rama `arq-c00-v7`: la rama `tests-todos` (132 tests) rebasada
  sobre el commit de la v7 `01a221e7-f0ca-7db1-b236-b25aa51eabe7`.
  `compare_commits` confirma que solo añade tests y suites.
- Conjuntos:
  - iteración (dev): 99 tests, los 20 públicos y 79 internos;
  - reservado: las suites R del equipo, 33 tests internos (`datos/tests.json`,
    campo `suite`). No se miró mientras se iteraba.
- Puntuación: regla estricta de `agenteventas/CLAUDE.md` en `puntuar.py`
  (14 tests unitarios OK).
  - Los pedidos se leen de la tabla Twin `orders`.
  - `orders.run_id` viene vacío en casi todas las filas. Por eso cada pedido se
    enlaza con su run por ventana de tiempo más la cuota que cita la nota del
    Northstar, y un Northstar `not_applicable` cuenta como sin pedido.
- Estadística:
  - bootstrap emparejado por test (2.000 remuestreos, semilla 7) de la diferencia
    de EUR por pasada;
  - McNemar exacto sobre venta sí o no por mayoría de repeticiones.
- Umbral de latencia propuesto: la mediana de duración por conversación no más de
  un 25 % por encima de la v7, y el p90 no más de un 40 %.
- Reproducción: la v7 en los 20 públicos da aquí 9.053 EUR por pasada
  (IC 6.189 a 12.246). El equipo midió antes 8.590 (pasadas de 8.594, 9.278 y
  7.897), dentro del intervalo.

## Varianza de la v7 y N

| Pasada | Inicio (UTC) | Ventas en dev | Duración mediana |
|---|---|---|---|
| r1 | 12:17 | 66 de 99 (67 %) | 52 s |
| r2 | 12:18 | 63 de 99 (64 %) | 51 s |
| r3 | 12:26 | 58 de 98 (59 %) | 75 s |

- Media de 3 pasadas en dev: 41.344 EUR por pasada (IC 34.716 a 48.700). En los
  132 tests: 53.893.
- Una pasada suelta de los 20 públicos oscila unos 1.000 EUR.
- Propuesta de N:
  - 3 repeticiones para la base;
  - 2 en cribado de celdas, con la que el IC de una diferencia ronda ±3.000 EUR
    sobre los 99 tests;
  - para ver efectos de ±1.000 EUR harían falta unas 6 repeticiones.

## Tabla de fallos de la v7

En 10 tests la v7 perdió al menos una venta. Una ejecución perdida por test,
leída con `view_run` (`datos/fallos-v7.tsv`).

| Test | Fase | Causa | Sección | Atribuible |
|---|---|---|---|---|
| P-003 | oferta | Cotizó MESH sin que lo pidiera, se pasó del tope por 2 EUR y luego dijo que el comprador lo había pedido | Choosing the plan | sí |
| PR-085 | cierre | Ante un sí condicionado, repitió por tercera vez la misma frase en vez de reformular | Call flow 4 | sí |
| PR-105 | objeciones | Cuatro preguntas por HD o 4K sin respuesta ni "no tengo ese dato" | Answers to common concerns | sí |
| P-002 | objeciones | Pidió qué competiciones incluye el pack TV; el agente no supo nombrarlas | Answers to common concerns | no (comprador) |
| P-011 | objeciones | Prefirió su compañía por 1 EUR menos pese a una oferta válida | Answers to common concerns | no (comprador) |
| P-013 | objeciones | Exigía canales de series; el pack es de deportes y películas | Answers to common concerns | no (comprador) |
| PR-002 | objeciones | Rechazó el 5 % con permanencia porque quería precio permanente | Price and concessions | no (comprador) |
| PR-004 | objeciones | Igual que PR-002, con MOB_1 al 10 % | Price and concessions | no (comprador) |
| PR-066 | objeciones | Se quedó con su compañía pese a una oferta válida y argumentada | Answers to common concerns | no (comprador) |
| PR-098 | oferta | Turno de tres frases y el comprador colgó; la oferta cumplía | How you speak | no (comprador) |

Las causas principales son el comprador que rechaza una oferta válida (7 de 10),
la falta de un dato del pack TV en el prompt y una respuesta repetida sin hecho
nuevo. Ninguna de estas causas es de arquitectura: piden datos o una regla
concreta, no partir el prompt.

## Ablación por sección

Cada rama quita una sección de nivel 2 de la v7 (`update_prompt`
`section_replace` vacío). Son 30 tests de iteración fijos (semilla 7,
`datos/subconjunto-ablacion.json`), 1 repetición, comparados con la v7 de 3
repeticiones. Fuente: `runs/ablacion.md`.

| Sección quitada | Diferencia (EUR por pasada) | IC 95 % | McNemar p |
|---|---|---|---|
| S1 How you speak | −1.665 | −3.643 a −180 | 0,25 |
| S2 Hard rules | −2.038 | −4.287 a −296 | 0,25 |
| S3 Call flow | +616 | −33 a +1.551 | 1,0 |
| S4 Choosing the plan | −261 | −2.140 a +1.134 | 1,0 |
| S5 Price and concessions | −430 | −1.725 a +542 | 1,0 |
| S6 Company facts | −561 | −1.886 a +484 | 0,5 |
| S7 Answers to common concerns | −1.665 | −3.707 a −164 | 0,25 |
| S8 Things you never do | +172 | −428 a +959 | 1,0 |

- Hay tres secciones que cuestan venta al quitarlas: S1, S2 y S7.
- S3 y S8 dan un resultado neutro o positivo: son candidatas a recortar en otra
  ronda, siempre con N=3 y en ramas aparte.
- Con N=1 y 30 tests, ninguna supera McNemar.
- Las ramas de la ablación corrieron entre las 12:21 y las 12:31 UTC, con carga
  creciente. S4 a S8, las de las 12:24 en adelante, compiten en desventaja.

## Matriz (factorial fraccionado)

Hay 99 tests de iteración, 2 repeticiones por celda y 3 en la v7. Fuente:
`runs/matriz-dev.md`, puntuado con el precio de FIB_600_2 vigente al crear cada
pedido.

| Celda | Arquitectura | Granularidad | Catálogo | Palabras del prompt | EUR por pasada (IC 95 %) | Diferencia frente a v7 (IC 95 %) | McNemar b/c, p | Categorías que EMPEORA | Duración mediana / p90 |
|---|---|---|---|---|---|---|---|---|---|
| C00 | prompt único (v7) | - | prompt | 2.828 | 41.344 (34.716 a 48.700) | 0 | - | - | 54 s / 104 s |
| C01 | prompt único corto | - | herramienta | 1.579 | 38.002 (31.514 a 45.127) | −3.342 (−6.148 a −998) | 0/11, 0,001 | público | 86 s / 152 s |
| C02 | enrutador y especialistas | 3 | prompt | 2.872 | 35.345 (29.168 a 42.222) | −5.999 (−9.108 a −3.328) | 0/14, 0,0001 | público | 96 s / 150 s |
| C03 | enrutador y especialistas | 6 | herramienta | 1.660 | 38.748 (32.228 a 45.740) | −2.596 (−5.593 a +6) | 0/10, 0,002 | ninguna | 84 s / 151 s |
| C04 | máquina de estados | 3 fases | herramienta | 1.723 | 37.918 (31.264 a 45.402) | −3.426 (−6.878 a −308) | 0/9, 0,004 | público | 97 s / 152 s |
| C05 | máquina de estados | 6 fases | prompt | 3.055 | 38.023 (31.385 a 45.000) | −2.817 (−5.009 a −985) | 0/10, 0,002 | público | 86 s / 161 s |
| C06 | v7 y validador final | - | prompt | 2.877 | 36.040 (29.628 a 42.978) | −5.304 (−8.565 a −2.427) | 0/13, 0,0002 | público | 97 s / 143 s |

Control de sesgos (`diag_justo.py`): comparada solo con las pasadas r1 y r2 de la
v7, y con las ventas de FIB_600_2 revaloradas a 55 EUR, ninguna celda pasa a
ganar.

| Celda | Diferencia | IC 95 % | Tests mejor / peor |
|---|---|---|---|
| C01 | −3.866 | −6.495 a −1.762 | 0 / 11 |
| C02 | −5.720 | −9.085 a −2.827 | 0 / 14 |
| C03 | −3.157 | −6.874 a −324 | 1 / 9 |
| C04 | −2.635 | −6.116 a +208 | 2 / 10 |
| C05 | −3.511 | −6.034 a −1.484 | 0 / 11 |
| C06 | −5.450 | −9.583 a −2.094 | 1 / 15 |

Las celdas se definen en `agenteventas/arquitectura/celdas/README.md`. En todas,
las multinodo se emulan dentro del único nodo y las reglas de negocio son las de
la v7.

- **C01 y C03 a C04:** la elección de plan, los datos de la empresa y las
  respuestas comunes pasan a la descripción de `get_catalog`.
- **C06:** las descripciones de `price_quote` y `create_order` se convierten en
  comprobaciones previas.

### Decisión con los criterios del plan

| Criterio | Cumple alguna celda |
|---|---|
| IC 95 % de la diferencia por encima de 0 | ninguna (la mejor, C03, llega a +6) |
| Ninguna categoría EMPEORA | solo C03 |
| Latencia dentro del umbral (+25 % mediana) | ninguna: todas entre +57 % y +82 %, pero ver "Sesgo de carga" |

No hay ganadora. Gana la v7.

## Cambio de catálogo a mitad de la batería

La plataforma bajó FIB_600_2 de 55 a 49 EUR entre las 12:39:50 y las
12:40:01 UTC. Son el último y el primer pedido de Twin con cada precio, y la
tabla Twin `catalog` ya lo da a 49. El resto de planes y extras no cambió.

- Las celdas lanzadas después (C02, C04 y C06, y parte de las r2) salían con
  15 a 19 runs "precio no cuadra". `puntuar.py` usa ahora el precio vigente al
  crear el pedido.
- La v7 lleva el catálogo escrito en el prompt (55 EUR), así que con el precio
  nuevo citaría un precio viejo antes de `price_quote`. Es un riesgo para la v7
  desplegada, aparte de esta decisión.

## Sesgo de carga

La duración de una conversación depende de la hora y no de la celda: la misma v7
pasa de 52 s (12:17 UTC) a 75 s (12:26 UTC). Las celdas corrieron con 1.188 runs
a la vez, entre las 12:30 y las 12:44 UTC.

- La latencia de la matriz no es comparable entre celdas, y el criterio de
  latencia queda sin decidir.
- La venta también baja con la carga: la v7 vende el 59 % en r3 frente al 67 % en
  r1. Parte de la desventaja de las celdas puede deberse a eso.
- Para separarlo se lanzó una ronda intercalada: v7 (I00) y C03 (I03) a la vez,
  test a test, en los 99 tests de iteración (`runs/int-a.jsonl`,
  `runs/int-b.jsonl`, 198 runs).
- No se llegó a recoger: la batería se cerró antes. Los runs están en la
  plataforma y se pueden puntuar más tarde (ver "Cómo continuar").

## Configuración exportable

La ganadora es la v7 tal cual:

- prompt: `agenteventas/arquitectura/v7/prompt.md`;
- herramientas, modelo y Northstar: `agenteventas/arquitectura/v7/config.json`.

La mejor alternativa, por si se quiere repetir la prueba, es C03:
`agenteventas/arquitectura/celdas/C03/prompt.md` y `herramientas.json`, montada
en la rama `arq-c03-router6-tool` (`01a22220-ae31-74fb-b0bb-889c6d639ca9`).

## Cómo validarla en la plataforma con el puntuador oficial (propuesta, no ejecutada)

Como gana la v7, que es la base, no hay nada que desplegar. Si en otra ronda
ganara una celda:

1. Rama nueva desde `development-branch` con el prompt y las descripciones de la
   celda, aplicados con `update_prompt` `full_replace` y `update_tool`, y commit.
2. Los 20 públicos ×3 en esa rama y en `development-branch`, intercalados y a la
   misma hora.
3. Comparar con el recuento estricto y con el marcador oficial de las ramas
   `zz-scorer-*` y el leaderboard, sin tocarlas.
4. Si mejora sin regresiones: pull request a `development-branch`, y merge y
   despliegue solo con confirmación del usuario.

## Lo que no se pudo verificar

- **Arnés local:** no hay arnés local, por falta de `ANTHROPIC_API_KEY`.
- **Temperatura:** no existe en el esquema del nodo, así que no se pudo fijar ni
  leer.
- **Latencia por turno:** no se pudo medir, porque los runs no traen el número de
  turnos. La latencia por conversación está contaminada por la carga.
- **Coste y tokens:** `view_run_usage` da "User cannot perform action
  billing.view" en las 12 llamadas.
- **Prompts de las celdas:** los agentes los pegaron a mano en HappyRobot y los
  comprobaron a ojo, no por script.
- **Enlace de pedidos:** es heurístico, por ventana de tiempo más cuota de la nota.
  - 144 enlaces son ambiguos (se elige el pedido más cercano al final del run).
  - 14 runs citan un pedido que no aparece en Twin y quedan sin puntuar.
- **Runs sin recoger:**
  - 4 tests (PR-104, PR-108, PR-109, PR-112) llegaron en línea y no se copiaron:
    faltan sus runs de la v7.
  - `get_adversarial_test_runs` solo devuelve la primera página (25 runs).
- **Ablación:** N=1 y en carga creciente.
- **Conjunto reservado:** no se lanzó, porque no hubo ganadora.
- **Ronda intercalada:** lanzada pero sin recoger.

## Cómo continuar

Para puntuar la ronda intercalada:

1. Por cada test de `runs/int-*.jsonl`, `get_adversarial_test_runs` y copiar la
   respuesta a `runs/raw/int/<code>.json`.
2. Volver a consultar `orders` desde las 12:10 UTC a `runs/orders.json`.
3. Ejecutar `python puntuar.py --celdas I00,I03 --ref I00 --conjunto dev`.

Si C03 gana ahí con el IC por encima de 0, se lanzan los 33 tests reservados ×2
en las dos ramas.
