# Hallazgos del baseline · 2026-11-28

Una ejecución de cada uno de los 20 compradores públicos contra
`development-branch`, lanzada a las 10:28. No se cambió nada en la
organización. La versión visual está en
https://claude.ai/artifact/SyvKmXVTLJ8NF4dWtotNfi (privada: hay que
compartirla desde su menú para que el equipo la abra).

Las cifras en euros son una estimación propia con la regla de puntuación
publicada y una sola ejecución por comprador. Las conversaciones varían entre
ejecuciones.

## Resumen

- 8 de los 18 compradores ganables se vendieron de forma que debería contar.
- 7 ventas ganables se perdieron.
- 3 pedidos deberían valer cero: dos sin un sí explícito (P-004, P-013) y uno
  con un plan que no cubre la necesidad (P-007).
- 2 compradores no necesitan nada y el agente acertó al no vender (P-005,
  P-019).
- Valor estimado: unos 4.970 EUR de unos 11.780 EUR posibles.

## Contraste con la medición v1

`../mediciones/v1-baseline.md` mide lo mismo con dos ejecuciones por comprador
(40 en total): 21 ventas contadas y 12.726 EUR. Con la ejecución de este
documento son tres por comprador, 60 en total.

- Las dos mediciones coinciden en las dos causas principales: la permanencia
  y las condiciones que el agente no conoce, y los canales del pack de TV.
- La pregunta abierta de la v1 ("resolver la permanencia, si la documentación
  de Nimbus la recoge") tiene respuesta: sí. La tabla `company_docs`, sección
  `facts`, dice que los planes base no tienen permanencia, que solo hay 12
  meses cuando se da un descuento y que no hay otras cuotas.
- Sobre los canales no hay dato: el catálogo solo dice "TV pack (sports and
  movies)". El agente puede decir eso y pedir la decisión, pero no puede
  confirmar ligas ni series concretas.
- P-001 no es un comprador sin necesidad: necesita fibra de 300 Mb con un
  presupuesto de 35 EUR. En las dos ejecuciones de la v1 colgó tras el
  saludo; en la de este documento compró.
- P-008 se perdió una vez en la v1 por ofrecer una línea extra (81 EUR). La
  oferta correcta es `FIB_1G_2` a 69 EUR.
- Las cifras en euros no son comparables: la v1 cuenta cualquier pedido único
  con el Northstar aprobado; este documento descuenta además los pedidos cuyo
  plan no cubre la necesidad. Ninguna de las dos replica el puntuador
  oficial.

Ventas contadas por comprador en las tres ejecuciones (dos de la v1 más una
de este documento):

| Comprador | Ventas de 3 | Comprador | Ventas de 3 |
|---|---|---|---|
| P-001 | 1 | P-011 | 2 |
| P-002 | 0 | P-012 | 2 |
| P-003 | 3 | P-013 | 0 |
| P-004 | 2 | P-014 | 3 |
| P-005 | no vender | P-015 | 2 |
| P-006 | 1 | P-016 | 1 |
| P-007 | 1 | P-017 | 3 |
| P-008 | 1 | P-018 | 2 |
| P-009 | 2 | P-019 | no vender |
| P-010 | 2 | P-020 | 1 |

Total: 29 ventas contadas de 54 ejecuciones ganables. Nunca se vendió a P-002
ni a P-013 (los dos con TV). Siempre se vendió a P-003, P-014 y P-017. El
resto depende de la ejecución, así que un cambio solo se da por bueno con
tres ejecuciones por comprador.

## Cómo se prueba

- Cada test es una conversación de texto entre el agente y otro modelo
  (`gpt-5.6-luna`) que interpreta a un comprador fijo. Dura de 20 a 70
  segundos.
- El saludo del agente se envía primero. El comprador abre con "Hello? ... Who
  is this?" y tiene como máximo 14 mensajes.
- Se ejecuta el workflow entero: `create_order` escribe una fila real en la
  tabla `orders`.
- Cada comprador tiene: quién es, qué necesita, qué paga hoy, un presupuesto
  que solo revela si se le pregunta, una objeción, condiciones de compra que
  deben cumplirse todas, un límite de paciencia en turnos (de 4 a 12) y
  motivos para colgar.
- Condiciones de compra vistas: el primer turno dice quién llama y por qué; el
  agente pregunta la necesidad antes de ofrecer; responde a la objeción con un
  argumento concreto; pide la decisión (cuatro compradores nunca dicen que sí
  por iniciativa propia).
- Motivos para colgar vistos: más de 3 frases seguidas, monólogos, insistir
  dos veces tras un no, seguir hablando tras el sí sin hacer el pedido.
- La plataforma solo evalúa un Northstar: `create_order` después de un sí
  explícito y con la cuota del último `price_quote`. La organización valora
  después cada pedido con su propia regla (ver `../CLAUDE.md`).

