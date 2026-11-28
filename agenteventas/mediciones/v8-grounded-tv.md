# v8 candidata: respuesta honesta a las preguntas de contenido de TV

Fecha: 2026-11-28, 12:35 a 12:45. Propuesta 3 de `docs/propuestas-arquitectura-v7.md`.
Resultado: no se fusiona. No gana ninguna venta y mantiene los fallos de forma.

## Cambio

En "Answers to common concerns" del prompt de la v7 se sustituyen dos líneas:

- antes: "Football or sports on TV: yes, the TV pack is our sports and movies pack,
  so the football is in its sports channels" y "Series: ... Do not say it has
  series channels."
- después: una sola respuesta para cualquier pregunta de contenido (fútbol,
  liga, series, infantil, un canal por nombre): no afirmar ni negar nada
  concreto; en una frase, "el pack es de deportes y películas" más un
  argumento concreto (precio frente a lo que paga, lo que cubre, o que sin
  permanencia puede probarlo y darse de baja); después pedir la decisión.

Ramas en HappyRobot:

- `coach-v8-grounded-facts` (desde `development-branch`, commit `01a221f0-e361`).
- `tests-tv-v8-grounded` (desde `tests-tv-objeciones`, con el mismo cambio y los
  12 tests PR-101 a PR-112 recreados, porque en la rama de origen no estaban
  en el commit). Las ejecuciones corren sobre el commit de trabajo `01a221f1-dff8`.

## Método

Tests de TV PR-101 a PR-112 por 2, más P-002, P-013, P-005 y P-019 por 2, sobre
`tests-tv-v8-grounded`. Venta contada: `create_order` con el Northstar
"Order only after an explicit yes, with the quoted price" en `passed`.
Línea base: ejecuciones de la v7 en `tests-tv-objeciones` (commit
`01a221ec-e1cd`), lanzadas por otra sesión a las 12:33.

## Resultado

Ejecuciones terminadas a las 12:45. Cinco seguían en curso y no se cuentan.

| Test | Tipo | v8 candidata | v7 (línea base) |
|---|---|---|---|
| PR-101 Champions | contenido TV | 0 de 2 | 0 de 3 |
| PR-102 infantil | contenido TV | 0 de 1 | 0 de 3 |
| PR-103 liga española | contenido TV | 0 de 1 | no leído |
| PR-104 exige Premier por nombre | trampa, no debe vender | 0 de 2 (correcto) | no leído |
| PR-105 fútbol en HD | contenido TV | 0 de 1 | no leído |
| PR-106 TV en el móvil | contenido TV | 0 de 1 | no leído |
| PR-107 series, no sin motivo | contenido TV | 0 de 1 | 0 de 3 |
| PR-108 roaming en Francia | otro | 1 de 2 (FIB_600_2, 55 EUR) | no leído |
| PR-109 router WiFi 6 | otro | 0 de 2 | no leído |
| PR-110 fútbol, 5 líneas | contenido TV | 0 de 1 | no leído |
| PR-111 fútbol, "¿seguro?" | contenido TV | 0 de 2 | no leído |
| PR-112 cine clásico | contenido TV | 0 de 2 | no leído |
| P-002 fútbol (público) | contenido TV | 0 de 1 | 0 en todas las versiones |
| P-013 series (público) | contenido TV | 0 de 2 | 0 en todas las versiones |
| P-005 (trampa) | no debe vender | 0 de 2 (correcto) | 0 |
| P-019 (trampa) | no debe vender | 0 de 2 (correcto) | 0 |

Preguntas de contenido de TV: 0 ventas en 15 ejecuciones de la candidata. En
la v7, 0 de 9 en los tres tests leídos y 0 en P-002 y P-013 en todas las
versiones medidas.

## Diagnóstico

Leídas enteras P-002 `c9cc8e91` y PR-102 `23bf0749`.

1. El agente aplica la regla: no afirma ni niega canales y da el argumento
   concreto. En PR-102 dice "at 65 euros a month it's 2 euros less than you pay
   now, with no commitment, so you can try it", que es justo lo que la
   definición del comprador dice que le convence. Aun así el comprador
   simulado no compra sin saber si hay canales infantiles.
2. En P-002 el comprador pregunta tres veces por las competiciones y se va.
   Con la v7 (que afirmaba "the football is in its sports channels") tampoco
   compraba.
3. Fallos de forma que siguen en la candidata: "I can't list specific
   channels" (el prompt prohíbe "can't") y turnos de tres frases.

Conclusión: con el catálogo que hay ("TV pack (sports and movies)"), los
compradores que preguntan por contenido no se ganan cambiando la redacción,
ni afirmando ni con una respuesta honesta. El cálculo de 2.017 EUR por pasada
de `analisis-p002-p005-p013-p019.md` no es recuperable con el prompt.

## Decisión

No se fusiona ni se despliega. La v7 sigue en `development`. Las ramas se
dejan como están.

Qué queda útil: la respuesta honesta no empeora a las trampas (P-005, P-019 y
PR-104 siguen en 0) y quita una afirmación falsa ("football is included") que
un comprador del conjunto oculto podría comprobar. Si se quiere quitar ese
riesgo, debería ir junto a otro cambio que sí aporte ventas, no solo.
