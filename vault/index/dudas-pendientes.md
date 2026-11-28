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

- [ ] 2026-11-28 · agenteventas · ¿Qué descuento máximo puede conceder el agente? price_quote admite al menos un 50% y el agente lo concede, también sin que se lo pidan (contexto: agenteventas/mediciones/matriz-tests-privados.md, sección Resultado v1)

## Respondidas
