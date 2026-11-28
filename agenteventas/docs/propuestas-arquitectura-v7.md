# Propuestas de arquitectura para la v7

Fecha: 2026-11-28. Agente: v7 en development (commit `51eabe7`, modelo
`claude-haiku-5-5`, prompt de la v5 con cuatro retoques).

Fuentes: `agenteventas/CHANGELOG.md` (v1 a v7), `mediciones/analisis-p002-p005-p013-p019.md`,
`mediciones/v3-budget.md`, la estructura del workflow en `development-branch`
(leída por MCP) y `docs/hackathon-guia.md` (qué se puede cambiar).

Límites: no se ha podido leer el texto del prompt de la v7 (el MCP devuelve
"User cannot perform action component.view", duda abierta) y la medición de la
v7 seguía pendiente. Las propuestas salen de los fallos documentados hasta la
v6 y de los retoques de la v7, no de transcripciones de la v7.

## Cómo es hoy

Nueve nodos: `Web call`, el agente de voz `Nimbus sales agent`, un único nodo
`Prompt` y tres tools que cuelgan de él:

| Tool | Nodo de acción | Qué hace |
|---|---|---|
| `get_catalog` | `Read catalog` (SQL sobre Twin) | Catálogo y hechos de la empresa |
| `price_quote` | `Compute quote` (SQL sobre Twin) | Precio de una combinación con descuento |
| `create_order` | `Write order` (escritura en Twin) | Pedido |

Todo el comportamiento vive en un prompt monolítico (unas 550 palabras en la
v3, más con cada versión) y en las descripciones de las tools. Cada versión ha
añadido reglas al prompt sin quitar ninguna.

Margen de cambio (guía, sección 6): prompt, mensaje inicial y descripciones de
tools. No se cambian nombres ni parámetros de tools, ni lo que hacen, ni se
añaden webhooks ni tablas Twin al workflow puntuado.

## Fallos que siguen abiertos en la v7

1. Afirma o niega contenido que el catálogo no tiene (fútbol sí en P-002,
   series no en P-013). Son 2.017 EUR por pasada sin cobrar.
2. No pregunta cuánto paga hoy ni el presupuesto antes de ofrecer (P-002, P-013).
3. Pedidos sobre un sí condicionado (PR-025 en todos los modelos). La v7 lo
   ataca con una regla de prompt.
4. Insistencia en pedir la decisión (P-010, PR-051, PR-085). La v7 lo ataca con
   una regla de prompt.
5. Riesgo opuesto: cualquier cambio que haga insistir más puede vender a P-005
   y P-019, que no necesitan nada.

## Propuestas, por orden de prioridad

### 1. Prompt como máquina de fases, no como lista de reglas

Qué: reescribir el prompt en cinco fases con condición de salida explícita, y
mover cada regla suelta a la fase donde aplica.

| Fase | Sale cuando |
|---|---|
| Descubrir | Sabe velocidad, líneas, TV, cuánto paga hoy y presupuesto (o el comprador se niega a darlo) |
| Cotizar | Hay un `price_quote` que cubre todas las necesidades y cabe en el presupuesto |
| Objeción | La objeción tiene respuesta concreta (precio frente a lo que paga, qué cubre, sin permanencia) |
| Cierre | Una sola petición de decisión por cotización; sí limpio pasa a Pedido; no con motivo vuelve a Objeción; no sin motivo, una pregunta de por qué; segundo no, despedida |
| Pedido | `create_order` una vez, con los valores de la última cotización |

Por qué: los fallos 2, 3 y 4 son de orden (ofrecer antes de descubrir, pedir
la decisión en cada turno, pedir sobre un sí condicionado). Un modelo pequeño
como Haiku sigue mejor una secuencia con salidas que 30 reglas planas, y una
regla nueva tiene un sitio obvio en lugar de acumularse al final.

Riesgo: reescritura grande; la v3 empató en la primera ronda tras su
reescritura. Se mide como cambio único contra la v7.

### 2. Guardas en la descripción de `create_order`, no solo en el prompt

Qué: convertir la descripción de `create_order` en una lista de
comprobaciones que el modelo lee en el momento de llamarla: el último mensaje
del comprador es un sí sin condición ni pregunta; los valores son los de la
última `price_quote`; el plan cubre las líneas y la velocidad pedidas; no se
ha llamado antes en la llamada. Si una falla, no llamar y responder lo que
falte. En `price_quote`, lo mismo para `discount_pct`: obligatorio y "0" salvo
objeción de precio, porque si se omite la consulta aplica el 15 %.

