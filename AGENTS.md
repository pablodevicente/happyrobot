# AGENTS.md

Reglas para cualquier agente (Claude Code, Codex u otro) que abra este
repositorio. Si eres la sesión principal, te aplica el fichero entero; si eres
un subagente, te aplica solo la parte "Subagente", que manda sobre lo que diga
la parte "Sesión principal" para ti.

## Sesión principal

### Qué es este repo

Repositorio del cliente HappyRobot en la organización Docenteo de GitHub.
Contiene uno o varios proyectos, cada uno en su subdirectorio con su propio
entorno virtual y sus dependencias:

- `agenteventas/` - AgenteVentas. Activo.

### Ramas y commits

- Todo va a `main`. Solo se usa rama o worktree cuando varias personas o sesiones
  trabajan a la vez sobre el mismo repositorio; entonces cada una tiene la suya.
- Una sesión que puede tocar ficheros de otra sesión en marcha se abre en su
  propio worktree (la lanzas tú o el agente); al acabar, se fusiona en `main`. Si
  el hook avisa de otra sesión activa en la misma carpeta, la sesión se pasa a un
  worktree antes de editar.
- Antes de tocar nada, comprueba la rama con `git branch --show-current`.
- Al acabar cada tarea se hace commit sin esperar a que lo pida el usuario. El
  push, tras confirmarlo con el usuario. Etiqueta al cerrar un trabajo.
- Commits conventional en español con prefijo de trabajo (`feat(<trabajo>): ...`,
  `fix(<trabajo>): ...`, `docs(<trabajo>): ...`), sin línea `Co-Authored-By` ni
  atribución al agente. Un commit no toca dos proyectos a la vez.

### Modo de trabajo

- Un plan por fases se escribe con `superpowers:writing-plans` en
  `<proyecto>/docs/planes/AAAAMMDD-nombre.md` y el usuario lo aprueba antes de
  ejecutarlo.
- Ejecución del plan:
  - Tareas en serie sobre los mismos ficheros: en la sesión principal o en un
    único subagente para todo el plan, no un subagente por tarea.
  - Tareas independientes entre sí: un subagente por tarea, en paralelo.
  - Si el plan tiene test de aceptación automático, se ejecuta tras cada tarea
    y no hay revisión por tarea; una sola revisión final de toda la rama con el
    modelo más capaz.
  - La sesión principal valida cada fase ejecutando sus checks antes de
    commitear, porque el autoinforme del subagente no es prueba.
- Persiste solo conocimiento reutilizable: el del proyecto va al vault; los
  hechos durables meta (decisiones, preferencias, punteros) van a memoria. El
  código es la fuente de verdad; no lo dupliques en vault ni en memoria.
- Al acabar cada tarea, sin esperar a que lo pida el usuario y en el mismo commit:
  1. `vault/meta/changelog.md`: una línea con fecha, qué cambió, qué prueba se
     ejecutó y su resultado literal. Si el fichero no existe, se crea.
  2. Decisión de diseño: una ADR nueva en `vault/adrs/` (`NNNN-titulo.md`, con
     contexto, decisión, alternativas y consecuencias).
  3. Estado y pendientes del proyecto en `vault/index/<proyecto>-plan.md`. Si el
     fichero no existe, se crea.
- Toda pregunta al usuario que quede sin respuesta va a
  `vault/index/dudas-pendientes.md` como `- [ ] AAAA-MM-DD · proyecto · pregunta
  (contexto)`. Al responderla se marca `- [x]` con la respuesta, y la decisión va a
  su ADR o nota. Al cerrar la sesión se repasan las abiertas.

### Delegación en subagentes

La sesión principal coordina, decide y valida; el trabajo lo hacen los
subagentes, de un proveedor o de otro, elegidos por lo que mejor resuelve la
tarea. Así se gana paralelismo, la conversación principal no se llena de
detalle y cada tarea corre en el modelo más barato que la hace bien.

