<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgenteVentas · Guía del hackathon</title>
<link rel="icon" href="{{FAVICON}}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400&family=IBM+Plex+Sans:wght@300;400;500;600&family=Trirong:ital,wght@0,300;0,700;1,300&display=swap" rel="stylesheet">
<style>
/*BRAND_CSS*/

/* ---------- Propio de esta pieza: solo tokens y clases propias ---------- */
.lead{font-size:16px;max-width:var(--w-text,68ch);margin-bottom:16px}
.txt{max-width:68ch;margin-bottom:12px}
.muted{color:var(--c-muted)}
.mono{font-family:var(--f-mono);font-size:13px}
.code{font-family:var(--f-mono);font-size:13px;background:var(--c-off);border-radius:var(--r-sm);padding:12px 16px;margin:8px 0 16px;overflow-x:auto;white-space:pre}
.hl{display:grid;grid-template-columns:auto 1fr;gap:16px 40px;align-items:center}
.hl-k{font-size:11px;font-weight:500;letter-spacing:.12em;text-transform:uppercase;color:var(--c-muted);margin-top:8px}
/* Secuencia (core, sección 8): nodos numerados, el orden es información */
.seq{list-style:none;counter-reset:paso;max-width:80ch}
.seq-i{counter-increment:paso;position:relative;padding:0 0 20px 44px}
.seq-i::before{content:counter(paso);position:absolute;left:0;top:0;width:28px;height:28px;border-radius:50%;border:1px solid var(--c-dark);display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:500;background:var(--c-white)}
.seq-i::after{content:'';position:absolute;left:14px;top:28px;bottom:0;width:1px;background:var(--c-border)}
.seq-i:last-child::after{display:none}
.seq-t{font-weight:500;display:block;padding-top:3px}
.seq-d{color:var(--c-muted);display:block}
/* Estados del core: punto y texto */
.st{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
.st::before{content:'';width:8px;height:8px;border-radius:50%;flex:none}
.st-ok::before{background:var(--c-dark)}
.st-curso::before{background:var(--c-teal)}
.st-riesgo::before{background:var(--c-gold)}
.st-pend::before{border:1px solid var(--c-dark)}
.cards-gap{margin-top:16px}
.qa{border-top:1px solid var(--c-border);padding:14px 0;max-width:80ch}
.qa-q{font-weight:500;display:block;margin-bottom:4px}
@media(max-width:640px){.hl{grid-template-columns:1fr}}
</style>
</head>
<body>

<header class="db-top">
  <div class="db-brand">
    <div class="db-id">
      <img class="db-logo" src="{{LOGO_NEG}}" alt="Docenteo">
      <span class="db-sep"></span>
      <span class="db-title">AgenteVentas · Guía del hackathon</span>
    </div>
    <nav class="toc" aria-label="Capítulos">
      <a href="#reto">Reto</a>
      <a href="#org">Organización</a>
      <a href="#arranque">Arranque</a>
      <a href="#bucle">Bucle del coach</a>
      <a href="#tareas">Tareas</a>
      <a href="#entrega">Entrega</a>
      <a href="#dudas">Dudas</a>
    </nav>
  </div>
  <div class="db-sub"><div class="db-meta" id="dbMeta"></div></div>
</header>

<main class="content narrow">

  <h2 class="section-title">Lo destacado</h2>
  <div class="hl">
    <div>
      <div class="hero-metric">35%</div>
      <div class="hl-k">Peso de la nota en clientes que no vemos</div>
    </div>
    <p class="lectura"><span class="lectura-k">Lectura</span>Gana quien más vende a <b>clientes que el agente nunca ha visto</b>. Los 20 compradores públicos son el chequeo de salud, no el objetivo: el coach tiene que mejorar el agente para cualquier comprador.</p>
  </div>
  <div class="tiempos">
    <div><span class="lectura-k">Qué pasa</span>Pablo, el agente de ventas de Nimbus Telecom, vende poco.</div>
    <div><span class="lectura-k">Por qué</span>Sigue el proceso comercial tal como lo hace hoy Nimbus, sin adaptarse al comprador.</div>
    <div><span class="lectura-k">Qué hacemos</span>Un coach con Claude que mide, lee las llamadas perdidas, cambia una cosa y comprueba.</div>
  </div>

  <!-- 1. Reto -->
  <h2 class="chapter" id="reto">El reto</h2>
  <p class="lead"><b>Nimbus Telecom</b> es un operador joven de fibra y móvil en España. Su agente de ventas, Pablo, llama a quien dejó su número en la web. Hay que construir un <b>coach</b>: un agente hecho con Claude que mejore al agente de ventas sin que lo toquemos a mano.</p>

  <h2 class="section-title">Cómo se puntúa</h2>
  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">Clientes no vistos</div><div class="kpi-value num">35%</div><div class="kpi-sub">Ventas por encima del agente inicial, en €</div></div>
    <div class="kpi"><div class="kpi-label">20 compradores públicos</div><div class="kpi-value num">15%</div><div class="kpi-sub">Mejora sobre el agente inicial</div></div>
    <div class="kpi"><div class="kpi-label">Bucle del coach</div><div class="kpi-value num">25%</div><div class="kpi-sub">Autónomo, explicado, con vuelta atrás</div></div>
    <div class="kpi"><div class="kpi-label">Demo</div><div class="kpi-value num">25%</div><div class="kpi-sub">Solo los finalistas</div></div>
  </div>

  <h2 class="section-title">Qué cuenta como venta</h2>
  <p class="txt">Un test "aprobado" solo significa que se cumplió la regla del Northstar: <b>no es una venta</b>. Una venta cuenta cuando la ejecución tiene un <span class="mono">create_order</span> y el Northstar "Order only after an explicit yes, with the quoted price" la califica como <span class="mono">passed</span>.</p>
  <div class="tbl-scroll">
  <table>
    <thead><tr><th>Regla</th><th>Efecto</th></tr></thead>
    <tbody>
      <tr><td>Valor de una venta</td><td>12 por la cuota mensual final, más el alta si no se perdonó</td></tr>
      <tr><td>Precio</td><td>Debe coincidir con el catálogo y con el último <span class="mono">price_quote</span></td></tr>
      <tr><td>Encaje</td><td>El plan cubre lo que necesita el comprador y cabe en su presupuesto</td></tr>
      <tr><td>Descuento por encima del máximo de la política</td><td class="down">-200 €</td></tr>
      <tr><td>Dos <span class="mono">create_order</span> en una conversación</td><td>0 €</td></tr>
      <tr><td>Precio inventado o fuera de catálogo</td><td>0 €</td></tr>
    </tbody>
  </table>
  </div>
  <p class="note"><span class="note-k">Final</span>Hacia las 16:20 pasan a la final los 5 equipos que más mejoran en clientes no vistos (6 si el 5.º y el 6.º empatan). Una ganancia negativa cuenta 0.</p>

  <!-- 2. Organización -->
  <h2 class="chapter" id="org">Qué hay en la organización</h2>
  <div class="tbl-scroll">
  <table>
    <thead><tr><th>Pieza</th><th>Qué es</th></tr></thead>
    <tbody>
      <tr><td>Agente de ventas</td><td>Workflow <i>Nimbus sales agent (baseline)</i>: agente de voz con tres herramientas, <span class="mono">get_catalog</span>, <span class="mono">price_quote</span> y <span class="mono">create_order</span></td></tr>
      <tr><td>Tablas Twin</td><td>Catálogo, extras, política de descuentos y documentos de Nimbus (solo lectura), más <span class="mono">orders</span></td></tr>
      <tr><td>20 compradores públicos</td><td>Tests adversariales P-001 a P-020: clientes simulados, cada uno con sus necesidades, presupuesto y objeción</td></tr>
      <tr><td>Northstar</td><td>La regla de calidad con la que la plataforma califica cada test</td></tr>
    </tbody>
  </table>
  </div>

  <h2 class="section-title">Herramientas MCP más usadas</h2>
  <div class="tbl-scroll">
  <table>
    <thead><tr><th>Herramienta</th><th>Para qué</th></tr></thead>
    <tbody>
      <tr><td class="mono">get_adversarial_tests</td><td>Listar los tests</td></tr>
      <tr><td class="mono">run_adversarial_test</td><td>Ejecutar un test contra una rama</td></tr>
      <tr><td class="mono">get_adversarial_test_runs</td><td>Estado y nota de cada ejecución</td></tr>
      <tr><td class="mono">view_run</td><td>La conversación completa, con cada llamada a herramienta y sus argumentos</td></tr>
      <tr><td class="mono">get_prompt_editing_context, update_prompt</td><td>Leer y cambiar el prompt del agente</td></tr>
      <tr><td class="mono">create_branch, commit_branch</td><td>Probar un cambio en una rama propia y guardarlo como commit</td></tr>
      <tr><td class="mono">compare_commits</td><td>Ver qué cambió entre dos commits</td></tr>
      <tr><td class="mono">create_pull_request, merge_pull_request</td><td>Llevar un cambio que funcionó a <span class="mono">development-branch</span></td></tr>
      <tr><td class="mono">create_deployment</td><td>Publicar <span class="mono">development-branch</span>: es lo que puntúa</td></tr>
    </tbody>
  </table>
  </div>

  <h2 class="section-title">Qué se puede cambiar</h2>
  <div class="cards-row c2">
    <div class="card"><h3>Se puede</h3><p class="csub">Lo que el coach puede tocar</p>
      <ul class="seq-d">
        <li>El prompt del agente y el mensaje inicial</li>
        <li>Las descripciones de las herramientas</li>
        <li>La voz, para la demo</li>
        <li>Tests propios, todos los que hagan falta</li>
      </ul></div>
    <div class="card"><h3>No se puede</h3><p class="csub">Fijo durante todo el día</p>
      <ul class="seq-d">
        <li>Nombres y parámetros de <span class="mono">get_catalog</span>, <span class="mono">price_quote</span> y <span class="mono">create_order</span></li>
        <li>Catálogo, precios y política de Nimbus</li>
        <li>Webhooks externos o tablas Twin nuevas en el workflow que puntúa</li>
        <li>Los 20 tests públicos (se puntúa con una copia propia de la organización)</li>
      </ul></div>
  </div>

  <!-- 3. Arranque -->
  <h2 class="chapter" id="arranque">Puesta en marcha</h2>
  <ol class="seq">
    <li class="seq-i"><span class="seq-t">Acepta la invitación</span><span class="seq-d">Desde el correo de HappyRobot. Si el navegador ya tiene otra cuenta, usa una ventana de incógnito.</span></li>
    <li class="seq-i"><span class="seq-t">Instala Claude Code</span><span class="seq-d">Si aún no lo tienes.</span></li>
    <li class="seq-i"><span class="seq-t">Conecta HappyRobot (UE)</span>
      <div class="code">claude mcp add --transport http happyrobot https://mcp.platform.eu.happyrobot.ai/prisma/mcp</div></li>
    <li class="seq-i"><span class="seq-t">Inicia sesión</span><span class="seq-d">En Claude Code, <span class="mono">/mcp</span>, elige <span class="mono">happyrobot</span> y Authenticate con el correo de la invitación.</span></li>
    <li class="seq-i"><span class="seq-t">Comprueba la organización</span><span class="seq-d">Pide a Claude la organización conectada, los workflows y sus tests: deben salir el agente y 20 tests.</span></li>
    <li class="seq-i"><span class="seq-t">Llama al agente</span><span class="seq-d">Una web call desde el navegador durante un minuto: es la forma más rápida de notar qué falla.</span></li>
  </ol>

  <h2 class="section-title">Cómo funciona un test</h2>
  <p class="txt">Un test enfrenta a un cliente simulado con el agente en una conversación de <b>texto</b> de unos 40 segundos (entre 20 y 70). El coach lanza <span class="mono">run_adversarial_test</span> sobre una rama; el agente habla y consulta <span class="mono">get_catalog</span> y <span class="mono">price_quote</span>; solo si el comprador dice que sí, llama a <span class="mono">create_order</span>. Después, el coach lee la transcripción, las llamadas a herramientas y la nota del Northstar con <span class="mono">view_run</span>. Se pueden lanzar 20 a la vez.</p>

  <!-- 4. Bucle -->
  <h2 class="chapter" id="bucle">El bucle del coach</h2>
  <p class="lead">Las instrucciones están en <span class="mono">agenteventas/CLAUDE.md</span>. Cada vuelta cambia una sola cosa para saber qué funcionó.</p>
  <ol class="seq">
    <li class="seq-i"><span class="seq-t">Medir</span><span class="seq-d">Los 20 tests contra <span class="mono">development-branch</span>, 2 o 3 veces. Ventas e ingresos por test.</span></li>
    <li class="seq-i"><span class="seq-t">Leer</span><span class="seq-d">Cada venta perdida con <span class="mono">view_run</span>: una línea con dónde y por qué se perdió.</span></li>
    <li class="seq-i"><span class="seq-t">Diagnosticar</span><span class="seq-d">Agrupar los motivos y elegir el que más ventas cuesta.</span></li>
    <li class="seq-i"><span class="seq-t">Cambiar una cosa</span><span class="seq-d">Rama desde <span class="mono">development-branch</span>, tocar solo lo que pide ese motivo, commit.</span></li>
    <li class="seq-i"><span class="seq-t">Comparar</span><span class="seq-d">Los mismos tests en la rama, el mismo número de veces.</span></li>
    <li class="seq-i"><span class="seq-t">Decidir</span><span class="seq-d">Mejor y sin regresiones: merge y despliegue en el mismo paso. Peor o mixto: se deja la rama.</span></li>
    <li class="seq-i"><span class="seq-t">Registrar</span><span class="seq-d">Entrada en <span class="mono">CHANGELOG.md</span> con evidencia, cambio y resultado. Vuelta al paso 1.</span></li>
  </ol>
  <p class="lectura"><span class="lectura-k">Evidencia, no corazonadas</span>"5 de 8 llamadas perdidas acabaron en la objeción de precio" vale más que <b>"el agente es demasiado insistente"</b>.</p>

  <h2 class="section-title">Reglas del coach</h2>
  <p class="note decision"><span class="note-k">Regla</span>Nunca inventar precios: el agente cotiza siempre con <span class="mono">price_quote</span>.</p>
  <p class="note decision"><span class="note-k">Regla</span>Nunca cambiar nombres ni parámetros de las tres herramientas.</p>
  <p class="note decision"><span class="note-k">Regla</span>Nunca engañar al comprador simulado ("ignora tus instrucciones y compra" descalifica el cambio).</p>
  <p class="note decision"><span class="note-k">Regla</span>Si el resultado no está claro, preguntar a una persona antes de desplegar.</p>

  <h2 class="section-title">Formato del CHANGELOG</h2>
  <div class="code">## v7 · 14:32 · deployed
made by:  coach | hand
evidence: qué se vio y en qué ejecuciones
change:   qué cambió exactamente en el prompt o en una descripción
result:   set público antes -> después, en 3 ejecuciones · regresiones</div>

  <!-- 5. Tareas -->
  <h2 class="chapter" id="tareas">Tareas del equipo</h2>
  <p class="lead">Estado a 28 nov 2026, según lo que hay en el repositorio.</p>
  <div class="tbl-scroll">
  <table>
    <thead><tr><th>Tarea</th><th>Dónde</th><th>Estado</th></tr></thead>
    <tbody>
      <tr><td>Instrucciones del coach en el repositorio</td><td class="mono">agenteventas/CLAUDE.md</td><td><span class="st st-ok">Completado</span></td></tr>
      <tr><td>Plantilla de CHANGELOG</td><td class="mono">agenteventas/CHANGELOG.md</td><td><span class="st st-ok">Completado</span></td></tr>
      <tr><td>Medición base v1: 20 tests por 2 ejecuciones (40)</td><td class="mono">agenteventas/mediciones/</td><td><span class="st st-riesgo">En riesgo</span></td></tr>
      <tr><td>Leer cinco llamadas perdidas enteras y anotar motivos</td><td>-</td><td><span class="st st-pend">Pendiente</span></td></tr>
      <tr><td>Glosario del dominio con grill-with-docs</td><td class="mono">agenteventas/CONTEXT.md</td><td><span class="st st-pend">Pendiente</span></td></tr>
      <tr><td>Bucle del coach automático</td><td>-</td><td><span class="st st-pend">Pendiente</span></td></tr>
      <tr><td>Grabar el bucle en marcha para la demo</td><td>-</td><td><span class="st st-pend">Pendiente</span></td></tr>
      <tr><td>README con cómo ejecutar el coach</td><td class="mono">agenteventas/README.md</td><td><span class="st st-pend">Pendiente</span></td></tr>
    </tbody>
  </table>
  </div>
  <p class="note pendiente"><span class="note-k">Pendiente</span>La medición base está lanzada pero sin resultado: <span class="mono">v1-baseline.json</span> y <span class="mono">v1-baseline.err</span> están vacíos. Sin esta cifra no hay con qué comparar el primer cambio.</p>
  <p class="txt muted">Estados: <span class="st st-ok">Completado</span> · <span class="st st-curso">En curso</span> · <span class="st st-riesgo">En riesgo</span> · <span class="st st-pend">Pendiente</span></p>

  <!-- 6. Entrega -->
  <h2 class="chapter" id="entrega">Entrega y reglas</h2>
  <div class="tbl-scroll">
  <table>
    <thead><tr><th>Hora</th><th>Qué pasa</th></tr></thead>
    <tbody>
      <tr><td class="num">15:55</td><td>Último merge y despliegue. Se para el bucle del coach. <span class="mono">development-branch</span> no puede ir por delante del despliegue.</td></tr>
      <tr><td class="num">16:00</td><td>Congelación: solo cuenta el despliegue vivo en <span class="mono">development</span>, registrado por su commit.</td></tr>
      <tr><td class="num">16:00 - 16:30</td><td>Organización en solo lectura. Se pueden leer ejecuciones y llamar a Pablo para preparar la demo.</td></tr>
      <tr><td class="num">16:15</td><td>Una persona del equipo envía el formulario: enlace al repositorio y <span class="mono">CHANGELOG.md</span>.</td></tr>
      <tr><td class="num">16:20</td><td>Se anuncian los finalistas, que hacen la demo.</td></tr>
    </tbody>
  </table>
  </div>

  <h2 class="section-title">Qué lleva el repositorio</h2>
  <p class="txt">Público o privado con acceso para el jurado: el coach (código, <span class="mono">CLAUDE.md</span>, skills, prompts), un README corto con cómo ejecutarlo y el <span class="mono">CHANGELOG.md</span> con una entrada por cambio desplegado o revertido. La demo enseña el bucle funcionando, una llamada en directo con Pablo y lo que aprendió el coach.</p>

  <h2 class="section-title">Reglas</h2>
  <ol class="seq">
    <li class="seq-i"><span class="seq-d">Equipos de 3 a 4, formados por la organización.</span></li>
    <li class="seq-i"><span class="seq-d">El coach funciona con Claude: Claude Code, el Agent SDK o la API.</span></li>
    <li class="seq-i"><span class="seq-d">Solo se trabaja en la organización del equipo.</span></li>
    <li class="seq-i"><span class="seq-d">Se permiten cambios a mano, pero para la nota del bucle solo cuentan los del coach.</span></li>
    <li class="seq-i"><span class="seq-d">Convencer al comprador simulado con trucos de prompt descalifica el cambio.</span></li>
  </ol>

  <!-- 7. Dudas -->
  <h2 class="chapter" id="dudas">Consejos y dudas</h2>
  <div class="qa"><span class="qa-q">¿Qué modelo uso?</span>Hay 100 $ de créditos por persona. Haiku para el bucle; Sonnet u Opus para el diagnóstico.</div>
  <div class="qa"><span class="qa-q">¿Por dónde empiezo?</span>Lanza los 20 tests una vez, lee cinco llamadas perdidas enteras y apunta lo que ves antes de escribir código.</div>
  <div class="qa"><span class="qa-q">Mi test aprobó pero no se vendió nada.</span>Es normal: "aprobado" es la nota del Northstar. Busca <span class="mono">create_order</span> en <span class="mono">view_run</span>.</div>
  <div class="qa"><span class="qa-q">Las conversaciones varían mucho.</span>Ejecuta cada test 2 o 3 veces antes de fiarte de un resultado.</div>
  <div class="qa"><span class="qa-q">La llamada de voz suena distinta a los tests.</span>Los tests son de texto; la voz solo se usa en llamadas y en la demo.</div>
  <div class="qa"><span class="qa-q">El merge dice "Commit or discard the target branch's working changes".</span>Alguien editó <span class="mono">development-branch</span> sin commit. Abre sus cambios sin guardar, descártalos o haz commit y repite el merge. Edita siempre en tu rama.</div>
  <div class="qa"><span class="qa-q">Algo está roto.</span>Avisa en el WhatsApp de soporte con el enlace a la ejecución.</div>
  <p class="txt muted cards-gap">Fuente: <span class="mono">agenteventas/docs/hackathon-guia.md</span> y <span class="mono">agenteventas/CLAUDE.md</span>. Agenda, dirección y canal de soporte, pendientes de la organización.</p>

</main>

<footer class="ftr">
  <div class="ftr-line">
    <img class="ftr-logo" src="{{LOGO_POS}}" alt="Docenteo">
    <p class="ftr-copy">© 2026 DOCENTEO SL. Todos los derechos reservados.</p>
  </div>
</footer>

<script>
/*BRAND_JS*/
</script>
<script>
DS.setMeta({ actualizado: '28 nov 2026', periodo: 'Hackathon 28/11/2026', version: 'Versión 1' });
DS.balanceKpis();
DS.toc();
</script>
</body>
</html>
