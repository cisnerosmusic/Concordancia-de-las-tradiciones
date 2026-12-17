# El mundo moderno: esquema de datos

Archivo: `datos/moderno/mundo.json` (fuente de verdad, se edita a mano). Lo valida `scripts/moderno/validar.py`, que también corre dentro de `scripts/datos/integridad.py`.

## `capas`

Lista de `{id, nombre, color, descripcion}`. El orden es el de los botones del mapa y el de la página de consulta.

## `fuentes`

Lista de `{id, autoria, titulo, anio, enlace, licencia, consulta}` y, si hace falta, `edicion` y `localizador`. `anio` es un número o `{"desconocido": motivo}`. Toda fuente debe usarse en algún elemento.

## `eras`

Lista de `{desde, hasta, nombre}` con años enteros, contiguas: son las etapas que el mapa muestra bajo el año y en la franja de la línea del tiempo.

## `bandos`

Lista de conflictos con `{id, nombre, desde, hasta, colonias, nota, fuentes, lados}`. Cada lado es `{nombre, color, miembros}` y cada miembro `{pais, nombres, desde, hasta?, nota?}`: `nombres` son los nombres que usa el mapa de fronteras para ese país en los distintos años. Si `colonias` es verdadero, las colonias y dependencias de un miembro se colorean con su bando en tono claro. Cuando un país está en dos lados a la vez, gana el que va después en la lista (por eso los No Alineados van primero en la Guerra Fría) y el mapa lo dice con «también».

## `estados`

Estados desaparecidos desde 1760: `{id, nombre, desde, hasta, antes_de_1760?, lugar, mapa, sucesores, certeza, nota, fuentes}`. `mapa` son los nombres con que los dibujan los mapas de fronteras; `sucesores`, los códigos de la tabla de países que ocupan hoy su territorio. La tabla del mapa los muestra (con ⌛) en los años en que existieron; un clic en su territorio del mapa abre su ficha.

## `elementos`

| Campo | Obligatorio | Valores |
|---|---|---|
| `id` | sí | minúsculas, cifras y guiones; único |
| `capa` | sí | id de una capa |
| `tipo` | sí | `evento` (un hecho puntual), `periodo`, `zona` (territorio con contorno) o `ruta` (recorrido) |
| `nombre`, `nota` | sí | texto; sin raya larga y sin «, y» |
| `desde` | sí | `AAAA`, `AAAA-MM` o `AAAA-MM-DD` |
| `hasta` | en periodos, zonas y rutas | igual que `desde`; `2026` significa «hasta hoy» |
| `lugar` | en eventos y periodos | `[lon, lat]` |
| `contorno` | en zonas | lista de `[lon, lat]` (al menos tres) |
| `puntos` | en rutas | lista de `[lon, lat, nombre]` (al menos dos) |
| `certeza` | sí | `h` documentado, `d` discutido, `i` inferido, `t` tradición |
| `fuentes` | sí | ids de `fuentes` |
| `enlaces` | no | `lengua:<id>`, `mapa:<id>` o `ficha:<id>`; el validador comprueba que el destino existe |

## Cómo se muestra

- En el mapa, un hecho puntual se marca el año en que ocurre y queda atenuado cinco años más; los periodos, territorios y recorridos se dibujan mientras duran. Un territorio que termina un año en que empieza otro se deja de dibujar ese año.
- Enlace profundo: `#moderno?a=AÑO&c=capa1,capa2&s=id`.
- `scripts/web/generar.py` crea `moderno/` (todas las capas, cada elemento con su ancla) y añade los elementos al buscador, a `llms.txt` y a `llms-full.txt`. Las páginas de las lenguas enlazadas muestran «En el mundo moderno».

## Fronteras políticas (desde la 0.9.4)

`datos/moderno/fronteras/` guarda un archivo por año (1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000 y 2010) y `indice.json`. Cada entidad es `[nombre, potencia de la que depende, precisión de la frontera (1 aproximada, 2 bastante precisa, 3 fijada por el derecho internacional), trazado SVG ya proyectado]`. Derivan de historical-basemaps (André Ourednik, GPL-3.0) y siguen bajo GPL-3.0 (véase `LICENCIA.txt` en la carpeta). No se editan a mano: se regeneran con `python3 scripts/moderno/fronteras.py RUTA/historical-basemaps`, que registra el commit de origen. El mapa muestra, para cada año, el mapa disponible más cercano por detrás (antes de 1783, el de 1783); el color sale de la potencia, de modo que una colonia comparte tono con su metrópoli; la línea discontinua marca las fronteras aproximadas.

## Independencias (desde la 0.9.6)

`datos/moderno/independencias.json` se genera con `python3 scripts/moderno/independencias.py RUTA/factbook.json` desde la copia abierta del World Factbook de la CIA (https://github.com/factbook/factbook.json). Toma del campo «Independence» la primera fecha desde 1760 y su aclaración; si dice de qué potencia se separa el país, el elemento se llama «Independencia de…» y lleva `metropoli` (clave del color del imperio); si no, «Fecha nacional de…». El lugar es la capital actual. Cada nota cita el texto original del Factbook. El mapa, la página de consulta y el validador lo suman a los `elementos` de `mundo.json`, en la capa `indp`.

## Países (desde la 0.9.7)

`datos/moderno/paises.json` se genera con `python3 scripts/moderno/paises.py RUTA/factbook.json` (después de `independencias.py`). Cada país: `id` (código del Factbook), `nombre` (en español), `en` (nombre corto en inglés), `iso2` (del dominio de internet, para la bandera), `mapa` (nombres con que lo dibujan los mapas de fronteras), `capital`, `lugar`, `idiomas`, `religiones`, `poblacion`, `bandera`, `historia` (en inglés, del Factbook) e `independencia` (`id` del hito, `desde`, `nombre`, `propia`: verdadero si es una independencia de otra potencia). La tabla del mapa muestra, con la casilla marcada, los países sin independencia propia posterior al año elegido.
