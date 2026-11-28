# Estado de la batida de arquitectura (traspaso vivo)

Plan: `agenteventas/docs/planes/20261128-arquitectura-v7.md`. Ramas de
HappyRobot: `datos/ramas.json`. Sesión de autoría MCP (Classic):
`487fb5b9-d1ed-440c-b0c1-7edc285178c6`; si caduca, se abre otra en Classic.

## 13:45

- Hecho: fase 1 (`v7/prompt.md`, `v7/config.json`, `datos/tests.json`,
  `datos/tests-todos-raw.json`) y fase 2 (ramas C00 y S1 a S8; la ablación
  quita cada sección con `update_prompt` `section_replace` con contenido
  vacío, sin commit).
- En marcha:
  - Lanzadores de Claude Haiku: v7 repetición 1 y 2 (132 tests cada una,
    `runs/c00-v7-r1.jsonl` y `-r2.jsonl`) y ablación (8 x 30,
    `runs/abl-S<n>-r1.jsonl`).
  - Codex 1: celdas C01 a C06 en `celdas/` y `verificar_celdas.py`.
  - Codex 2: `puntuar.py`, `test_puntuar.py`, `datos/necesidades.json`.
- Siguiente: al llegar las celdas, crear una rama por celda desde
  `arq-c00-v7` (prompt con `update_prompt` `full_replace`, descripciones con
  `update_tool`), comprobar y lanzar los 99 tests de iteración x1.
- Ejecución de prueba suelta: PR-001 en C00, `c3c9d534-9527-41c9-880c-323016679aeb`
  (no está en los jsonl; no cuenta).
## 13:45 (segunda parte)

- Hecho y validado: `puntuar.py` (13 tests OK; ahora indexa todas las
  páginas de `runs/raw/**`), celdas C01 a C06 (`verificar_celdas.py` OK),
  lanzamientos C00 r1 y r2 (132 + 132) y ablación S1 a S8 (240,
  `runs/abl-s<n>-r1.jsonl`).
- En marcha: C00 r3; tres agentes Sonnet montan C01..C06 en ramas
  (`datos/ramas-c0X-c0Y.json`) y lanzan 99 tests x2 por celda
  (`runs/C0X-r1.jsonl`, `-r2.jsonl`); recolector 1 (`runs/raw/todos/`,
  `runs/orders.json`).
- La cola ya no retrasa: los runs empiezan al momento y duran 45 a 90 s.
- Siguiente: puntuar C00 y ablación, tabla de fallos de la v7 (leer
  transcripciones de ventas perdidas con view_run), recolección final tras
  las celdas, finalistas, reservado, informe y ADR.
- `get_adversarial_test_runs` no pagina (nextCursor null): un fichero por
  test basta para todas las celdas.

## 13:50

- Lanzado todo: C00 x3 (132 tests), ablación S1..S8 x1 (30 tests), C01..C06
  x2 (99 tests de iteración). Ramas en `datos/ramas*.json`.
- `puntuar.py` enlaza pedidos sin run_id por ventana y cuota de la nota
  del Northstar (orders.run_id viene vacío); Northstar not_applicable = sin
  pedido. Reproduce la v7 pública del equipo (8.590 medidos, 9.053 aquí,
  IC 6.189 a 12.246).
- Tabla de fallos: `datos/fallos-v7.tsv` (las filas n/a son runs que en
  realidad vendieron, por un fallo de detección ya corregido; las 10
  pérdidas reales son P-002, P-003, P-011, P-013, PR-002, PR-004, PR-066,
  PR-085, PR-098, PR-105).
- En marcha: recolector final (`runs/raw/final/`, `runs/orders.json`,
  `runs/consumo.json`).
- Siguiente: `python puntuar.py --celdas C01,...,C06 --ref C00 --conjunto
  dev --salida runs/matriz-dev.md`; ablación con `--conjunto todos`; elegir
  2 finalistas; si gana alguna, lanzar ganadora en los 33 de reserva x2
  (C00 ya tiene x3 en reserva); informe `mediciones/arquitectura-v7.md` y
  ADR en `vault/adrs/`.
- Límite: los prompts de C01 a C06 se pegaron en HappyRobot a mano por los
  agentes y se comprobaron a ojo, no por script.

- Observado: la cola de la plataforma retrasa cada run unos 6 minutos
  cuando otras sesiones lanzan baterías (`baseline-v8-all-tests`).

## 14:10

- Recogida final hecha (`runs/raw/final/`, `runs/orders.json` 1.474 filas). El
  consumo de tokens queda bloqueado: `view_run_usage` da `billing.view` denegado.
- Hallazgo: la plataforma bajó FIB_600_2 de 55 a 49 EUR entre las 12:39:50 y
  las 12:40:01 UTC (Twin `catalog`). `puntuar.py` usa el precio vigente al crear
  el pedido (test nuevo, 14 OK).
- Matriz dev (`runs/matriz-dev.md`): ninguna celda supera a C00. Las mejores son
  C03 (-2.596, IC -5.593 a +6) y C05 (-2.817). Control con C00 r1+r2 y
  FIB_600_2 revalorado a 55 (`diag_justo.py`): C04 -2.635 (IC -6.116 a +208),
  C03 -3.157.
- Sesgo de carga: la duración (y algo la venta) depende de la hora, no de la
  celda (`diag_carga.py`; C00 r3 a las 12:26 UTC vende 59 % frente a 67 % en
  r1). La latencia de la matriz no es comparable entre celdas.
- En marcha: ronda intercalada C00 (celda I00) y C03 (celda I03) a la vez en los
  99 dev x1 (`runs/int-a.jsonl`, `int-b.jsonl`; lotes en
  `datos/lote-intercalado-*.json`).
- Siguiente: recoger esos runs (get_adversarial_test_runs a `runs/raw/int/`,
  pedidos a `runs/orders.json`), `python puntuar.py --celdas I00,I03 --ref I00
  --conjunto dev`; informe y ADR.

## 14:35 (cerrada)

- El usuario cierra la batería: no parece que vaya a mejorar. Se mantiene la
  v7 (ADR `vault/adrs/0002-arquitectura-prompt-v7.md`; informe
  `agenteventas/mediciones/arquitectura-v7.md`).
- La ronda intercalada (198 runs) quedó lanzada y sin recoger; los pasos para
  puntuarla están al final del informe.
- Guía del tipo de tarea: `agenteventas/arquitectura/AGENTS.md`.
- No se fusionó ni desplegó nada en HappyRobot. Las ramas `arq-*` siguen
  abiertas, con los cambios sin commit.
