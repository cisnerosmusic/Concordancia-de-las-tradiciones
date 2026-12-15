# Lenguas del mundo a través del tiempo · Fase 0: inventario e integración

Informe de relevo de la fase 0 del plan «Atlas 0.8.xxx · Lenguas» (documento de Ernesto Cisneros Cino, 15 de diciembre de 2026).

- **Revisión de partida:** v0.7.11, commit `65c5902264`.
- **Revisión entregada:** v0.7.12.
- **Alcance cubierto:** inventario del repositorio, entidades reales de los dos pilotos, puntos de integración en el código, medición de carga, pruebas iniciales y decisiones pendientes. No se ha creado ningún dato de lenguas.

## 1. Inventario

| Elemento | Cantidad (v0.7.12) | Fuente de verdad | Generado por |
|---|---|---|---|
| Fichas temáticas | 59 | `datos/fichas/*.json` | (se editan a mano) |
| Fuentes | 245 | catálogo en `index.html` | `scripts/datos/exportar.py` → `datos/fuentes.*` |
| Escuelas de pensamiento | 104 | `datos/pensamiento.json` | (se edita a mano) |
| Obras de la Biblioteca | 106 | `biblioteca/*/` e índice `biblioteca/rv/indice.json` | (se editan a mano) |
| Libros del lector | 194 | `biblioteca/rv/indice.json` (`libros`) | (se edita a mano) |
| Caminos | 16 | `datos/caminos.json` | `scripts/web/generar.py` → `caminos/` |
| Temas transversales | 3 | `index.html` | `exportar.py` → `datos/temas.json` |
| Mapa: zonas, acontecimientos y rutas | 294, 332 y 88 | `scripts/mapa/datos.py` y `zonas.py` | → `datos/mapa.json` |
| Mapa: historias, temas y fases del clima | 8, 12 y 17 | `scripts/mapa/datos.py` | → `datos/mapa.json` |
| Mapa: capas de escritura y religiones | 39 | `scripts/mapa/datos.py` y `zonas.py` | → `datos/mapa-capas.json` |
| Lectura palabra por palabra | 72 versículos | `scripts/interlineal/` | → `datos/interlineal.json` |

El catálogo de fuentes, las fichas y la Biblioteca no tienen hoy ningún campo de lengua estructurado. La lengua aparece como texto libre: `lg` en las fuentes y en las escuelas, la edición en el índice de la Biblioteca.

## 2. Entidades reales de los pilotos

### Piloto A · De África occidental al Caribe

| Dónde | Entidad | Estado |
|---|---|---|
| Biblioteca | `yor`: Samuel Johnson, *The History of the Yorubas* (escrita hacia 1897, publicada en 1921), en selección y traducida por el proyecto. Está en el estante «África occidental». | Existe |
| Fuentes | `johnson` (Johnson), `ellis` (A. B. Ellis, *The Yoruba-speaking Peoples of the Slave Coast*), `ifa` (corpus de Ifá), `yor` (tradición oral de Ife) | Existen |
| Fichas | `orunmila`, `adivinacion` | Existen |
| Tema transversal | «Los orishas cruzan el Atlántico» (`#orishas`); en `datos/temas.json`: `orishas_hitos` (13), `orishas_tradiciones` (12), `orishas_patakies`, `orishas_santos` | Existe |
| Mapa | acontecimientos `ifh`, `oyo_`, `cab`, `male` y `abo`; ruta `tra1` (golfo de Benín a Cuba); zonas `oyo` y `beni`; tema `ori` | Existen |
| Changó | No tiene ficha propia; aparece en las tablas del tema transversal | **Hueco** |
| Lengua de la práctica (lucumí) | El atlas la nombra («lucumí en Cuba, nagô en Brasil») pero no tiene ninguna fuente lingüística especializada | **Hueco** |
| Audio | Ninguno | Fuera del alcance inicial (ver § 6) |

Cuando se busque una fuente lingüística sobre el lucumí, hay que comprobar autoría, edición y licencia antes de citarla. Una candidata es *Anagó. Vocabulario lucumí*, de Lydia Cabrera (1957), por verificar. Es una obra con derechos: se puede citar y resumir, no reproducir.

### Piloto B · ¿En qué lengua leemos a Enoc?

| Dónde | Entidad | Estado |
|---|---|---|
| Biblioteca | `en1`: 1 Enoc completo, traducción del proyecto desde R. H. Charles (1917) | Existe |
| Biblioteca | `gez`: texto geʽez según A. Dillmann (1851), transcripción de M. Jerabek. **Solo uso no comercial.** | Existe |
| Lectura palabra por palabra | 3 versículos en geʽez | Existe |
| Fichas y fuentes | ficha `enoc`, fuente `enoc` | Existen |
| Mapa | acontecimiento `qum` (Qumrán, donde aparecieron los fragmentos arameos), zonas `aks` (Aksum) y `eti` (Etiopía salomónica), capa `gez` (escritura etiópica) | Existen |
| Griego | El Códice de Panópolis (Akhmim) se publicó en el tomo III de la Septuaginta de Swete. Hay que comprobar si la transcripción First1KGreek que usa `biblioteca/lxx/` incluye ese apéndice: si lo incluye, es CC BY-SA 4.0. | **Por comprobar** |
| Arameo | Los fragmentos de Qumrán (4Q201–212) se editaron en Milik (1976), con derechos: se citan y se resumen, no se reproducen. | **Hueco** (solo cita) |

