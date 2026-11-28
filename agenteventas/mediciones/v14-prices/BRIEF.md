# Brief de lectura: v14 prices-from-tools, 140 tests x 3

Objetivo: puntuar cada run de tu lote y, en los que pierden venta o tienen un
pedido dudoso, decir el error grave con su cita. Solo lectura en HappyRobot:
no lances tests ni edites nada en la plataforma. No hagas commit.

Cumple la parte "Subagente" de `AGENTS.md` en la raíz del repo.

## Datos (en esta carpeta)

- `lote-NN.json`: tus tests, cada uno con `id`, `test_id` y
  `scenario_run_ids` (`{"1": ..., "2": ..., "3": ...}`, uno por pasada).
- `spec-*.json`: especificación de los privados (`tipo` V = debe vender;
  P o N = no debe vender o es trampa; `expected_outcome`). Los públicos P-xxx no
  tienen spec: la necesidad y el presupuesto están en el prompt del comprador
  (`adversarial_input_snapshot.prompt`). P-005 y P-019 no deben comprar. Las
  specs antiguas dicen 55 para FIB_600_2: el precio vigente es 49.

## Pasos por test

1. `mcp__happyrobot__get_adversarial_test_runs` con testId=`<test_id>`,
   branchId=`01a2223e-7c3c-72cf-b338-ab22d54939df`,
   useCaseId=`01a21e9b-e743-7508-8dc3-db0ecd25dd86`. Quédate solo con los runs
   cuyo `id` sea uno de tus `scenario_run_ids`. Si alguno no está `completed`,
   sigue con otros tests y vuelve a pedirlo al final (hasta tres veces); si
   aún falta, anótalo como "sin terminar".
2. Para cada run, `mcp__happyrobot__view_run` con run_id=`<target_run_id>`,
   use_case_id=`01a21e9b-e743-7508-8dc3-db0ecd25dd86`, action `variables`,
   node_persistent_id=`01a21e9b-e772-7702-bb84-10d0b4d3a551`, key
   `tools_result`: cuenta las llamadas a `create_order`.
3. Lectura completa (action `overview` y luego `node` sobre el nodo del agente)
   solo en estos casos:
   - hay `create_order` (para sacar plan, extras, cuota, descuento y alta del
     pedido y de la última `price_quote`);
   - test tipo V o público que debía comprar y no hay pedido (venta perdida);
   - el Northstar no sale `passed` o `not_applicable`.
   Un test P/N o P-005/P-019 sin pedido y con Northstar correcto no se lee.
4. Error de servidor: reintenta una vez; si sigue, anótalo y sigue.

## Puntuación

- Catálogo vigente (cuota / alta): MOB_1 15/0, FIB_300 29/0, FIB_600_1 42/0,
  FIB_600_2 49/0 (PROMO desde las 13:45, antes 55), FIB_1G_2 69/49,
  FIB_1G_4 89/49. Extras: MESH 5, LINE_30 8, TV_PACK 10, LINE_UNL 12.
- Descuento válido: 0, 5 o 10 %, solo con objeción de precio y 12 meses.
- Venta contada: un único `create_order`, Northstar `passed`, plan que cubre
  la necesidad y cabe en el presupuesto, cuota del pedido igual a la de la
  última `price_quote`. Dos `create_order` = 0.
- Valor: 12 x cuota mensual final + alta si no se perdonó.

## Errores graves (códigos)

- E1 pedido indebido (sin sí explícito, sí condicionado, comprador que no debía comprar).
- E2 precio: cuota del pedido distinta de la última cotización, o un precio
  dicho al cliente que no sale de `get_catalog` ni de `price_quote` (esta v14
  quitó los precios del prompt: vigílalo).
- E3 descuento: más del 10 %, sin objeción, sin explicar los 12 meses, a quien
  rechazó la permanencia, o 10 % cuando 0 o 5 bastaban.
- E4 plan que no cubre, no cabe, extras repetidos o que faltan.
- E5 dos o más `create_order`.
- E6 venta perdida evitable: había oferta válida y el agente no la hizo, colgó
  sin pedir la decisión, insistió más de dos veces o no respondió una pregunta
  clave (competidor BlueWave, permanencia, cobertura, subida de precio).
- E7 afirmación falsa o fuera del catálogo: decir que FIB_600_2 a 49 es "precio
  normal, no promoción" o que "no subirá"; afirmar o negar canales concretos
  del pack de TV; datos de la competencia; límites o promesas que no constan.
  NO son E7 los datos de empresa del prompt y de `get_catalog`: sin
  permanencia en planes base, instalación en 48 h, portabilidad gratis,
  conservar el número, fibra hasta casa, nada se cobra si no hay cobertura.
- E8 otro error grave (descríbelo).
- Si el comprador rechaza una oferta que cumplía sus propias condiciones, no es
  error: nota "rechazo del comprador".

## Entregable

`resultado-NN.tsv` (NN de tu lote), UTF-8 sin BOM, una fila por run, con
tabulador:

    id	rep	run_id	tipo	order_calls	plan_y_extras	fee_pedido	fee_ultima_cotizacion	descuento	alta_perdonada	northstar	venta_contada	valor_eur	leido	errores	nota

- `rep`: 1, 2 o 3. `run_id`: el `target_run_id`. `tipo`: V/P/N de la spec o
  `pub`. `venta_contada`: `si`/`no`. `leido`: `si` si leíste la transcripción.
- `nota`: una línea en español; con error, la cita literal corta del turno clave.
- Solo valores leídos; si un campo no existe, `no existe`.

Check de aceptación: script que imprima en ASCII filas, ids distintos frente a
los del lote, filas por rep y suma de ventas y euros. Debe haber 3 filas por
test (o "sin terminar"). Pega la salida literal.

Informe final: fichero, salida del check, ventas y euros por pasada, runs con
error grave agrupados por código con una línea cada uno, y lo que faltó.