- Se delega por defecto. Solo no se delega cuando:
  - el arreglo es de una línea o tarda menos de cinco minutos;
  - la sesión principal ya tiene cargado todo el contexto que hace falta;
  - es una decisión que corresponde al usuario o a la sesión principal.

  Cada subagente cuesta de 150.000 a 250.000 tokens de entrada antes de hacer
  nada: una tarea más pequeña que eso sale más cara delegada.
- A qué rol se delega:

  | Rol | Tarea |
  |---|---|
  | Explorar | Buscar o leer mucho para sacar solo una conclusión |
  | Transcribir | Transcribir código literal de un plan y correr su check |
  | Implementar | Implementar lo descrito en prosa: scripts, ingestas, tests, notas del vault |
  | Verificar y revisión final | Cifras que deciden negocio, verificación cuantitativa, revisión final de rama |
  | Tarea larga autónoma | Pantalla o módulo largo y autónomo, con las decisiones cerradas, en worktree |
  | Segunda opinión | Segunda opinión de una revisión |

  Modelo de cada rol, por proveedor:

  | Rol | Claude | Codex |
  |---|---|---|
  | Explorar | Haiku (`Explore`) | gpt-6-luna |
  | Transcribir | Haiku | gpt-6.2-astra |
  | Implementar | Sonnet | gpt-6.1-terra |
  | Verificar y revisión final | Opus | gpt-6.2-sol con razonamiento alto |
  | Tarea larga autónoma | Sonnet | gpt-6.1-terra o gpt-6.2-sol |
  | Segunda opinión | siempre el otro proveedor del que hizo el trabajo | siempre el otro proveedor del que hizo el trabajo |

  La columna de Codex es inicial y se corrige en la retro con los datos de
  `delegaciones.py`. Cómo se delega en cada proveedor: Claude con la
  herramienta Agent; Codex con `spawn_agent` o, entre proveedores,
  `delegate_task` de T3.

  Haiku no hace cálculos ni aserciones numéricas a mano: en Mitsubishi, tres
  de cinco subagentes Haiku dieron cifras equivocadas en una misma ola.
  El modelo se pone siempre en la llamada, no se deja por defecto.
- Paralelo: las tareas independientes salen en un solo mensaje, con ficheros
  disjuntos. Las tareas en serie sobre los mismos ficheros van en un único
  subagente. Se confirma el alcance con el usuario solo antes de lanzar cinco
  agentes o más, o de delegar en otro proveedor.
- Brief cerrado. El hijo no ve esta conversación ni este fichero: solo
  `AGENTS.md` (Codex lo carga solo; a un subagente de Claude se le cita). Lleva
  siempre:
  1. Objetivo en una frase y qué decisiones ya están tomadas.
  2. Ficheros que puede tocar, y que el resto no se toca.
  3. Fuente de verdad por ruta verificada antes de enviarla (plan, maqueta,
     notas del vault, commit), y las fórmulas o unidades exactas si hay cifras.
  4. La guía de su tipo de tarea, si existe: el `AGENTS.md` de la carpeta.
  5. Lo que el módulo hace hoy y debe seguir haciendo, enumerado.
  6. Check de aceptación ejecutable, con la salida literal en el informe, y
     una cifra conocida que debe reproducir antes de seguir (baseline). La
     sesión principal calcula el baseline sobre los datos de hoy justo antes de
     enviar el brief, y fija su versión (fecha del fichero, filas, snapshot):
     los datos se regeneran y un baseline copiado de otra sesión no cuadra.
  7. Qué tests existentes puede adaptar y cómo, si la tarea los cambia.
  8. Si es visual: cargar `docenteo-design` antes de escribir.
  9. Qué hacer si falta un dato: omitirlo y decirlo, nunca inventarlo.

  Un brief sin check de aceptación fue la causa principal de retrabajo en la
  retro de noviembre de 2026 (9 de 23 casos).
