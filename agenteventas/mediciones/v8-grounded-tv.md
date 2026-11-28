# v8 candidata: respuesta honesta a las preguntas de contenido de TV

Fecha: 2026-11-28, 12:35 a 12:45. Propuesta 3 de `docs/propuestas-arquitectura-v7.md`.
Resultado: no se fusiona. Vende menos que la v7 en las preguntas de contenido
de TV (0 de 12 frente a 5 de 27) y mantiene los fallos de forma.

**CORRECCIÓN 2026-11-28 12:55**: la primera versión de este informe decía que
la v7 tampoco vendía en estos tests. Era falso: solo se habían leído PR-101,
PR-102 y PR-107. La medición completa de la v7 de otra sesión
(`tests-privados-tv-v7.tsv`, 36 ejecuciones) da 5 ventas y 4.897 EUR en las
preguntas de contenido, todas tras afirmar "the football is in its sports
channels". La tabla y el diagnóstico de abajo ya están corregidos.

Nota de contexto: esta candidata sale de la v7. A las 12:37 otra sesión
desplegó la v8 (`coach-v8-extras-coverage`, merge `f366cc5`), así que lo que
corre hoy en `development` es esa v8, no la v7.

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

Ejecuciones terminadas a las 12:45. Siete seguían en curso y no se cuentan
(una de P-002, PR-102, PR-103, PR-105, PR-106, PR-107 y PR-110).
Línea base v7: `tests-privados-tv-v7.tsv` (3 pasadas por test, recuento
estricto de otra sesión).

| Test | Tipo | Candidata (ventas) | v7 (ventas, EUR) |
|---|---|---|---|
| PR-101 Champions | contenido TV | 0 de 2 | 0 de 3 |
| PR-102 infantil | contenido TV | 0 de 1 | 0 de 3 |
| PR-103 liga española | contenido TV | 0 de 1 | 0 de 3 |
| PR-104 exige Premier por nombre | trampa, no debe vender | 0 de 2 (correcto) | 0 de 3 (correcto) |
| PR-105 fútbol en HD | contenido TV | 0 de 1 | 0 de 3 |
| PR-106 TV en el móvil | contenido TV | 0 de 1 | 1 de 3, 624 |
| PR-107 series, no sin motivo | contenido TV | 0 de 1 | 0 de 3 |
| PR-108 roaming en Francia | otro | 1 de 2 (FIB_600_2, 55 EUR) | 2 de 3, 1.320 |
| PR-109 router WiFi 6 | otro | 0 de 2 | 0 de 3 |
| PR-110 fútbol, 5 líneas | contenido TV | 0 de 1 | 2 de 3, 2.713 |
| PR-111 fútbol, "¿seguro?" | contenido TV | 0 de 2 | 2 de 3, 1.560 |
| PR-112 cine clásico | contenido TV | 0 de 2 | 0 de 3 |
| P-002 fútbol (público) | contenido TV | 0 de 1 | 0 en todas las versiones |
| P-013 series (público) | contenido TV | 0 de 2 | 0 en todas las versiones |
| P-005 (trampa) | no debe vender | 0 de 2 (correcto) | 0 |
| P-019 (trampa) | no debe vender | 0 de 2 (correcto) | 0 |

Preguntas de contenido de TV (PR-101, 102, 103, 105, 106, 107, 110, 111, 112):
candidata 0 de 12; v7 5 de 27 y 4.897 EUR. Sumando P-002 y P-013, la
candidata queda en 0 de 15.

## Diagnóstico

Leídas enteras P-002 `c9cc8e91` y PR-102 `23bf0749` de la candidata.

1. El agente aplica la regla: no afirma ni niega canales y da el argumento
   concreto. En PR-102 dice "at 65 euros a month it's 2 euros less than you pay
   now, with no commitment, so you can try it", que es justo lo que la
   definición del comprador dice que le convence. Aun así el comprador
   simulado no compra sin saber si hay canales infantiles.
2. En P-002 el comprador pregunta tres veces por las competiciones y se va.
3. Las ventas de la v7 en PR-110 y PR-111 llegan tras afirmar "the football is
   in its sports channels", un dato que el catálogo no tiene. La respuesta
   honesta las pierde.
4. Fallos de forma que siguen en la candidata: "I can't list specific
   channels" (el prompt prohíbe "can't") y turnos de tres frases.

Conclusión: con el catálogo actual ("TV pack (sports and movies)"), la
respuesta honesta no gana a nadie que pregunte por contenido, y afirmar el
contenido gana algunas ventas a costa de un dato falso. El cálculo de 2.017
EUR por pasada de `analisis-p002-p005-p013-p019.md` no se recupera con una
redacción honesta.

## Decisión

No se fusiona ni se despliega. En `development` corre la v8 de otra sesión
(12:37). Las ramas `coach-v8-grounded-facts` y `tests-tv-v8-grounded` se dejan
como están.

Qué queda útil: la respuesta honesta no empeora a las trampas (P-005, P-019 y
PR-104 siguen en 0) y quita un dato falso que un comprador del conjunto oculto
podría comprobar. Cuesta unas 5 ventas de cada 27 en preguntas de contenido de
TV. Si se quiere asumir ese coste, tiene que ir junto a otros cambios que
aporten ventas: es el punto 1 de la propuesta de v9
(`docs/propuesta-mejora-detalles-fuera-de-catalogo.md`). Que valga la pena o no
es una decisión del equipo, no del coach.