## 3. Puntos de integración en el código

- **Motor del mapa** (`index.html`):
  - `act(y)` decide qué se ve en cada año; `setYear(y)` dibuja.
  - `panel(A)` escribe el panel; las capas añaden sus avisos al principio (`clima`, `silencio`, `capa`, `tema`).
  - `linkState()` y `applyLink()` leen y escriben los enlaces `#mundo?a=…`. Parámetros vigentes: `a`, `m`, `v`, `s`, `c`, `hc`, `ht`, `d`, `sil`, `k`, `cap`, `t`, `tr`, `int`. Un modo de lenguas debe añadir parámetros nuevos sin cambiar estos.
  - `capaCarga()` es el modelo de capa que se descarga solo al pedirla. Las lenguas deberían seguirlo, con su propio archivo.
- **Carga versionada:** `fetchV()` añade la versión del sitio a cada petición de datos.
- **Biblioteca:** el lector abre `#lib-CÓDIGO-capítulo`; las obras se describen en `biblioteca/rv/indice.json` (`obras`, con introducción `introL` de ocho campos).
- **Páginas generadas:** `scripts/web/generar.py`. La función `enlace()` define los tipos de enlace de los caminos (`ficha`, `fuente`, `lib`, `mapa`…); una página `/lenguas/` y un tipo de enlace `lengua` irían aquí.
- **Integridad:** `scripts/datos/integridad.py` comprueba las referencias entre fichas, fuentes, escuelas y libros. Los datos de lenguas necesitan un validador propio (fase 1).
- **Licencias:** `scripts/datos/licencias.py` registra cada carpeta y cada archivo de datos. Todo archivo nuevo de lenguas debe declararse allí, o el CI falla.

## 4. Carga inicial (medida en v0.7.12)

| Recurso | Tamaño | Cuándo se descarga |
|---|---|---|
| `index.html` | 444 KB (156 KB comprimido) | al abrir |
| `datos/interlineal-indice.json`, `datos/pensamiento.json`, una ficha | 7, 69 y unos 16 KB | al abrir |
| `datos/mapa-base.json` y `datos/mapa.json` | 544 y 679 KB | al acercarse al mapa |
| `datos/mapa-capas.json` | 178 KB | al activar una capa |
| `buscador.json` | 730 KB | solo en `/buscar/` |

`datos/mapa.json` creció en la serie 0.7, de unos 530 a 679 KB. Los datos de lenguas no deben sumarse a este archivo, sino ir en archivos propios que se descarguen al pedirlos.

## 5. Pruebas iniciales

- Las tres comprobaciones del proyecto: `integridad.py`, `exportar.py --comprobar` y `generar.py --comprobar`.
- `scripts/pruebas/mapa.py`, prueba de humo del mapa en un navegador (15 comprobaciones; necesita Playwright y el sitio servido en local).
- La regeneración del mapa es reproducible: con las mismas entradas, `zonas.py`, `datos.py`, `base.py`, `costas.py`, `silencios.py` y `clima.py` dan archivos idénticos byte a byte (comprobado en la 0.7.12). Los scripts ya no tienen rutas fijas: los datos externos se buscan en `ATLAS_EXT` y los intermedios van a `ATLAS_TMP`.

## 6. Decisiones propuestas para la 0.8 (pendientes de confirmación)

1. **Publicación controlada.** La 0.8 se construye en una sección `/lenguas/` sin enlazar desde la portada, con `noindex`, hasta que la dirección del proyecto la apruebe. Así se revisa en el sitio real sin publicarla.
2. **Solo texto al principio.** El audio, con sus permisos pieza por pieza, queda para una fase posterior. No se generan voces ni pronunciaciones reconstruidas.
3. **Numeración:** 0.8.0, 0.8.1… según la convención vigente, en lugar de 0.8.001.
4. **Fuente de verdad:** `datos/lenguas/`, editada a mano, con un validador `scripts/lenguas/validar.py` que entre en las comprobaciones.
5. **Licencias de bases externas:** Glottolog, WALS, Grambank y D-PLACE son CC BY 4.0. PHOIBLE es CC BY-SA, así que lo derivado de ella se registra por separado.

## 7. Próxima tarea

Fase 1 (0.8.0): esquema de datos, vocabularios controlados, procedencia y validador, con datos de prueba separados del catálogo. Condición de cierre: una lengua admite dos funciones simultáneas, y la prueba detecta referencias rotas, ciclos genealógicos, intervalos invertidos y hechos sin fuente.
