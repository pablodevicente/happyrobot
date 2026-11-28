# Traspaso: propuestas de arquitectura y prueba de la propuesta 3

Fecha: 2026-11-28, 12:55. Sesión que cierra: propuestas de arquitectura sobre
la v7 y medición de la propuesta 3.

## Qué se hizo

1. Propuestas de arquitectura para la v7: `docs/propuestas-arquitectura-v7.md`
   (cinco propuestas, con una tabla de estado al final).
2. Prueba de la propuesta 3 (respuesta honesta a preguntas de contenido de
   TV): `mediciones/v8-grounded-tv.md` y la entrada `v8-grounded-tv` del
   `CHANGELOG.md`. Resultado: descartada, porque vende 0 de 12 frente a 5 de 27
   de la v7.

## Estado en HappyRobot

- Desplegada en `development`: la v8 de otra sesión (12:37, rama
  `coach-v8-extras-coverage`, merge `f366cc5`). No la tocó esta sesión.
- Ramas de esta sesión, sin fusionar y sin borrar:
  - `coach-v8-grounded-facts` (`01a221f0-e35e-774d-95da-95889d235b42`):
    v7 con el cambio de la respuesta de TV.
  - `tests-tv-v8-grounded` (`01a221f1-aa1b-74ba-b5b6-3b12151428a8`):
    `tests-tv-objeciones` con el mismo cambio y los 12 tests PR-101 a PR-112
    recreados (en la rama de origen no estaban en el commit).
- Sesión de autoría del MCP usada: Classic. Para seguir, abrir una nueva.

## Cosas útiles que se aprendieron

- `get_prompt_editing_context` falla con "component.view", pero
  `get_node_schema` sobre el nodo del prompt
  (`01a21e9b-e772-7702-bb84-10cc2e34ab08`) devuelve el texto completo del
  prompt en `current_values.prompt`. `update_prompt` con `find_replace` funciona.
- Los tests adversariales viven en cada rama y, si se crearon sin commit, no
  se copian al hacer una rama nueva desde ella: hay que recrearlos con
  `create_adversarial_test` (semilla de disparo
  `01a21e9b-e772-7702-bb84-10d320235269`, modo `whole_run`, entorno
  `development`).
- `get_adversarial_test_runs` de un test público devuelve el historial de
  todas las ramas y suele superar el límite de salida: se guarda en un
  fichero y se filtra por `branch_name` con Python.
- La nota del Northstar en `audit_remarks` dice si hubo `create_order`; basta
  para contar pedidos sin abrir cada conversación.

## Pendiente

- Decisión del equipo (en `vault/index/dudas-pendientes.md`): quitar o no la
  afirmación falsa del fútbol, sabiendo que cuesta unas 5 de cada 27 ventas en
  preguntas de contenido de TV.
- Propuesta de v9 de otra sesión: `docs/propuesta-mejora-detalles-fuera-de-catalogo.md`.
  Su punto 1 es esta respuesta honesta; los puntos 2 a 5 son los que pueden
  compensar las ventas perdidas.
- Sin probar: prompt por fases (propuesta 1) y tabla de decisión de plan
  (propuesta 4). Habría que medirlas sobre la v8, no sobre la v7.
- Siete ejecuciones de la candidata seguían en curso a las 12:45 y no se
  contaron, una de cada uno de P-002, PR-102, PR-103, PR-105, PR-106, PR-107 y
  PR-110. No cambian la decisión salvo que vendieran las siete.
- Último merge y despliegue a las 15:55.
