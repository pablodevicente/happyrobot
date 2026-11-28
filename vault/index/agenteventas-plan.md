# agenteventas - estado y pendientes

Actualizado: 2026-11-28.

## Estado

- Medición base de los 20 públicos: 21 ventas de 40, 12.726 EUR (`agenteventas/mediciones/v1-baseline.json`).
- Banco de 64 tests privados creado y medido contra el agente base (ADR 0001, `agenteventas/mediciones/matriz-tests-privados.md`).

## Pendientes

- Hecho (v2): PR-014, PR-029 y PR-016 a PR-019 reescritos; piso de cuota provisional en los tipo P. Fallos que quedan, todos del agente: PR-034, PR-038, PR-039 siempre; PR-025, PR-053, PR-055, PR-057 a veces.
- Decidir el descuento máximo que puede dar el agente (ver dudas pendientes).
- Atacar en el prompt los fallos que muestra el banco: pedido sin sí explícito, no preguntar necesidades, inventar la permanencia, cerrar sin `price_quote`.
- Desplegada en development: v8 de otra sesión (12:37, merge f366cc5, rama coach-v8-extras-coverage).
- Hecho (v8-grounded-tv, descartada): la respuesta honesta a preguntas de contenido de TV vende 0 de 12 frente a 5 de 27 de la v7, que afirmaba un dato falso (agenteventas/mediciones/v8-grounded-tv.md).
- Pendiente: decidir si se quita el dato falso del fútbol aunque cueste ventas (dudas pendientes); propuesta de v9 en agenteventas/docs/propuesta-mejora-detalles-fuera-de-catalogo.md.
- Sin probar: prompt por fases y tabla de decisión de plan (agenteventas/docs/propuestas-arquitectura-v7.md).
- Hecho (arquitectura, 14:30): partir el prompt de la v7 no mejora. Seis arquitecturas (enrutador, fases, catálogo en herramienta, validador) venden entre 2.596 y 5.999 EUR menos por pasada en 99 tests; se mantiene la v7 (ADR 0002, agenteventas/mediciones/arquitectura-v7.md). Sustituye a "Sin probar: prompt por fases".
- Pendiente: la plataforma bajó FIB_600_2 a 49 EUR a las 12:40 UTC y la v7 lo tiene a 55 en el prompt (ver dudas pendientes).
- Pendiente opcional: puntuar la ronda intercalada v7 contra C03 (198 runs lanzados, sin recoger; pasos en agenteventas/mediciones/arquitectura-v7.md).
