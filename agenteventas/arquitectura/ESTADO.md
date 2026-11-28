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

- Observado: la cola de la plataforma retrasa cada run unos 6 minutos
  cuando otras sesiones lanzan baterías (`baseline-v8-all-tests`).
