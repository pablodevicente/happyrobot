# AgenteVentas

Proyecto de HappyRobot. Arrancado el 2026-11-28. Estado: activo.

## Cómo empezar

- Trabaja en la rama `agenteventas` (`git branch --show-current`).
- El glosario del cliente va en `CONTEXT.md`: pídele a Claude que lo rellene con la skill grill-with-docs antes de escribir código.
- Los planes van en `docs/planes/AAAAMMDD-nombre.md`.

## Cómo se ejecuta el coach

El coach es Claude Code trabajando sobre este repositorio con el MCP de
HappyRobot. No hay servicio que arrancar: se abre una sesión y se le pide una
ronda.

1. Conectar el MCP una vez:
   `claude mcp add --transport http happyrobot https://mcp.platform.eu.happyrobot.ai/prisma/mcp`
2. Abrir Claude Code en la raíz del repositorio. Lee `AGENTS.md` y
   `agenteventas/CLAUDE.md`, donde están las reglas del reto, los
   identificadores del workflow y la línea base desplegada.
3. Pedirle una ronda, por ejemplo: "mide la versión desplegada, propón un
   cambio y pruébalo". Cada ronda sigue los mismos pasos:
   - leer las conversaciones perdidas de la última medición y elegir un fallo
     que se repite;
   - crear una rama desde `development-branch` y cambiar el prompt o la
     descripción de una herramienta (nunca nombres, parámetros ni catálogo);
   - crear una copia de la rama `tests-todos` rebasada sobre el candidato y
     lanzar los tests: los 20 compradores oficiales (S-001 a S-020) y las 20
     variaciones (V-001 a V-020) por 3 pasadas, y los 120 privados más los 20
     públicos de la mañana;
   - leer cada conversación y contar una venta solo si hay un único
     `create_order`, tras un sí sin condiciones, con la cuota de la última
     cotización y un plan que cubre la necesidad;
   - fusionar y desplegar solo si el candidato gana a la versión desplegada;
     si no, se descarta;
   - anotar la ronda en `CHANGELOG.md` con evidencia, cambio y resultado, se
     despliegue o no.

## Dónde está cada cosa

- `STORY.md`: resumen de la jornada en siete pasos, para la presentación.
- `CHANGELOG.md`: una entrada por versión desplegada o descartada (v1 a v20).
- `mediciones/`: resultados por ejecución (`tests-*-run-*.tsv`), las
  definiciones de los tests propios (`tests-*-spec.json`) y sus
  identificadores en HappyRobot (`tests-*-ids.json`).
- `docs/`: hallazgos del agente base, propuestas y análisis.
- `prompts/`: el prompt del coach para una ronda autónoma.

## Lo que aprendimos al medir

- Una pasada de 20 compradores oscila unos 1.000 EUR y una ronda de 60
  ejecuciones unos 5.000 EUR con el mismo prompt. Por eso cada candidato se
  mide con 3 pasadas sobre dos conjuntos y no se fusiona por diferencias
  menores.
- De 20 versiones, 10 se descartaron tras medirlas.

