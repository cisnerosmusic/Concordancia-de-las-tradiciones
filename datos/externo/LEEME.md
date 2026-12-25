# Capas externas del mapa «El mundo en el tiempo»

Datos de terceros que dibuja el mapa general (`/mapa/`). No se editan a mano: cada archivo dice su fuente, su licencia y la fecha de descarga; se rehace con los scripts de `scripts/mapa/`. El generador (`scripts/web/mapa.py`) los copia en `mapa/d/` con el formato de la página. Lo que es del atlas (hitos, rutas, territorios, capítulos, mundo moderno) no está aquí: se toma de `datos/` en cada versión.

| Archivo | Qué es | Fuente y licencia | Cómo se rehace |
|---|---|---|---|
| `paises-natural-earth.json` | Fronteras actuales | Natural Earth, Admin 0 1:110m, dominio público | `importar_cartografia.py` |
| `cliopatria/` | 42 cortes de fronteras de 3400 a. C. a 2024 | Cliopatria alineado v1.2 (Bennett, Mutch et al. 2025; UC Merced 2026), CC BY 4.0 | `importar_cartografia.py` |
| `glottography.json`, `contacto.json` | Áreas de familias de lenguas y lenguas al contacto europeo | Glottography (Ranacher et al. 2025), derivado de Asher y Moseley (2007), CC BY 4.0 | `importar_cartografia.py` |
| `iecor.json` | Muestras históricas de lenguas indoeuropeas | IE-CoR 1.2 (Anderson et al. 2025), CC BY 4.0 | `importar_cartografia.py` |
| `pleiades.json` | Lugares del mundo antiguo | Pleiades (AWMC e ISAW), CC BY 3.0 | `importar_cartografia.py` |
| `radiocarbono.json` | Dataciones agregadas en celdas de 2 grados | PEOPLE 3000, p3k14c (Bird et al. 2022) | `importar_cartografia.py` |
| `centros.json`, `rutas-comercio.json` | Centros del conocimiento y redes de comercio esquemáticas | Selección de la propuesta del autor, con fuente en cada elemento | `importar_cartografia.py` |
| `dplace.json` | Atlas Etnográfico (1.291 sociedades), cazadores-recolectores de Binford (339), muestra intercultural estándar (186) y pueblos del oeste de Norteamérica (172) | D-PLACE (Kirby et al. 2016), repositorio dplace-data 2.2, CC BY 4.0 (las versiones CLDF posteriores son CC BY-NC 4.0 y no se usan) | `externo_descargas.py dplace` |
| `noaa-desastres.json` | Terremotos significativos (desde 2150 a. C.), erupciones volcánicas significativas (desde 4360 a. C.) y tsunamis históricos (desde 2000 a. C.) | NOAA, NCEI/WDS, dominio público | `externo_descargas.py noaa` |
| `cables-osm.json` | Cables submarinos de telecomunicaciones | OpenStreetMap, ODbL 1.0 (cartografía desigual; TeleGeography no cede sus datos con licencia abierta) | `externo_descargas.py cables` |
| `chronas.json` | Unas 2.500 provincias con gobernante, cultura y religión cada 50 años, de 2000 a. C. a 2000 | Chronas (chronas.org), datos CC BY-SA 4.0 derivados de Wikipedia | `externo_descargas.py chronas` |
| `acnur.json` | Refugiados y solicitantes de asilo por origen y destino, 1990–2024 | ACNUR, Refugee Data Finder, CC BY 4.0 | `externo_descargas.py acnur` |
| `banco-mundial.json` | Población nacida en otro país y comercio en % del PIB | Banco Mundial, WDI, CC BY 4.0 | `externo_descargas.py bancomundial` |
| `comercio.json` | Exportaciones de bienes entre 30 grandes economías (2000, 2010, 2023) | UN Comtrade, consulta pública, con cita | `externo_descargas.py comercio` |
| `rutas-maritimas.json` | Rutas marítimas actuales | Benden (2022), Zenodo 10.5281/zenodo.6361763, CC BY 4.0 | `externo_descargas.py maritimas` |

`importar_cartografia.py` lee la propuesta «Cartografía comparada de la humanidad» (v2.1, 25 de diciembre de 2026), que el autor preparó con esas fuentes. Tras cualquier descarga, `externo_descargas.py coordenadas` añade a los flujos la capital de referencia de cada país.

La cobertura de estas fuentes no es igual en todo el mundo (Pleiades se centra en el Mediterráneo antiguo; el radiocarbono, en las regiones más excavadas). El mapa no la corrige: la muestra y la explica.