- Otro proveedor: si corta el turno (error 400), se le pide continuar desde el
  diff que dejó, sin rehacer. Si depende de credenciales que caducan (un token
  SQL dura una hora), se le avisa de que pida uno nuevo antes de los checks
  finales.
- Aceptar una entrega: la sesión principal corre los checks y lee el diff,
  porque el autoinforme no es prueba. Una entrega de front se abre en local con
  datos reales (1280 y 375 px) y se repasa cada estado de la maqueta: los tests
  verdes no ven estilos que faltan, emojis en lugar de iconos ni estados que no
  aparecen. Los retoques pequeños los hace la sesión principal. Un segundo turno
  al mismo hilo, solo para fallos grandes.
- Retro de cada ronda. Antes de la ronda siguiente, y en el mismo commit que
  cierra la tarea:
  1. `python ~/.claude/plugins/cache/docenteo-org-tools/docenteo-skills/<versión>/scripts/delegaciones.py`,
     desde la raíz del repo, lista las delegaciones de la sesión con su
     modelo, tokens, errores de herramienta, ediciones posteriores de la
     sesión principal (`edits`) y relanzamientos.
  2. Cada entrega rehecha o retocada se clasifica:
     - brief sin check o contradictorio con el plan;
     - contexto ausente (ruta, unidad, convención);
     - modelo insuficiente;
     - entorno (hook, worktree, shell);
     - tarea demasiado pequeña;
     - proveedor.
  3. La causa se convierte en regla donde la leerá el siguiente hijo:
     - lo propio del tipo de tarea, en el `AGENTS.md` de su carpeta (la guía);
     - lo general de cómo se delega, aquí o en el `AGENTS.md` de la raíz.
  4. Un tipo de tarea que se delega por segunda vez (ingesta de datos, rehacer
     pestañas o una pantalla, traducir un informe...) estrena guía: `AGENTS.md`
     en su carpeta con la estructura de "Reglas por tipo de tarea" de esta
     parte, y su puntero en esa sección.

### Primero el vault, no el código

Existe un vault de conocimiento en `vault/` (skill `ralph-vault`). Orden de
carga ante cualquier duda:

1. `vault/README.md` (tier 0, punto de entrada).
2. `vault/index/README.md` (índice cruzado).
3. `vault/agent-context/repo-cards/<proyecto>.md` (tier 1, tarjeta resumen).
4. Solo si hace falta más: `vault/repos/<proyecto>/*.md` o `vault/domains/*.md`.

No leas código, notebooks o docs salvo que la tarea lo pida o el vault no lo
cubra. El código y `docs/` son canónicos si el vault está desactualizado.

### Mantenimiento del vault

Tras un cambio no trivial en un proyecto documentado, corre el check desde la
raíz del repo y resincroniza si sale STALE (`gv.py plan --stale` y el bucle).
La skill ralph-vault llega por plugin: su ruta la da la propia skill al cargarse.
Los hooks del plugin docenteo-skills recuerdan esto: el de `SessionStart` muestra
las dudas abiertas y los repos del vault desfasados, y el de `Stop` avisa si el
turno deja cambios sin commit.

    "<proyecto>/.venv/Scripts/python.exe" "<skill ralph-vault>/scripts/gv.py" --vault vault check

### Convenciones

- Un entorno virtual por proyecto (`<proyecto>/.venv`), nunca uno compartido.
- Los datos NO se versionan (ver `.gitignore`): se regeneran con scripts.
- Dentro de la organización los secretos se pueden versionar (el repositorio es
  privado). Revisar solo que no entren datos personales del cliente.
- `docs/` es para el equipo: planteamiento, planes, guías, reuniones. `vault/`
  es la fuente de conocimiento del agente. No mezcles una cosa con la otra.
- Glosario del dominio en `<proyecto>/CONTEXT.md`, poblado con la skill
  grill-with-docs antes de escribir código.
- Idioma español con ortografía completa: la ñ, las tildes y la ü son
  obligatorias en documentos, comentarios, commits y mensajes. Sin emojis, sin
  comillas tipográficas, sin guiones largos ni flechas. La única excepción es
  la salida por consola (`print`), que va en ASCII (ver la parte "Subagente").
