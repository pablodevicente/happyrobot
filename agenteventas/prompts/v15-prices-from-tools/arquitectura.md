# Arquitectura de la v15 prices-from-tools

Descargada de HappyRobot el 2026-11-28.

- Rama: `coach-v15-prices-from-tools`, `01a22268-a703-72aa-b525-d516c3ca4136`.
- Cabeza: `01a22250-b6b8-7991-a024-6c15b7286130`, el mismo commit que `coach-v15-stability`. Los cambios están en el árbol de trabajo, sin commit.

## Qué es

Es la v15 con la idea de la v14 de no escribir precios en el prompt:

- Sin ningún importe en el prompt y con los marcadores `[final_monthly_fee]` y `[setup_fee_due]`, igual que la v14 ([../v14-prices-from-tools/arquitectura.md](../v14-prices-from-tools/arquitectura.md)).
- Se quedan las dos reglas de venta de la v15:
  - Competidor: el precio del competidor no es su límite. Se pregunta cuánto paga hoy, se dice el ahorro sin descuento y solo se descuenta si la lista supera lo que puede pagar. El ejemplo del ahorro usa marcadores en vez de "42 contra 45".
  - Pregunta repetida: se recuerda que sin permanencia puede probar y darse de baja, se pide la decisión una última vez y solo se cuelga tras un no.

## Igual que la v15 y la v14

- El grafo, el modelo `claude-haiku-5-5`, `price_quote`, `create_order`, el SQL de Compute quote y Write order.
- La descripción del parámetro `setup_waived` sigue diciendo "49 EUR setup fee of a 1 Gb plan": es el único importe fijo que queda en la rama.

## get_catalog

Es la descripción de la v14 sin "with their current prices": dice que los precios cambian, que get_catalog es su única fuente y que la cuota de alta es la de cualquier plan con `setup_fee` mayor que 0.

## No leído

La configuración del nodo del agente (voz e idioma), la SQL de Read catalog y el mensaje inicial, que está bloqueado por `component.view`.

## Prompt

Texto completo en [prompt.md](prompt.md). Diferencias: `git diff --no-index agenteventas/prompts/v15/prompt.md agenteventas/prompts/v15-prices-from-tools/prompt.md`.