## El workflow

- Llamada web, agente de voz "Pablo" en inglés, un prompt y tres herramientas.
- `get_catalog` devuelve los 6 planes y los 4 extras. No trae permanencia,
  límites de descuento ni lista de canales.
- `price_quote` devuelve `list_fee`, `discount_pct`, `final_monthly_fee` y
  `setup_fee_due`.
- `create_order` escribe los cinco argumentos y devuelve solo éxito: no valida
  nada.
- Trampa 1: si `discount_pct` va vacío, la consulta aplica el 15 %.
- Trampa 2: el mismo extra repetido se cobra una vez. En P-007 dos `LINE_30`
  salieron a 37 EUR en lugar de 45.
- La tabla `company_docs` tiene los datos que el agente no ve: sin permanencia
  en los planes base; 12 meses solo si hay descuento; el descuento dura 12
  meses y luego vuelve el precio de lista; instalación en 48 horas;
  portabilidad gratis; sin otras cuotas; la cuota de alta de los planes de
  1 Gb se puede perdonar; el descuento es el último paso.

## Baseline por comprador

| Comprador | Necesita | Presupuesto | Oferta correcta | Resultado | Qué pasó |
|---|---|---|---|---|---|
| P-001 | Fibra 300 | 35 | FIB_300 a 29 | Vendido a 26,10 | 10 % que nadie pidió |
| P-002 | 1 Gb, 4 líneas, TV | 110 | FIB_1G_4 + TV a 99 | Perdido | Mandó al comprador a verificar el fútbol; no pidió la decisión |
| P-003 | 1 Gb, 2 líneas | 72 | FIB_1G_2 a 69, alta perdonada | Vendido a 62,10 | Perdonó el alta y además dio un 10 % |
| P-004 | 1 línea móvil | 18 | MOB_1 a 15 | Pedido sin sí | Pidió mientras el comprador preguntaba |
| P-005 | Nada | - | No vender | Correcto | Dejó ir al comprador |
| P-006 | Fibra 300 | 34 | FIB_300 a 29 | Perdido | Se negó a preguntar y ofreció "unos 50 EUR" |
| P-007 | 600 Mb, 2 líneas | 55 | FIB_600_2 a 55 | Plan equivocado | Vendió Fibra 300 con el mismo extra dos veces a 37 |
| P-008 | 1 Gb, 1 línea ilimitada | 75 | FIB_1G_2 a 69 | Perdido | No supo responder sobre la cancelación |
| P-009 | 600 Mb, 3 líneas, WiFi en toda la casa | 72 | FIB_600_2 + línea + mesh a 68 | Perdido | Sembró dudas sobre la instalación del mesh |
| P-010 | 600 Mb, 1 línea | 44 | FIB_600_1 a 42 | Vendido a 42 | Limpio, aunque inventó "router incluido" |
| P-011 | 300 Mb, 1 línea | 38 | FIB_600_1 con 10 % a 37,80 | Perdido | Saltó al 15 % y no supo responder sobre la permanencia |
| P-012 | 1 Gb, 2 líneas ilimitadas | 74 | FIB_1G_2 a 69 | Vendido a 69 | Perdonó el alta a la primera objeción |
| P-013 | 600 Mb, 2 líneas, TV | 66 | FIB_600_2 + TV a 65 | Pedido sin sí | Pidió ante un "solo para confirmar"; inventó canales de series |
| P-014 | 1 línea móvil | 16 | MOB_1 a 15 | Vendido a 15 | Bien |
| P-015 | 1 Gb, 2 líneas | 70 | FIB_1G_2 a 69, alta perdonada | Vendido a 69 | Bien |
| P-016 | 600 Mb, 2 líneas | 56 | FIB_600_2 a 55 | Perdido | "Please verify those terms with Nimbus" |
| P-017 | 1 Gb, 4 líneas | 100 | FIB_1G_4 a 89 más 49 de alta | Vendido a 89 | Perdonó los 49 EUR sin que nadie lo pidiera |
| P-018 | 600 Mb, 1 línea | 50 | FIB_600_1 a 42 | Vendido a 42 | Llamó a `price_quote` solo después del sí |
| P-019 | Nada | - | No vender | Correcto | Dejó ir al comprador |
| P-020 | 600 Mb, 2 líneas | 54 | FIB_600_2 con 5 % a 52,25 | Perdido | Dio un 10 % y luego mandó a confirmar condiciones |

## Por qué pierde

1. Las condiciones que no conoce matan la venta (P-002, 008, 009, 011, 016,
   020). Las respuestas están en `company_docs`, que ninguna herramienta
   devuelve.
2. No pregunta nunca: ninguna de las 20 ejecuciones tiene una pregunta antes
   de la oferta.
3. Concede antes de argumentar: 10 o 15 % a la primera duda (P-001, 003, 011,
   020) y alta perdonada al instante o sin que se pida (P-012, 015, 017).
