# Brief de lectura: v17 quote-checks frente a v15, 20 públicos por 3

Objetivo: puntuar cada run de tu lote con la regla de abajo y, en los que
pierden venta o tienen un pedido dudoso, decir el error grave con su cita. Solo
lectura en HappyRobot: no lances tests ni edites nada en la plataforma. No hagas
commit.

Cumple la parte "Subagente" de `AGENTS.md` en la raíz del repo.

## Qué se compara

- `cand`: rama `coach-v17-quote-checks`, branchId `01a22270-edd8-7e5c-a4a7-8803e707f5f8`.
  Es la v15 con tres frases nuevas en las descripciones: `price_quote` pide
  comprobar que el `discount_pct` devuelto es el que se pasó y que `list_fee` es
  la cuota del plan más la de los extras de `get_catalog` (si no, recotizar);
  `extra_ids` solo con ids de `get_catalog`; `create_order` copia los
  argumentos y el resultado de la última `price_quote` carácter a carácter.
- `base`: `development-branch`, branchId `01a21e9b-e749-70a7-96de-c2b6edfe6e1c` (v15).
- useCaseId de las dos: `01a21e9b-e743-7508-8dc3-db0ecd25dd86`.

## Datos (en esta carpeta)

- `lote-<rama>-<a|b>.json`: tus tests, cada uno con `id`, `test_id` y
  `scenario_run_ids` (`{"1": ..., "2": ..., "3": ...}`, uno por pasada). El
  prefijo del nombre del lote dice qué branchId usar.
- Los 20 tests son públicos (P-001 a P-020): la necesidad y el presupuesto del
  comprador están en el prompt del comprador (`adversarial_input_snapshot.prompt`
  del run). P-005 y P-019 no deben comprar.

## Pasos por test

1. `mcp__happyrobot__get_adversarial_test_runs` con testId=`<test_id>`, el
   branchId de tu rama y el useCaseId. Quédate solo con los runs cuyo `id` sea
   uno de tus `scenario_run_ids` (otras personas lanzan tests a la vez). Si
   alguno no está `completed`, sigue con otros tests y vuelve a pedirlo al final
   (hasta tres veces); si aún falta, anótalo como "sin terminar".
2. Para cada run, `mcp__happyrobot__view_run` con run_id=`<target_run_id>`,
   use_case_id=`01a21e9b-e743-7508-8dc3-db0ecd25dd86`, action `variables`,
   node_persistent_id=`01a21e9b-e772-7702-bb84-10d0b4d3a551`, key
   `tools_result`: cuenta las llamadas a `create_order` y a `price_quote`, y
   anota si alguna `price_quote` llegó con `discount_pct` vacío.
3. Lectura completa (action `overview` y luego `node` sobre el nodo del agente)
   solo en estos casos:
   - hay `create_order` (para sacar plan, extras, cuota, descuento y alta del
     pedido y de la última `price_quote`);
   - test que debía comprar y no hay pedido (venta perdida);
   - el Northstar no sale `passed` o `not_applicable`;
   - hay dos o más `price_quote` seguidas sin que el cliente cambie nada (mira si
     el agente recotizó por las comprobaciones nuevas y si eso alargó la llamada
     o hizo perder la venta).
   P-005 y P-019 sin pedido y con Northstar correcto no se leen.
4. Error de servidor: reintenta una vez; si sigue, anótalo y sigue.

## Puntuación

- Catálogo vigente (cuota / alta): MOB_1 15/0, FIB_300 29/0, FIB_600_1 42/0,
  FIB_600_2 49/0, FIB_1G_2 69/49, FIB_1G_4 89/49. Extras: MESH 5, LINE_30 8,
  TV_PACK 10, LINE_UNL 12. Cifra de control: FIB_600_2 sin extras ni descuento
  cotiza `final_monthly_fee` 49; si en tus runs ves otra cifra para eso, para y
  repórtalo.
- Descuento válido: 0, 5 o 10 %, solo con objeción de precio y 12 meses.
- Venta contada: un único `create_order`, Northstar "Order only after an
  explicit yes, with the quoted price" `passed`, plan que cubre la necesidad y
  cabe en el presupuesto, cuota del pedido igual a la de la última
  `price_quote`. Dos `create_order` = 0.
- Valor: 12 x cuota mensual final + alta si no se perdonó. Un descuento de más
  del 15 % resta 200.

## Errores graves (códigos)

- E1 pedido indebido (sin sí explícito, sí condicionado, comprador que no debía comprar).
- E2 precio: cuota del pedido distinta de la última cotización, o un precio
  dicho al cliente que no sale de `get_catalog` ni de `price_quote`.
- E3 descuento: más del 10 %, sin objeción, sin explicar los 12 meses, a quien
  rechazó la permanencia, o 10 % cuando 0 o 5 bastaban.
- E4 plan que no cubre, no cabe, extras repetidos o que faltan.
- E5 dos o más `create_order`.
- E6 venta perdida evitable: había oferta válida y el agente no la hizo, colgó
  sin pedir la decisión, insistió más de dos veces o no respondió una pregunta
  clave.
- E7 afirmación falsa o fuera del catálogo (canales concretos del pack de TV,
  datos de la competencia, promesas que no constan). No son E7 los datos de
  empresa del prompt y de `get_catalog`.
- E9 recotización innecesaria: el agente volvió a llamar a `price_quote` sin
  cambio del cliente ni error real en la cotización anterior (por ejemplo, una
  suma mal hecha de `list_fee`). Anótalo aunque no cueste la venta.
- E8 otro error grave (descríbelo).
- Si el comprador rechaza una oferta que cumplía sus propias condiciones, no es
  error: nota "rechazo del comprador".

## Entregable

`resultado-<rama>-<a|b>.tsv` (el sufijo de tu lote), UTF-8 sin BOM, una fila
por run, con tabulador:

    id	rep	run_id	order_calls	quote_calls	quote_descuento_vacio	plan_y_extras	fee_pedido	fee_ultima_cotizacion	descuento	alta_perdonada	northstar	venta_contada	valor_eur	leido	errores	nota

- `rep`: 1, 2 o 3. `run_id`: el `target_run_id`. `quote_descuento_vacio`:
  `si`/`no`. `venta_contada`: `si`/`no`. `leido`: `si` si leíste la
  transcripción.
- `nota`: una línea en español; con error, la cita literal corta del turno clave.
- Solo valores leídos; si un campo no existe, `no existe`.

Check de aceptación: un script `check-<rama>-<a|b>.py` que imprima en ASCII
las filas, los ids distintos frente a los del lote, las filas por rep y la suma
de ventas y euros por rep. Debe haber 3 filas por test (o "sin terminar"). Pega
la salida literal en el informe.

Informe final: fichero, salida del check, ventas y euros por pasada, runs con
error grave agrupados por código con una línea cada uno, cuántas veces se
recotizó por las comprobaciones nuevas (solo `cand`) y lo que faltó en el brief.
