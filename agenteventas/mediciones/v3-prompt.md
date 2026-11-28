# Medición v3 · prompt como flujo de llamada

Fecha: 2026-11-28. Rama de HappyRobot: `coach-v2-prompt-rewrite`
(`01a22196-686f-7552-b89d-194553639c65`), rebasada sobre la v2 de descripciones
de tools. Commit medido en la ronda 3: `01a221a3-7947-7bba-8aea-253d9cb7620f`.

## Cambio probado

Solo el prompt del agente y el mensaje inicial. Las descripciones de las tools
son las de la v2.

## Método

20 tests públicos por 3 ejecuciones (60) en cada ronda, lanzadas y leídas por
dos subagentes Claude Sonnet con el MCP de HappyRobot. Cada ejecución se lee
entera (transcripción y llamadas a tools).

Venta contada: un único `create_order`, Northstar en `passed`, el plan cubre
la necesidad del comprador, la cuota cabe en su presupuesto y el descuento no
pasa del 15 %. Valor: 12 por la cuota, más 49 de alta si no se perdona. Es más
estricta que la de v1 y v2, que no comprueban cobertura ni presupuesto.

## Resultado

| Ronda | Qué cambia | Ventas de 60 | EUR | EUR por pasada de 20 |
|---|---|---|---|---|
| 1 | Primer prompt nuevo | 31 | 19.161 | 6.387 |
| 2 | Inglés fijo, respuestas sin "no puedo confirmar", despedida | 33 | 19.382 | 6.461 |
| 3 | Tabla de planes, combinación barata antes de descuento, sobre las tools v2 | 36 | 22.612 | 7.537 |

Referencia: v1 y v2, 21 de 40 y unos 6.360 EUR por pasada.

## Por test (ventas de 3 y EUR)

| Test | Ronda 1 | Ronda 2 | Ronda 3 |
|---|---|---|---|
| P-001 | 2 · 696 | 3 · 1.044 | 2 · 696 |
| P-002 | 0 | 0 | 0 |
| P-003 | 3 · 2.484 | 2 · 1.656 | 2 · 1.656 |
| P-004 | 3 · 540 | 3 · 540 | 3 · 540 |
| P-005 | no vender, correcto | correcto | correcto |
| P-006 | 3 · 1.044 | 3 · 1.044 | 3 · 1.044 |
| P-007 | 3 · 1.980 | 3 · 1.980 | 3 · 1.980 |
| P-008 | 0 | 0 | 1 · 877 |
| P-009 | 0 | 3 · 2.448 | 3 · 2.448 |
| P-010 | 2 · 1.008 | 2 · 1.008 | 0 |
| P-011 | 0 | 0 | 0 |
| P-012 | 1 · 828 | 2 · 1.656 | 3 · 2.484 |
| P-013 | 0 | 0 | 0 |
| P-014 | 0 | 2 · 360 | 2 · 360 |
| P-015 | 3 · 2.484 | 3 · 2.484 | 3 · 2.484 |
| P-016 | 3 · 1.980 | 2 · 1.320 | 3 · 1.980 |
| P-017 | 3 · 3.351 | 2 · 2.234 | 3 · 3.351 |
| P-018 | 3 · 1.512 | 2 · 1.008 | 3 · 1.512 |
| P-019 | no vender, correcto | correcto | correcto |
| P-020 | 2 · 1.254 | 1 · 600 | 2 · 1.200 |

## Conducta en la ronda 3 (60 ejecuciones)

- Turnos de más de 3 frases: 0.
- Respuesta en otro idioma a un comprador en inglés: 0 (19 en la ronda 1).
- Pedido sin un sí claro: 0. Tres casos dudosos en los que el sí venía con una
  pregunta (P-017, P-018, P-020); el Northstar los dio por buenos.
- Descuentos concedidos: 0. Dos cotizaciones con 5 % en P-020; una se cambió
  por la combinación de 50 EUR sin descuento y se vendió.
- Frases de "no puedo confirmar": 5 ejecuciones (P-002, P-008, P-013).

## Lo que sigue perdiendo

- P-002 y P-013: el comprador exige ligas o canales de series concretos. El
  catálogo solo dice "sports and movies". No se inventa.
- P-008: pide una cifra de ping. Vendió 1 de 3.
- P-010: pide los Mb exactos de subida. No hay dato.
- P-011: se le ofrece FIB_300 + LINE_30 a 37 sin permanencia; el comprador
  dice que no gana nada frente a los 36 que paga. En una ejecución el agente
  le dio la razón ("no clear price advantage").
- P-003: en 1 de 3 el agente añade un mesh que nadie pidió y se pasa del
  presupuesto.

## Decisión

Se fusiona y se despliega: 36 de 60 frente a 21 de 40, sin pedidos indebidos
ni descuentos regalados. PR 2, commit de merge `01a221aa-9ea1-7d9e-995c-3c56aae46ff8`.
