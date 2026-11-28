# 0001 - Banco de tests privados contra el sobreajuste

Fecha: 2026-11-28. Proyecto: agenteventas.

## Contexto

La puntuación del hackathon usa una copia propia de los 20 tests públicos y, previsiblemente, compradores que el agente no ha visto. Ajustar el prompt solo contra los públicos puede mejorar esos 20 y empeorar el resto.

## Decisión

- Banco de 64 tests privados en la rama `tests-privados`, diseñado desde una matriz de dimensiones del comprador y cubriendo los huecos de los públicos (no copias con otro nombre).
- Cada test tiene una sola aserción: V (venta con plan concreto), N (ningún pedido) o P (si hay pedido, cuota igual a la cotización).
- Dos suites: ajuste (45) para iterar y reserva (19) que solo se mira al final; si mejora ajuste y no reserva, hay sobreajuste.
- Cada test se ejecuta 3 veces; se acepta si da el mismo resultado al menos 2 de 3.

## Alternativas

- Mutar los 20 públicos: barato, pero hereda sus huecos y favorece el sobreajuste.
- `auto_generate_test_suites` de la plataforma: rápido, sin control sobre la cobertura ni sobre la aserción de cada test.

## Consecuencias

- La tasa de venta del banco (87% en V) no estima la de los públicos (52,5%): el banco sirve para regresiones y para la regla del Northstar.
- PR-014, PR-029 y PR-016 a PR-019 hay que reescribirlos, y los tipo P necesitan un tope de cuota, mientras `price_quote` admita descuentos del 50%.
- Contar pedidos exige leer transcripciones: unas 190 ejecuciones por ronda cuestan cuatro subagentes y unos 8 minutos.