- Commits sin línea `Co-Authored-By` ni ninguna atribución al agente.
- Todo lo visual (HTML, CSS, componentes, cuadros de mando, gráficos, Word,
  PowerPoint, Excel) se hace con la skill `docenteo-design` y sigue el design
  system de Docenteo al pie de la letra, también en piezas para el cliente.

### Definition of Done

Antes de dar por cerrado un hito: `gv.py validate` y `gv.py check` verdes,
`CONTEXT.md` y el plan al día, y los datos regenerables (script de extract más
la nota de cómo regenerarlos).

### Reglas del cliente

(Sistemas del cliente que requieren cautela: qué es solo lectura, qué necesita
confirmación explícita y quién ejecuta o publica. Ejemplo: Purview, Fabric.)

## Subagente

### Alcance y git

- Tarea de escritura: toca solo los ficheros que nombra la tarea. No explores
  más allá de las rutas que te dan; si falta contexto, dilo en el informe en vez
  de buscarlo.
- Si el brief nombra notas del vault, léelas antes de empezar. Si un hecho del
  vault contradice el código, repórtalo en el informe; no lo corrijas tú.
- Tarea de investigación (subagente `Explore` o prompt que pide buscar): busca
  libremente en las rutas del alcance, no edites nada y devuelve conclusiones
  con `ruta:línea`, no volcados de ficheros.
- Un subagente no hace commit, push, ni crea ramas o worktrees: el commit lo
  hace la sesión principal después de validar.
- Rutas siempre entre comillas: pueden llevar espacios.

### Cifras y verificación

- Reporta solo valores leídos o calculados literalmente. Si un campo no existe,
  escribe "no existe"; nunca rellenes un hueco con un valor plausible.
- Si una cifra de control no cuadra, para y repórtalo. No ajustes el código
  para que cuadre.
- No edites guards, checks, tests de aceptación ni ficheros de referencia: son
  el criterio con que se juzga tu trabajo.
- Si un arreglo aplica a N casos, aplícalo a los N y di cuáles son.

### Edición de ficheros

- Nada de reemplazo global (sed, replace_all, buscar y reemplazar) sobre
  cadenas: nombres de columna e identificadores no se tocan.
- UTF-8 sin BOM al escribir.
- Texto en español con ortografía completa: la ñ, las tildes y la ü son
  obligatorias en documentos, comentarios, docstrings y commits.
- Única excepción: en Windows la consola es cp1252, así que lo que se imprime
  por consola (`print`, logs a terminal) va en ASCII o el proceso muere. Esto
  no aplica a ningún fichero.
- Todo lo visual (HTML, CSS, gráficos, Word, PowerPoint, Excel) se hace con la
  skill `docenteo-design`: cárgala antes de escribir el primer archivo.
- Python: el `.venv` del proyecto (`<proyecto>/.venv/Scripts/python.exe`),
  nunca el del sistema.

### Entorno

Reglas sacadas de los errores de herramienta de 422 subagentes (retro de
noviembre de 2026):

- Lee un fichero con Read antes de editarlo o sobrescribirlo, aunque creas
  saber lo que tiene.
- Antes de leer una ruta que te dieron, comprueba que existe (Glob). Si no
  existe, búscala una vez por su nombre; si sigue sin aparecer, dilo en el
  informe.
- Si la tarea es visual, carga la skill `docenteo-design` como primer paso: sin
  ella, un hook bloquea cada escritura.
- Bash: rutas entre comillas dobles y un comando por llamada. Para scripts de
  más de una línea, escribe el fichero y ejecútalo; nada de `python -c` con
  comillas anidadas.
- PowerShell no tiene `head`, `tail`, `grep` ni `wc`: usa `Select-Object
  -First`/`-Last`, `Select-String` y `Measure-Object`, o la herramienta Bash.
