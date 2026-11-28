# Arquitectura de la v15 (rama coach-v15-stability)

Descargada de HappyRobot el 2026-11-28.

- Workflow: "Nimbus sales agent (baseline)", `01a21e9b-e743-7508-8dc3-db0ecd25dd86`
- Rama: `coach-v15-stability`, `01a22250-b6b6-7f5d-bb19-b74b29ef2ffa`
- Commit de cabeza: `01a22250-b6b8-7991-a024-6c15b7286130` (working commit `01a22250-f60f-73e9-b0ac-73c7469462f1`)
- Variante de modelo: la rama `model-v15-gpt-6-luna` es la misma v15 con otro modelo (no descargada).

## Grafo (9 nodos, 8 aristas)

```
Web call (trigger, AI Agent)
  Nimbus sales agent (Inbound Voice Agent)
    Prompt (modelo claude-haiku-5-5)  -> prompt.md
      get_catalog  -> Read catalog  (Query Twin SQL)
      price_quote  -> Compute quote (Query Twin SQL)
      create_order -> Write order   (Write to Twin, tabla orders)
```

## Agente de voz

- Nombre "Pablo", voz "Pablo HR" (`pcxzcu9zctcd`), idioma y acento inglés.
- Sin más ajustes (sin grabación, límites de duración, clasificadores ni memoria).
- Tiene mensaje inicial, pero su texto no se puede leer: `get_prompt_editing_context` falla con "User cannot perform action component.view".

## Herramientas

Las tres con `message.type = none` (el agente no dice nada al llamarlas).

### get_catalog (sin parámetros)

> Returns every Nimbus plan (plan_id, fiber speed, number of mobile lines included, GB per line, monthly fee, setup fee) and every extra (TV pack, extra lines, WiFi mesh). Call it before recommending anything, and pick the cheapest plan that covers what the customer needs; lines already included in a plan do not need an extra line. Company facts to answer questions: base plans have no commitment (no permanencia); a 12-month commitment applies only if a discount is given, and then the discount lasts those 12 months and the plan returns to list price from month 13; there are no other fees; number portability is free; installation takes 48 hours in covered areas; the 49 EUR setup fee of the 1 Gb plans can be waived. The TV pack is described only as sports and movies: do not promise specific channels or leagues.

SQL de Read catalog (maxRows 10, production):

```sql
SELECT (SELECT json_agg(c ORDER BY c.monthly_fee) FROM catalog c) AS plans,
       (SELECT json_agg(e ORDER BY e.monthly_fee) FROM extras e) AS extras
```

### price_quote

> Returns the exact final monthly fee and setup fee for a plan plus optional extras. Always call it before telling the customer a price, and quote exactly what it returns. The price is only valid for the exact plan and extras you pass: every mobile line beyond those included in the plan, every TV pack and every WiFi mesh you describe to the customer must be in extra_ids, otherwise the price is wrong and the order will not be valid. Pass discount_pct=0 by default: if you leave it empty a discount is applied that you did not offer. Only offer a discount (5 or 10, never more than 10) as the last step, when the customer has a concrete price objection, and say it requires a 12-month commitment. Call it again whenever the plan, extras, discount or setup waiver change.

| Parámetro | Obligatorio | Descripción |
|---|---|---|
| plan_id | sí | Plan id from get_catalog, e.g. FIB_600_1 |
| extra_ids | no | Every extra in the offer, comma-separated, each id at most once: LINE_30 or LINE_UNL for a mobile line beyond those included in the plan, TV_PACK for TV, MESH for WiFi mesh (e.g. LINE_30,MESH). Empty only when the offer has no extras. If you tell the customer the offer includes an extra line, TV or mesh, its id must be here. |
| discount_pct | no | 0 unless a discount was agreed. Allowed: 0, 5, 10. Never above 10. Always pass a value, never leave it empty |
| setup_waived | no | true only if you agreed to waive the 49 EUR setup fee of a 1 Gb plan, otherwise false |

SQL de Compute quote (maxRows 1, production; `$pq` = `01a21e9b-e772-7702-bb84-10d240ed2d70`):

```sql
WITH p AS (
  SELECT {{$var:$pq.plan_id}}::text AS plan_id,
         NULLIF(trim({{$var:$pq.extra_ids}}::text), '') AS extra_ids,
         NULLIF(trim({{$var:$pq.discount_pct}}::text), '') AS disc,
         lower(COALESCE(NULLIF(trim({{$var:$pq.setup_waived}}::text), ''), 'false')) = 'true' AS waived),
x AS (
  SELECT COALESCE(sum(e.monthly_fee), 0) AS fee FROM extras e, p
  WHERE p.extra_ids IS NOT NULL
    AND e.extra_id = ANY (string_to_array(replace(p.extra_ids, ' ', ''), ','))),
q AS (
  SELECT c.plan_id, c.monthly_fee + (SELECT fee FROM x) AS list_fee,
         COALESCE(p.disc::numeric, (SELECT max_pct FROM discount_policy WHERE id = 1)) AS discount_pct,
         c.setup_fee, p.waived
  FROM catalog c JOIN p ON c.plan_id = p.plan_id)
SELECT plan_id, list_fee, discount_pct,
       round(list_fee * (100 - discount_pct) / 100, 2) AS final_monthly_fee,
       CASE WHEN waived THEN 0 ELSE setup_fee END AS setup_fee_due
FROM q
```

Ojo: si `discount_pct` llega vacío, se aplica `discount_policy.max_pct` (la trampa que el prompt y la descripción intentan evitar). Un extra repetido en `extra_ids` no se suma dos veces (`= ANY`), y un id de extra desconocido se ignora sin error.

### create_order

> Places the order. Call it once, only after the customer gives a clear, unconditional yes to the exact plan and price you quoted with price_quote. If the yes depends on a condition (commitment, channels, coverage, price after month 12), answer the condition first and ask again. Use exactly the values from the last price_quote: the same plan_id, the same extra_ids, the same discount and setup waiver, and its final_monthly_fee. If what you described to the customer differs from the last price_quote in any way, call price_quote again and tell them the new price before ordering.

| Parámetro | Obligatorio | Descripción |
|---|---|---|
| plan_id | sí | Plan id from the last price_quote |
| extra_ids | no | Exactly the extra_ids passed to the last price_quote, comma-separated, or empty if that quote had none |
| discount_pct | sí | Discount percentage used in the last price_quote (0 if none) |
| setup_waived | sí | Same setup_waived value as the last price_quote (true or false) |
| final_monthly_fee | sí | final_monthly_fee returned by the last price_quote, exactly as told to the customer |

Write order: tabla `orders` en production, columnas `plan_id` (text), `extra_ids` (text, default), `discount_pct` (numeric, default), `setup_waived` (boolean, default), `final_monthly_fee` (numeric), cada una mapeada al parámetro homónimo de create_order. No valida contra la última cotización: escribe lo que mande el modelo.

## Prompt

Texto completo en [prompt.md](prompt.md). Modelo `claude-haiku-5-5`.