Por qué: la descripción de una tool se lee justo en la decisión, cuando el
prompt ya queda lejos. Ataca el fallo 3 y protege del -200 y del pedido doble.

Riesgo: la rama `coach-v6-order-checks` no ganó nada con el modelo anterior,
pero era en el prompt y con otro modelo. Con Haiku hay 0 desajustes de precio
y líneas, así que el beneficio esperado es solo el sí condicionado.

### 3. Bloque cerrado de hechos y respuesta tipo para lo que no está

Qué: un bloque único "lo que sabemos" con los hechos del catálogo y de la
empresa, y una sola plantilla para lo que no está: decir lo que hay ("pack de
TV de deportes y películas"), no afirmar ni negar canales, ligas ni cifras, y
pasar a un argumento concreto (precio frente a lo que paga, lo que cubre, sin
permanencia, se puede probar y dar de baja).

Por qué: ataca el fallo 1, el de más valor (P-002 y P-013), y lo hace para
cualquier pregunta de contenido, no solo para fútbol y series. Los tests
PR-101 y siguientes (`mediciones/tests-privados-tv-spec.json`, rama
`tests-tv-objeciones`) ya existen para medirlo sin sobreajustar.

### 4. Tabla de decisión de plan dentro del prompt

Qué: una tabla cerrada necesidad a combinación (velocidad, líneas, TV) con el
código, el precio y el alta de la combinación más barata que cubre, en lugar
de que el modelo combine extras.

Por qué: la v5 ya añadió filas y eliminó los pedidos con líneas de menos.
Completar la tabla para todas las combinaciones razonables quita cálculo al
modelo. `price_quote` sigue siendo obligatoria antes de dar un precio.

Riesgo: bajo; si el catálogo cambia, la tabla queda vieja (el catálogo es de
solo lectura durante el hackathon).

### 5. Modelo del nodo como variable medida, no fija

Qué: con el prompt por fases, repetir la comparación de la v6 solo con Haiku
5.5 y GPT-6.1 Terra (los dos mejores), porque un prompt más estructurado puede
cambiar el orden.

Por qué: la v6 eligió modelo sobre el prompt de la v5; el ganador puede no
serlo con otro prompt.

## Descartadas

- Nodo de control entre `create_order` y `Write order` (condición o
  clasificador que bloquee el pedido): cambia lo que hace la tool, y eso no se
  permite.
- Webhooks o tablas Twin nuevas para guardar el estado de la llamada: no se
  permiten en el workflow puntuado.
- Northstars propios para medir descubrimiento o longitud de turno: pendiente
  de saber si afectan a la puntuación oficial (duda abierta).

## Proceso del coach (no del agente)

La v7 se fusionó antes de acabar su medición. Propuesta: no fusionar sin la
batería completa (públicos 20 por 3, privados 36 por 2, TV, y P-005 y P-019
por 3 con 0 pedidos), con el conteo estricto de ventas como puerta.

## Orden de prueba sugerido

Una rama por propuesta, desde la v7, en este orden: 3 (más valor, menos
riesgo), 2, 1, 4. La 5 solo tras la 1. Cada una se mide con la batería de
arriba contra la v7 en la misma sesión.

## Estado a las 12:55

| Propuesta | Estado |
|---|---|
| 1. Prompt por fases | Sin probar |
| 2. Guardas en `create_order` | Cubierta en parte por la v8 de otra sesión (12:37): las descripciones de `price_quote` y `create_order` piden reflejar la última cotización exacta. No cubre el sí con condición como comprobación |
| 3. Bloque cerrado de hechos (TV) | Probada y descartada: 0 de 12 frente a 5 de 27 de la v7 en preguntas de contenido de TV (`mediciones/v8-grounded-tv.md`). Recogida como punto 1 de la propuesta de v9 (`docs/propuesta-mejora-detalles-fuera-de-catalogo.md`) |
| 4. Tabla de decisión de plan | Sin probar; la tabla de la v7 ya cubre de 1 a 5 líneas |
| 5. Modelo como variable | Sin probar; depende de la 1 |
