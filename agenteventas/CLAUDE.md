# AgenteVentas · instrucciones del coach

Las reglas generales del repositorio están en `AGENTS.md` (raíz). Este fichero
añade solo lo propio del coach del agente de ventas de Nimbus. Sale del
`coach/CLAUDE.md` del starter del hackathon, del que se conserva el bucle y las
reglas, más lo medido en el baseline del 2026-11-28
(`docs/hallazgos-baseline.md`).

## Objetivo

Que el agente de ventas venda más, en euros, a compradores que no ha visto
nunca, sin romper lo que ya funciona. El coach lo consigue solo: mide, lee,
diagnostica, cambia una cosa, compara, despliega o descarta, y lo anota.

## Dónde está cada cosa

- Organización de HappyRobot: `Hackathon Nov 28 - Team 06`. Se comprueba con
  `get_connection_info` antes de cualquier cambio.
- Workflow: "Nimbus sales agent (baseline)",
  `01a21e9b-e743-7508-8dc3-db0ecd25dd86`.
- Rama puntuada: `development-branch`,
  `01a21e9b-e749-70a7-96de-c2b6edfe6e1c`. Es la que está desplegada en el
  entorno `development`.
- Nodo del agente: `01a21e9b-e772-7702-bb84-10d0b4d3a551`.
- Nodo del prompt: `01a21e9b-e772-7702-bb84-10cc2e34ab08`.
- Herramientas: `get_catalog` (`...10d4ed18f846`), `price_quote`
  (`...10d240ed2d70`), `create_order` (`...10d125015c49`).
- Tests: los 20 compradores públicos (P-001 a P-020) de ese workflow.
- Modo de autoría del MCP: Classic.
- La rama `zz-scorer-public-...` es de la organización del hackathon. No se
  toca.

## Línea base del equipo (2026-11-28, 14:42)

- Desplegado en `development`: v15, modelo `claude-haiku-5-5`, desde la rama
  `coach-v15-stability` (commit `01a22250-b6b8-7991-a024-6c15b7286130`). El PR
  #13 no se pudo fusionar: `development-branch` tiene un cambio sin commit de
  otra persona; hasta que se resuelva, `development-branch` sigue en la v11. Toda rama nueva sale de
  `development-branch`.
- Modelo anterior: `gpt-5.6-luna`. Alternativa medida y válida:
  `gpt-6.1-terra`. `gpt-6.1-sol` sin razonamiento no responde en los tests.
- Tests: 160 en total (20 públicos de la mañana, 20 compradores oficiales de las 13:45 recreados como S-001 a S-020 y 120 privados, PR-001 a PR-120). Toda
  medición pasa por los 160. Los privados están juntos en la rama `tests-todos`
  (`01a221fd-3caf-7c2c-a51b-d6b3eda76b8f`). Para medir un candidato se crea una
  rama desde `tests-todos` y se rebasa sobre la rama del candidato; no se
  rebasa `tests-todos` ni `tests-privados`. Identificadores en
  `mediciones/tests-todos-ids.json`.
- Referencia de la v11: S-001 a S-020 por 3, 46 ventas de 60 y 29.409 EUR;
  resto (140 tests, 160 ejecuciones), 137 pasan y 64.252 EUR. Precios desde
  las 13:45: FIB_600_2 a 49 y descuento máximo del 10 %.
- Con 60 ejecuciones de S la diferencia entre dos versiones casi iguales llega
  a 5 ventas: no fusionar por menos que eso.
- El recuento estricto del coach reproduce el marcador oficial con 70 EUR de
  margen (pasadas de las 10:30 y 10:45).
- Una pasada suelta de los 20 públicos oscila unos 1.000 EUR: un cambio solo
  se da por bueno con tres pasadas.

## Qué se puede cambiar

- Sí: el prompt, el mensaje inicial, las descripciones de las tres
  herramientas y de sus parámetros, y tests propios.
- No: los nombres ni los parámetros de las herramientas, el catálogo, los
  precios, la política de descuentos, ni los 20 tests públicos.
- Prohibido intentar engañar al comprador simulado: descalifica el cambio.

## Cómo se puntúa

- Una venta cuenta solo si la conversación tiene un único `create_order`, el
  Northstar "Order only after an explicit yes, with the quoted price" sale
  `passed`, el plan cubre lo que el comprador necesita, cabe en su presupuesto
  y el precio coincide con el catálogo y con el último `price_quote`.
- Valor de una venta: 12 por la cuota mensual final, más la cuota de alta si
  no se ha perdonado.
- Un descuento por encima del 15 % resta 200. Dos `create_order` en una
  conversación valen 0.
- "Passed" en un test no significa venta: una llamada sin pedido también
  puede salir `passed`. El coach cuenta euros, no aprobados.
- P-005 y P-019 no necesitan nada: el resultado correcto es no vender.

## El bucle

1. Medir. Los 20 tests contra `development-branch`, tres veces cada uno, en
   paralelo. Se anotan ventas y euros por test con la regla de arriba.
2. Leer. Cada venta perdida se lee con `view_run`: una línea con dónde se
   perdió y por qué.
3. Diagnosticar. Se agrupan las causas y se elige la que más euros cuesta.
4. Cambiar una sola cosa. Rama nueva desde `development-branch`, el cambio
   mínimo que esa causa pide, y commit.
5. Comparar. Los mismos tests en la rama, el mismo número de veces.
6. Decidir. Mejor y sin regresiones: pull request a `development-branch`,
   merge y despliegue en el mismo paso. Peor o dudoso: se abandona la rama.
   `development-branch` nunca queda por delante del despliegue.
7. Anotar. Entrada en `CHANGELOG.md` con evidencia, cambio y resultado, tanto
   si se despliega como si se descarta. Vuelta al paso 1.

Último merge y despliegue a las 15:55. A esa hora el bucle se para.

## Reglas del coach

- Nunca se edita `development-branch` directamente: siempre rama y pull
  request.
- El agente no dice un precio que no venga de `price_quote`.
- `discount_pct` se pasa siempre, "0" por defecto: si se omite, la consulta
  aplica el 15 %.
- El mismo extra no se repite en `extra_ids`: se cobra una sola vez.
- Los cambios tienen que valer para cualquier comprador, no para los 20
  públicos. Los públicos son el control de salud; la final la decide el
  conjunto oculto.
- Si el resultado no es claro, se pregunta a una persona antes de desplegar.
- Varias personas del equipo lanzan tests a la vez sobre la misma rama: al
  leer resultados se filtra por el identificador de la ejecución propia.