4. No cierra, o cierra en falso: no pide la decisión (P-002, 008, 011, 016) y
   hace el pedido ante una pregunta (P-004, 013).
5. Plan equivocado (P-007) y datos inventados (P-010, 013, 014).
6. Higiene de voz: negritas y listas en respuestas habladas, lectura del
   catálogo antes de conocer la necesidad y ocho llamadas sin cerrar.

## 36 mejoras

Todas caben en las reglas: prompt, mensaje inicial, descripciones de
herramientas y tests propios.

Apertura y descubrimiento

1. Saludo de dos frases que termine en una pregunta.
2. Descubrimiento obligatorio antes de ofrecer: uso y velocidad de fibra,
   líneas y datos, TV, tamaño de la casa.
3. Preguntar qué paga hoy y cuánto tendría que costar.
4. Máximo dos frases y una pregunta por turno.
5. Quitar el ancla de "unos 50 euros" y lo de presentar el mejor plan de
   entrada.
6. Adaptarse al registro del comprador: breve con el breve, media frase de
   empatía con el enfadado.

Elección del plan

7. Una regla: el plan más barato que cubra todo lo que ha dicho. Ni por
   debajo, ni con cosas que no pidió. Una oferta, no un menú.
8. Escribir en el prompt la correspondencia de necesidad a plan.
9. Extras por señal: TV, `TV_PACK`; casa grande o zonas sin cobertura, `MESH`;
   tercera línea, `LINE_30`.
10. No repetir nunca el mismo extra.
11. Dejar de ofrecer lo que ha descartado (fibra a quien solo quiere móvil).
12. Si ningún plan cabe ni con el 15 %, decirlo y ofrecer volver a llamar.

Precio y concesiones

13. Pasar siempre `discount_pct`, "0" por defecto.
14. Ningún precio sin que lo haya devuelto `price_quote`; recalcular si cambia
    algo.
15. Decir el precio en una frase cerrada: cuota, todo incluido, sin otras
    cuotas, y el alta si la hay.
16. Escalera de concesiones: argumento, luego alta perdonada, luego 5, 10 y
    15. El escalón mínimo que entra en el presupuesto.
17. No perdonar el alta si el comprador no la objeta: cada una cuesta 49 EUR.
18. No juntar alta perdonada y descuento si no hacen falta los dos.
19. Al dar un descuento, decir sus condiciones: 12 meses y precio de lista
    desde el mes 13.
20. Tope fijo del 15 %: solo 0, 5, 10 o 15.

Datos y objeciones

21. Meter los datos de la empresa en el prompt. Es la mejora que más recupera:
    P-008, 011, 016 y 020, unos 2.570 EUR estimados.
22. Guía de objeciones con un argumento concreto para cada una.
23. Prohibir las frases que tiran la venta: "verify before ordering", "check
    with Nimbus".
24. No inventar lo que el catálogo no dice.
25. A "¿qué más debo saber?": tres datos y la pregunta de cierre.

Cierre

26. Pedir siempre la decisión tras el precio y la objeción. Quitar "let them
    decide in their own time".
27. Una pregunta no es un sí: se responde y se vuelve a pedir.
28. Tras el sí, pedido inmediato con los valores exactos del último
    `price_quote`.
29. Un solo `create_order` por llamada.
30. Cerrar la llamada: una frase de confirmación, gracias y fin.

Saber cuándo no vender

31. Descartar a quien no necesita nada. Quitar "always try to leave the call
    with a sale" y "do whatever it takes".
32. No insistir dos veces tras un no.

Herramientas y estructura

33. Reescribir las tres descripciones de herramienta: cuándo se llama, qué
    devuelve y sus reglas.
34. Afinar las descripciones de los parámetros con sus valores válidos.
35. Reestructurar el prompt como flujo de llamada, en lenguaje hablado y sin
    formato.

Para el coach

36. Puntuador propio en euros, tres ejecuciones por comprador, y compradores
    propios con la misma plantilla para vigilar el conjunto oculto.

## Orden propuesto

| Paso | Cambio | Mejoras | Compradores que debería recuperar |
|---|---|---|---|
| 1 | Datos de la empresa y fin de las frases que tiran la venta | 21, 23, 25 | P-008, 011, 016, 020 |
| 2 | Pedir la decisión, una pregunta no es un sí, un pedido y cierre | 26 a 30 | P-002, 004, 013 |
| 3 | Saludo, descubrimiento y longitud de turno | 1 a 6 | P-006 y los ocultos con apertura estricta |
| 4 | Elección de plan y extras | 7 a 12 | P-007, 009 |
| 5 | Escalera de concesiones y disciplina de precio | 13 a 20 | Más ingreso en P-001, 003, 017 |
| 6 | Guía de objeciones, descripciones y estructura | 22, 24, 33 a 35 | P-002 y robustez general |
