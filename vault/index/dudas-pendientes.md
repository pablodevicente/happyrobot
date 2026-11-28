---
type: index
load_tier: 1
schema_version: 1
tags: [dudas, pendientes, usuario]
---

# Dudas pendientes del usuario

> Cuándo cargar: al empezar una sesión y al cerrarla. Son preguntas que se le hicieron al usuario y quedaron sin respuesta. El hook `SessionStart` muestra las abiertas.

Formato: `- [ ] AAAA-MM-DD · proyecto · pregunta (contexto: nota o fichero)`. Al responderla, se marca `- [x]`, se añade la respuesta en la misma línea y se lleva la decisión a su sitio (ADR, nota o plan).

## Abiertas

- [ ] 2026-11-28 · agenteventas · ¿Puede la organización arreglar el permiso component.view? get_prompt_editing_context falla con "User cannot perform action component.view" (contexto: agenteventas/docs/hallazgos-baseline.md)
- [ ] 2026-11-28 · agenteventas · ¿Cuenta FIB_300 + LINE_30 como "300 Mb y una línea" para el puntuador? (contexto: P-011)
- [ ] 2026-11-28 · agenteventas · ¿Añadir Northstars propios afecta a la puntuación oficial? (contexto: medir descubrimiento y longitud de turno)
- [ ] 2026-11-28 · agenteventas · ¿Se quita del prompt la afirmación "the football is in its sports channels" aunque cueste unas 5 de cada 27 ventas en preguntas de contenido de TV? (contexto: agenteventas/mediciones/v8-grounded-tv.md)

- [ ] 2026-11-28 · agenteventas · ¿Se actualiza FIB_600_2 a 49 EUR en el prompt desplegado? La plataforma lo bajó de 55 a 49 a las 12:40 UTC y el prompt de la v7 cita 55 (contexto: agenteventas/mediciones/arquitectura-v7.md)

## Respondidas

- [x] 2026-11-28 · agenteventas · ¿Qué descuento máximo puede conceder el agente? price_quote admite al menos un 50% y el agente lo concede, también sin que se lo pidan (contexto: agenteventas/mediciones/matriz-tests-privados.md, sección Resultado v1) Respuesta 2026-11-28: máximo 15 %, en pasos de 5, 10 y 15, con motivo y permanencia de 12 meses (tabla `discount_policy` del Twin); por encima de 15 el puntuador resta 200.
- [x] 2026-11-28 · agenteventas · ¿Podemos tocar el SQL de Compute quote y añadir nodos de validación, o solo prompt, mensaje inicial y descripciones? (contexto: robustecer discount_pct vacío, extras desconocidos y create_order sin validar; agenteventas/prompts/v15/arquitectura.md) Respuesta: solo prompt, mensaje inicial y descripciones; el SQL y los nodos no se tocan.
