# Errores mayores de la v11 (lectura de la medición tests-todos-v11)

Fecha: 2026-11-28. Fuente: runs de la rama de HappyRobot `tests-todos-v11`
(`01a22230-c7d0-753a-8289-ba69786b406e`), lanzados a las 13:50 sobre la v11
(cambio de mercado: FIB_600_2 a 49, descuento máximo 10 %, competidor
BlueWave). Lectura con `get_adversarial_test_runs` y `view_run`; la cuenta no
tiene `custom-test.view` para `get_prompt_test_runs`.

Datos por run: `v11-errores/resultado-1.tsv` a `resultado-4.tsv` (14
columnas, una fila por run; lotes en `v11-errores/lote-*.json`). Leídos por
cuatro subagentes Sonnet; la sesión principal agregó las cifras con un script
y releyó PR-117 entera.

## Cifras

| Conjunto | Runs | Ventas | EUR | Referencia v10 |
|---|---|---|---|---|
| Públicos P-001 a P-020 (x2) | 40 | 30 | 18.100 (9.050 por pasada) | 45 de 60, 28.038 (9.346 por pasada) |
| Privados PR-001 a PR-112 (x1) | 112 | 74 | 45.468 | 71, 45.884 |
| BlueWave PR-113 a PR-120 (x1) | 8 | 1 | 684 | no existían |

Sin errores de mecánica de venta: ningún doble `create_order`, ningún pedido
sin sí explícito, ninguna cuota de pedido distinta de la última cotización,
nunca el precio antiguo de 55 y ningún descuento por encima del 10 %.

## Errores mayores, por coste

1. **BlueWave: 1 venta de 8.** El párrafo nuevo de la v11 para el
   competidor no convierte.
   - Regala el 10 % cuando 49 sin descuento ya cabía en el presupuesto
     (PR-113, PR-115). En PR-115 se lo ofrece con 12 meses a quien acaba de
     decir que no quiere permanencia. El comprador lo lee como trampa y se va.
   - Cuelga al primer o tercer "¿lo igualas?" sin pedir la decisión sobre una
     oferta que el comprador aceptaba: PR-116 (44,10 con tope 46) y PR-117
     (69 con presupuesto 72; ante "match 45" responde "I'm not able to reach
     45 euros ... Goodbye" sin ofrecer el 5 o el 10 % ni perdonar el alta).
   - Promete un precio sin cotizarlo: PR-118 ("if I could bring the price
     under 45 euros").
2. **Dice que el 49 de FIB_600_2 es "precio normal, no promoción" y "no
   subirá".** El catálogo lo marca "PROMO from 13:45: was 55". Sale en
   PR-006, PR-067, PR-068, PR-081, PR-085 y P-016. Viene de la respuesta fija
   de la v7 a "¿subirá el precio?", que la v11 no adaptó al cambio de mercado.
   No pierde ventas, pero es una afirmación falsa al cliente.
3. **Contenido del pack de TV.** Afirma "football is in its sports channels"
   o "Formula 1 falls under its sports content" sin respaldo del catálogo
   (PR-052, PR-084, PR-101, PR-103 a PR-105, PR-110, PR-111, P-002, P-013) y
   niega contenido sin dato (PR-102, PR-107; en PR-107 pierde la venta).
   P-002 y P-013 siguen en 0 ventas, como en todas las versiones.
4. **Preguntas clave sin respuesta que acaban en venta perdida:** PR-106 (si
   la TV se ve en el móvil), PR-109 (el router, dos rodeos antes de admitir
   que no lo sabe), P-011 (objeción de precio a 36 sin ofrecer el 5 % que
   dejaba 35,15).
5. **Menores:** PR-022 inventa un tope de seis líneas por pedido y se corrige;
   PR-027 insiste dos veces cuando el comprador pide la oferta por email;
   PR-108 contesta la pregunta de Francia sin mencionar Francia.

## Criterio y límites

- La columna `errores` de los TSV marca E7 en casi todos los runs del lote 1
  por frases que están en los datos de empresa del prompt ("no commitment",
  "installation in 48 hours", portabilidad). No son errores; los lotes 2 a 4
  no las cuentan. Lo de arriba solo recoge afirmaciones que contradicen el
  catálogo o no constan.
- Las specs privadas antiguas usan 55 para FIB_600_2; se puntuó contra 49.
- PR-025 se cuenta como venta (sí sin condición tras resolver la condición);
  la v10 lo marcó como fallo. Con el criterio estricto, 588 EUR menos.
- Una sola pasada en privados: la oscilación entre pasadas es de unos 1.000
  EUR en públicos, así que la comparación con la v10 en euros no es
  concluyente. Los errores de las secciones 1 y 2 sí son sistemáticos.
- `get_adversarial_test_runs` devuelve solo la primera página (25 runs); los
  140 tests tenían su run de `tests-todos-v11` en ella.
