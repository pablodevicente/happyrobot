# CLAUDE.md

Las reglas de este repositorio están en `AGENTS.md`. Esto solo añade lo
exclusivo de Claude Code.

@AGENTS.md

## Exclusivo de Claude Code

- Los subagentes con nombre viven en `.claude/agents/`: `Explore.md` (modelo
  Haiku, para el rol "Explorar" de la tabla de `AGENTS.md`) y
  `general-purpose.md` (modelo Sonnet por defecto, Haiku u Opus según el rol de
  esa misma tabla).
- La herramienta Agent lanza un subagente; su parámetro `model` fija el modelo
  en cada llamada, nunca por defecto.
- Las skills del plugin (`docenteo-design`, `ralph-vault`, `grill-with-docs`,
  `inicio-proyecto`...) se cargan con la herramienta Skill.
