# Plan: rediseño de la arquitectura del prompt de la v7 elegido con datos

Fecha: 2026-11-28, 13:05. Sesión principal en el worktree
`.claude/worktrees/arquitectura-v7` (rama git `arquitectura-v7`). Todo el
material de trabajo está en `agenteventas/arquitectura/`.

Este fichero es a la vez el plan y el traspaso: la sección "Estado" se
actualiza al acabar cada fase para que otra sesión pueda continuar.

## Decisiones del usuario (13:05 a 13:10)

1. Alcance recortado, resultado antes de las 15:30 (congelación a las 15:55).
2. Las arquitecturas multinodo se emulan dentro del único nodo (la guía,
   sección 6, solo deja cambiar el prompt, el mensaje inicial y las
   descripciones de las herramientas).
3. No hay ANTHROPIC_API_KEY, así que no hay arnés local: se evalúa en ramas
   de HappyRobot con el comprador simulado y el Northstar oficiales. Ninguna
   rama se fusiona ni se despliega sin confirmación.
4. Línea base: la v7 (commit `01a221e7-f0ca-7db1-b236-b25aa51eabe7`), aunque
   lo desplegado sea la v8.
5. Delegación pedida: subagentes de Codex (ChatGPT) para el código y los
   prompts; lanzadores de Claude con MCP para las baterías.

## Diseño

- Conjuntos: los 132 tests de la rama `tests-todos`. Reservado (no se mira
  mientras se itera) = suites R del equipo, 33 tests internos
  (`datos/tests.json`, campo `suite`). Iteración = 99 (20 públicos + 79
  internos).
- Puntuación: regla estricta de `agenteventas/CLAUDE.md` ("Cómo se puntúa"),
  con el Northstar oficial de cada run (`audit_remarks`) y los pedidos de la
  tabla Twin `orders` enlazados por `run_id` = `target_run_id`.
- N: 2 repeticiones por test en la v7 (propuesta inicial 3; se baja por la
  cola de la plataforma, que hace esperar unos 6 minutos a cada run cuando
  hay otras sesiones lanzando). Celdas: 1 repetición en cribado, 2 en las dos
  finalistas.
- Ablación: 8 ramas, una por sección de nivel 2 quitada, sobre un
  subconjunto fijo de 30 tests de iteración (semilla 7,
  `datos/subconjunto-ablacion.json`), 1 repetición.
- Matriz (factorial fraccionado, `celdas/README.md` cuando exista):

  | Celda | Arquitectura | Granularidad | Catálogo |
  |---|---|---|---|
  | C00 | prompt único (v7) | - | prompt |
  | C01 | prompt único corto | - | herramienta |
  | C02 | enrutador + especialistas | 3 | prompt |
  | C03 | enrutador + especialistas | 6 | herramienta |
  | C04 | máquina de estados | 3 fases | herramienta |
  | C05 | máquina de estados | 6 fases | prompt |
  | C06 | v7 + validador final | - | prompt |

- Decisión: bootstrap emparejado por test (2.000 remuestreos, semilla 7) de
  la diferencia de EUR por pasada frente a C00 y McNemar exacto sobre venta
  sí/no por test. Gana la celda con IC 95 % de la diferencia por encima de 0,
  ninguna categoría marcada EMPEORA y latencia dentro del umbral. Umbral de
  latencia propuesto: mediana de duración por conversación no más de un 25 %
  por encima de la v7 (y p90 no más de un 40 %); por turno solo si se
  consiguen los turnos.
- Confirmación: la ganadora y la v7 en los 33 reservados, 2 repeticiones.

## Fases y quién las hace

| Fase | Qué | Quién | Salida |
|---|---|---|---|
| 1 | Material: prompt, herramientas, Northstar, catálogo, tests | sesión principal | `v7/`, `datos/` |
| 2 | Ramas de HappyRobot: C00 y S1 a S8 | sesión principal | `datos/ramas.json` |
| 3 | Lanzar v7 x2 (132 tests) y ablación (8 x 30) | lanzadores Claude Haiku | `runs/*.jsonl` |
| 4 | Prompts de las celdas C01 a C06 y su check | Codex gpt-6.1-terra | `celdas/`, `verificar_celdas.py` |
| 5 | Puntuador y estadística | Codex gpt-6.1-terra | `puntuar.py`, `test_puntuar.py`, `datos/necesidades.json` |
| 6 | Ramas C01 a C06 y lanzar 99 tests x1 en cada una | sesión principal + lanzadores | `runs/` |
| 7 | Recoger resultados (runs crudos y pedidos) | recolectores Claude | `runs/raw/`, `runs/orders.json` |
| 8 | Tabla de fallos de la v7 | Codex o sesión principal | informe |
| 9 | Finalistas x2, reservado, informe y ADR | sesión principal | `mediciones/arquitectura-v7.md`, ADR |

## Cómo recoger resultados (fase 7)

1. Por celda y test: `get_adversarial_test_runs(testId, branchId,
   useCaseId)`. Devuelve los runs de todas las ramas (unos 50 KB): se guarda
   la salida cruda en `runs/raw/<celda>/<code>.json` y `puntuar.py` filtra
   por los `scenario_run_id` de `runs/*.jsonl`.
2. Pedidos: `query_twin` sobre `orders` con `created_at` posterior a las
   12:10 UTC del 2026-11-28, en tramos de menos de 500 filas, a
   `runs/orders.json`.
3. `python puntuar.py --celdas C00,... --ref C00 --conjunto dev --salida ...`.

## Estado

Se actualiza al cerrar cada fase. Ver la sección del mismo nombre en
`agenteventas/arquitectura/ESTADO.md`.