- En un worktree, git con comandos simples y separados, desde la raíz del
  worktree: el aislamiento rechaza las cadenas con `&&`, `cd` o subshells.
- Los tests que llaman a servicios externos (Azure, APIs de modelos) no forman
  parte de la batería local. Si uno falla por credenciales, dilo y no lo
  cuentes como verde ni como rojo.

### Servidores de prueba

- Todo servidor que arranques para probar (`next dev`, `npm run dev`, backend
  local) se cierra al acabar el flujo: tras el push o el despliegue, y antes de
  dar la tarea por cerrada. También si la tarea se abandona o falla.
- Anota el puerto y el PID al arrancarlo, y ciérralo con la misma herramienta
  que lo abrió. Si quedó suelto, mata el árbol entero, no solo el proceso que
  escucha: `taskkill /T /F /PID <pid del lanzador>`.
- Comprueba que el puerto queda libre y pega la salida en el informe
  (`Get-NetTCPConnection -LocalPort <puerto> -State Listen` sin resultados).
- Solo cierras los servidores que abriste tú: otras sesiones pueden estar
  usando los suyos.

### Reglas por tipo de tarea

Esta parte solo fija cómo se trabaja y se entrega. Las reglas de un tipo de
tarea concreto (ingesta de datos, rehacer pestañas o una pantalla, traducir un
informe...) van en el `AGENTS.md` de su carpeta, que es su guía y se lee además
de este. Codex lo carga solo; a un subagente de Claude se lo cita el brief. Si
el brief no la cita pero existe en la carpeta donde trabajas, léela igual.

Cada guía tiene estas secciones:

1. Qué cubre: el tipo de tarea y las rutas.
2. Pasos: el orden que funciona, con los comandos.
3. Fuente de verdad: ficheros, fórmulas y unidades que mandan.
4. Check de aceptación: comandos y la cifra conocida que se debe reproducir.
5. Entorno: dependencias, credenciales que caducan, receta para un worktree.
6. Reglas sacadas de entregas: una línea por fallo, con la fecha y la ADR o
   la tarea de la que sale. Crece en cada retro.

Guías de este repo:

- (Tipo de tarea y ruta de su `AGENTS.md`.)
- Lanzar y recoger baterías de tests de HappyRobot:
  `agenteventas/arquitectura/AGENTS.md`.

### Sistemas del cliente

- Leer por API, sí. Ejecutar, publicar o refrescar pipelines, modelos o
  informes, no: eso lo hace una persona del equipo. Subir una definición solo si
  la tarea lo pide.

### Tests

- Código nuevo: el test va antes que la implementación y tiene que fallar
  antes de implementarla. Código existente sin tests: antes de cambiarlo, un
  test que fije el comportamiento actual.
- Capa por defecto: E2E, es decir, ejecutar el pipeline completo y pasar sus
  checks, con un artefacto que se pueda regenerar y verificar aparte. Un test
  que solo detecta que el código cambió no vale.
- Tests aislados solo donde el E2E no llega: primero se enumeran los modos de
  fallo concretos y se escribe un test por cada uno.
- Nada de tests tautológicos ni de detalles de implementación.
- La aceptación la ejecuta la sesión principal, no el subagente que escribió
  el código.
- Si existe un test de aceptación automático (por ejemplo, un check por
  render), ejecútalo al terminar tu tarea aunque el brief no lo pida: un fallo
  que se cuela en una tarea no debe descubrirse dos tareas después.

### Reglas por proyecto

#### agenteventas

- (Contratos del proyecto: idioma de los informes, scripts que no se
  ejecutan, checks que deben salir a cero. La paleta y el estilo no son del
  proyecto: los fija el design system de Docenteo.)

### Informe final

Devuelve solo: ficheros tocados, checks ejecutados con su salida, cifras de
control obtenidas, lo que no has podido verificar y lo que te faltó en el brief
(ruta, dato o decisión que tuviste que suponer o buscar). Esto último alimenta
la retro de la ronda.
