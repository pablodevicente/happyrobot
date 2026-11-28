# Arquitectura de la v14 prices-from-tools

Descargada de HappyRobot el 2026-11-28.

- Rama: `coach-v14-prices-from-tools`, `01a2223e-7c3c-72cf-b338-ab22d54939df`
- Commit de cabeza: `01a2223e-7c3f-708a-8618-768d95da5d89` (working commit `01a2223f-a8b8-70c7-9cb6-f55a78406159`)
- No existe ninguna rama "v15 prices-from-tools": la v15 es `coach-v15-stability` ([../v15/arquitectura.md](../v15/arquitectura.md)).

## Igual que la v15

- Grafo: los mismos 9 nodos y 8 aristas, con los mismos IDs.
- Modelo: `claude-haiku-5-5`.
- `price_quote` y `create_order`: descripción y parámetros idénticos.
- SQL de Read catalog y Compute quote, y Write order a `orders`: idénticos.
- No se ha leído la configuración del nodo del agente (voz e idioma) ni el mensaje inicial (bloqueado por `component.view`).

## Diferencias con la v15

La idea de la v14 es que el prompt no lleve ningún precio y que todos salgan de `get_catalog` o de `price_quote`. La v15 los vuelve a escribir en el prompt y cambia dos reglas de venta.

| Punto | v14 prices-from-tools | v15 |
|---|---|---|
| Precios en el prompt | Ninguno. La regla 1 dice que los precios cambian y que todo importe sale de las herramientas | 49, 55, 69, 44,10, setup de 49 EUR, TV 10, mesh 5, líneas 8 y 12, Mobile Only 15 |
| Ejemplos de oferta | Con marcadores `[final_monthly_fee]` y `[setup_fee_due]` | Con cifras fijas |
| Cuota de alta | "Plan con setup_fee > 0 en get_catalog" | "Los planes de 1 Gb tienen 49 EUR" |
| Paso 2 del precio (combinación más barata) | Genérico: comparar con get_catalog y saltarlo si ya es lo más barato | Caso concreto: FIB_600_2 ya es lo más barato |
| Competidor (BlueWave) | Su precio es el objetivo: si no paga más, el descuento mínimo que llegue | No es su límite: preguntar cuánto paga hoy, decir el ahorro sin descuento y descontar solo si la lista supera lo que puede pagar |
| Pregunta repetida sin nada nuevo | Ofrecer volver a llamar, despedirse y colgar | Recordar que sin permanencia puede probar y darse de baja, pedir la decisión una última vez y colgar solo tras un no |
| TV y fútbol | Si lo quiere, recotizar con TV_PACK y dar el nuevo total | Precio fijo de 10 EUR |
| Mobile Only | Cotizar MOB_1 y dar el precio de price_quote | 15 EUR fijos |

`get_catalog`: la v14 añade "with their current prices. Prices change, so this is the only source of plan, extra and setup-fee prices: never use a price from memory" y cambia "the 49 EUR setup fee of the 1 Gb plans can be waived" por "the setup fee of a plan whose setup_fee is above 0 can be waived". La descripción del parámetro `setup_waived` de `price_quote` sigue diciendo "49 EUR setup fee of a 1 Gb plan" en las dos versiones.

Diff completo: `git diff --no-index agenteventas/prompts/v15/prompt.md agenteventas/prompts/v14-prices-from-tools/prompt.md`.

## Prompt

Texto completo en [prompt.md](prompt.md).
