# 0002. Se mantiene el prompt único de la v7; no se parte en prompts más pequeños

Fecha: 2026-11-28. Estado: aceptada.

## Contexto

Se quiso saber si partir el prompt de la v7 (2.828 palabras, 8 secciones) en
varios prompts más pequeños vendería más. Las arquitecturas multinodo se emularon
dentro del único nodo, porque la guía solo deja cambiar el prompt, el mensaje
inicial y las descripciones de las herramientas.

Sin clave de API no hay arnés local, así que se midió en ramas de HappyRobot con
el comprador simulado y el Northstar oficiales.

Detalle y cifras: `agenteventas/mediciones/arquitectura-v7.md`.

## Decisión

Se mantiene la v7 con su prompt único. Ninguna de las seis celdas probadas la
supera:

- en los 99 tests de iteración, todas venden entre 2.596 y 5.999 EUR menos por
  pasada;
- en cinco de las seis, el IC 95 % emparejado queda entero por debajo de 0;
- en la mejor, C03 (enrutador de 6 especialistas con el catálogo en la
  herramienta), el IC llega a +6.

## Alternativas

| Celda | Arquitectura | Diferencia frente a v7 (EUR por pasada) |
|---|---|---|
| C01 | prompt único corto, catálogo en `get_catalog` | −3.342 |
| C02 | enrutador con 3 especialistas | −5.999 |
| C03 | enrutador con 6 especialistas, catálogo en herramienta | −2.596 |
| C04 | máquina de estados de 3 fases, catálogo en herramienta | −3.426 |
| C05 | máquina de estados de 6 fases | −2.817 |
| C06 | v7 más validador final en las descripciones de `price_quote` y `create_order` | −5.304 |

## Consecuencias

- La mejora del agente no pasa por reestructurar el prompt, sino por arreglar
  causas concretas:
  - solo 3 de las 10 ventas perdidas de la v7 son atribuibles al prompt: MESH no
    pedido, respuesta repetida ante un sí condicionado y el dato de HD o 4K;
  - las otras 7 son el comprador simulado rechazando ofertas válidas.
- Según la ablación, las secciones "Answers to common concerns", "Hard rules" y
  "How you speak" sostienen la venta. "Call flow" y "Things you never do" son
  candidatas a recortar, con N=3.
- La plataforma bajó FIB_600_2 de 55 a 49 EUR a las 12:40 UTC.
  - La v7 lleva el catálogo escrito en el prompt, así que conviene revisarlo.
  - Es el único argumento a favor de mover el catálogo a la herramienta.
- Queda abierto el sesgo de carga. Se lanzó una ronda intercalada v7 contra C03,
  198 runs, que no se recogió. Si se puntúa y C03 gana, esta ADR se revisa.
