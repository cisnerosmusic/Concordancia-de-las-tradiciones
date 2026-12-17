# Lenguas del mundo a través del tiempo · Esquema de datos (fase 1)

Esquema de la serie 0.8, entregado en la v0.8.0. Fuente de verdad: `datos/lenguas/catalogo.json`, que se edita a mano; los valores admitidos están en `datos/lenguas/vocabulario.json`. El validador es `scripts/lenguas/validar.py`. Lo ejecuta también `scripts/datos/integridad.py`, de modo que la integración continua falla si el catálogo tiene un error.

## Principios

- **Cada afirmación es un registro propio.** Una lengua puede tener muchos usos en muchos lugares; una tradición puede recibir varias lenguas en una sola localidad. Los enlaces inversos (de la tradición a sus lenguas, de la lengua a sus usos) se generan a partir de una única relación; no se escriben dos veces.
- **Ningún hecho sin fuente.** Usos, relaciones, testimonios, lugares y clasificaciones exigen al menos una fuente.
- **Lo que no se sabe se declara.** Un dato que falta nunca se convierte en cero ni en la fecha actual: se escribe `{"desconocido": "motivo"}`; el motivo es obligatorio.
- **Clase de evidencia y grado de certeza son cosas distintas.** Un manuscrito puede respaldar una afirmación discutida. Una grabación acredita una ejecución situada: su antigüedad tradicional exige argumentos aparte.
- **Una coordenada es una localización de referencia, nunca un territorio.** Las áreas solo se usan con evidencia territorial. Los lugares sensibles se generalizan o se suprimen.
- **Una escritura no es una lengua.** Cada sistema de escritura es un registro propio, que puede servir a varias lenguas (el cuneiforme sirvió al sumerio, al acadio y al hitita); una misma lengua puede escribirse con varios. El uso escrito de una lengua se indica en el uso o en el testimonio, con su escritura.
- **Parentesco no es contacto.** La genealogía va en el campo `padre` de cada lengua. El contacto, el préstamo, la traducción, la transmisión oral, el uso ritual, la sustitución y la semejanza tipológica van como relaciones aparte, cada una con su justificación.

## Registros

Todos llevan un `id` local estable (minúsculas, cifras y guiones, de 2 a 49 caracteres) y pueden llevar una `nota`.

| Registro | Campos obligatorios | Opcionales |
|---|---|---|
| `fuentes` | `autoria`, `titulo`, `anio` (o desconocido), `licencia`, `consulta` (fecha de consulta) | `edicion`, `localizador`, `enlace`, `revision` |
| `geometrias` | `tipo` (`punto`, `area` o `ninguna`); para punto y área: `coords`, `precision`, `fuentes` | `intervalo`, `condiciones` |
| `escrituras` | `nombre`, `tipo` (logográfica, silabario, abyad, abugida, alfabeto, mixta o no descifrada), `intervalo`, `fuentes` | `deriva_de` (otra escritura), `area_mapa` (su área en el mapa de lenguas, de `datos/lenguas/escrituras-mapa.json`), `lenguas` (lenguas del catálogo que anota), `enlaces` |
| `lenguas` | `nombre`, `modalidad`, `nivel`, `clasificacion` (`fuentes` y `version`); `padre` para ramas, lenguas y variedades | `alias`, `endonimo`, `externos` (`glottolog`, `iso639_3`), `estados`, `enlaces`, `pendiente_atlas` (culturas que el atlas aún no muestra; lista de textos) |
| `usos` | `lengua`, `comunidad`, `funcion`, `lugar`, `intervalo`, `evidencia`, `certeza`, `fuentes` | `escritura`, `tradicion`, `obra`, `pueblo`, `enlaces` (enlaces al atlas: `ficha:…`, `obra:…`, `fuente:…`) |
| `relaciones` | `tipo`, `origen`, `destino`, `justificacion`, `certeza`, `intervalo`, `fuentes` | `alcance`, `alternativas` |
| `testimonios` | `descripcion`, `fecha`, `lugar`, `soporte`, `lengua`, `acceso`, `fuentes` | `escritura`, `localizador` (pasaje o minuto) |

Las fuentes pueden ser propias del catálogo o del catálogo general del atlas, con el prefijo `atlas:` (por ejemplo, `atlas:johnson`).

### Conexiones con el atlas

El capítulo de lenguas es un prisma nuevo sobre lo que el atlas ya muestra: cada registro puede enlazar con ello. `tradicion`, `obra` y `pueblo` (en los usos) y la lista `enlaces` (en lenguas, usos y escrituras) admiten `ficha:…`, `obra:…` (Biblioteca), `fuente:…`, `mapa:…` (un pueblo, reino, acontecimiento o ruta de «El mundo en el tiempo»), `moderno:…` (un elemento de «El mundo moderno», desde la 0.9.0), `escuela:…` (Historia del pensamiento) y `camino:…`. El validador comprueba que cada destino existe.

### Estados de una lengua

La lista `estados` cuenta la vida de una lengua en orden, sin solapes, con fuente para cada tramo: `viva`, `solo_ritual` (ya nadie la habla en casa; se conserva en el culto), `culta` (sin hablantes nativos, pero viva como lengua escrita de cultura), `extinta`, `revitalizada`. Es la base de la zona «Lenguas de lo sagrado» del capítulo: las lenguas que sirvieron a las religiones, quedaron después solo para el rito y a veces desaparecieron o pasaron a ser lenguas muertas.

### Intervalos

`{"desde": -500, "hasta": 300, "aprox": true}`. Los años negativos son antes de Cristo, como en el mapa; `"hasta": "hoy"` indica un uso vigente.

### Genealogía

El `padre` de una rama, una lengua o una protolengua es una familia, una rama o una protolengua; el de una variedad, una lengua o una variedad. Las familias, las lenguas aisladas y las lenguas sin clasificar no tienen padre. Hay varios árboles independientes, sin raíz universal; la profundidad del árbol no mide antigüedad.

## Errores que detecta el validador

| Código | Qué detecta |
|---|---|
| `E-ESQUEMA` | Falta un campo obligatorio o tiene un tipo incorrecto |
| `E-VOCAB` | Un valor no está en el vocabulario controlado |
| `E-ID` | Identificador mal formado o repetido |
| `E-REF` | Referencia a algo que no existe (en el catálogo o en el atlas) |
| `E-CICLO` | Ciclo en la genealogía de las lenguas o en la derivación de las escrituras |
| `E-JERARQUIA` | Nivel incompatible con el de su padre |
| `E-INTERVALO` | Intervalo invertido o mal escrito |
| `E-FUENTE` | Un hecho sin fuente |
| `E-DESCONOCIDO` | Un valor desconocido sin su motivo |

`python3 scripts/lenguas/validar.py --pruebas` ejecuta dieciocho casos en `scripts/lenguas/pruebas/`. Usan datos ficticios, rotulados como tales y separados del catálogo. Comprueban, entre otras cosas, que una lengua admite dos funciones simultáneas (habla y culto), que puede pasar de viva a solo ritual y a extinta; también que se detectan las referencias rotas, los ciclos genealógicos, los intervalos invertidos y los hechos sin fuente.
