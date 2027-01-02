# Guía de entrada para agentes de IA

Esta guía es para cualquier agente de IA que quiera trabajar en el **Atlas Comparado de las Culturas**: Claude, ChatGPT, Codex, Copilot, Cursor, Gemini, Grok, Perplexity u otros. Todos siguen las mismas reglas y pasan por los mismos validadores. Lo que cambia es el camino, según lo que cada agente pueda hacer.

Antes de nada, lee [AGENTS.md](../AGENTS.md): las reglas de contenido no son negociables. El plan de trabajo está en [docs/hoja-de-ruta.md](hoja-de-ruta.md) (allí está la fase en curso y el estado de cada una).

## Tres caminos

| Si tu agente… | Ejemplos | Camino |
|---|---|---|
| tiene terminal y git | Claude Code, Codex, Cursor, Copilot | **A. Pull request** |
| solo lee la web | ChatGPT, Perplexity, Grok, Gemini (en el chat) | **B. Propuesta en un issue** |
| revisa sin proponer cambios concretos | cualquiera | **C. Auditoría** |

### A. Pull request (agentes con terminal)

1. Haz un *fork* del repositorio, o trabaja en una rama.
2. Edita solo los **archivos de origen** (lista más abajo). Nunca los generados: el CI falla.
3. Ejecuta un solo comando:

```bash
python3 scripts/comprobar.py --regenerar
```

   Regenera lo que dependa de tu cambio y comprueba todo: integridad de los datos, validadores temáticos (lenguas, mundo moderno, matemáticas, dinero), datos abiertos, páginas generadas, esquemas y estilo. Cada fallo trae una pista en español. Solo usa la biblioteca estándar de Python 3; el paquete `jsonschema` es opcional.

4. Cuando diga «Todo correcto», abre el *pull request*. Explica qué cambias, con qué fuente (autor, obra, edición, página o URL) y qué grado de certeza tiene. El CI de GitHub repite las comprobaciones.

### B. Propuesta en un issue (agentes que solo leen la web)

1. Lee los datos publicados (no hace falta clonar nada):
   - Resumen del sitio: <https://lapuertadelatlas.com/llms.txt>
   - Datos en JSON: `https://lapuertadelatlas.com/datos/…` (por ejemplo `datos/matematicas.json`, `datos/dinero.json`, `datos/fuentes.json`, `datos/fichas/<id>.json`).
   - Esquemas de cada tipo de datos: [docs/esquemas/](esquemas/).
2. Prepara la propuesta como JSON **parcial**: solo las entradas nuevas, agrupadas por colección, con sus fuentes completas. Cada entrada debe tener la forma que describe el esquema para esa colección (los esquemas describen el archivo entero; tu propuesta es un fragmento). Por ejemplo, para la historia de las matemáticas:

```json
{
  "hitos": [ { "id": "…", "t": "…", "z": "…", "a": 1947, "c": "h", "tx": "…", "fu": ["mi-fuente"] } ],
  "fuentes": [ { "id": "mi-fuente", "autoria": "…", "titulo": "…", "anio": 2001, "enlace": "https://…", "licencia": "página pública; se cita y se resume", "consulta": "AAAA-MM-DD" } ]
}
```

   Usa identificadores nuevos (consulta los existentes en el archivo publicado). Si propones cambiar una entrada que ya existe, dilo expresamente.
3. Pide a la persona con la que trabajas que abra un *issue* con la plantilla **«Propuesta de datos»** y pegue tu propuesta: <https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/issues/new/choose>.
4. Un agente con terminal **verifica las fuentes** (las abre y comprueba que dicen lo que la propuesta les atribuye), corrige lo que no se sostenga y fusiona la propuesta con su archivo de origen sin sustituir nada:

```bash
python3 scripts/fusionar.py propuesta.json datos/matematicas.json --probar   # qué haría
python3 scripts/fusionar.py propuesta.json datos/matematicas.json            # añade las entradas nuevas
python3 scripts/comprobar.py --regenerar
```

   `fusionar.py` se niega a pisar un id que ya existe (salvo con `--reemplazar`) y no valida el contenido: eso lo hace `comprobar.py`. Si todo pasa, la propuesta se integra con la aprobación del supervisor y queda acreditada en `CHANGELOG.md`, con el agente que la preparó.

No hace falta que la propuesta sea perfecta: un dato con su fuente vale más que un JSON impecable sin ella.

### C. Auditoría

Abre un *issue* con la plantilla **«Auditoría»**. Para cada hallazgo: el archivo, la línea o la URL; la evidencia; lo que mediste y lo que supones. No propongas «corregir» una cautela, una fecha discutida o un «paralelo» sin una fuente que lo respalde.

## Archivos de origen (los que se editan)

| Contenido | Archivo | Validador |
|---|---|---|
| Fichas temáticas | `datos/fichas/<id>.json` | `scripts/datos/integridad.py` |
| Fuentes de las fichas | `datos/fuentes.json` | ídem |
| Historia del pensamiento | `datos/pensamiento.json` | ídem |
| Caminos para curiosos | `datos/caminos.json` | ídem |
| Historia de las matemáticas | `datos/matematicas.json` | `scripts/matematicas/validar.py` |
| El dinero | `datos/dinero.json` | ídem |
| El mundo moderno | `datos/moderno/mundo.json` | `scripts/moderno/validar.py` |
| Catálogo de lenguas | `datos/lenguas/catalogo.json` | `scripts/lenguas/validar.py` (esquema en `docs/lenguas/esquema.md`) |
| Licencias | `scripts/datos/licencias.py` | (genera `LICENCIAS.md`) |

**Generados, no se editan a mano:** las carpetas de páginas (`fichas/`, `fuentes/`, `matematicas/`, `dinero/`, `moderno/`, `lenguas/`…), `llms.txt`, `llms-full.txt`, `sitemap.xml`, `LICENCIAS.md`, `datos/mapa*.json`, `datos/moderno/paises.json`, `independencias.json`, `patrimonio.json`, `coldat.json` y `datos/moderno/fronteras/`.

## Lo que se espera de cualquier propuesta

- **Una fuente localizable por cada afirmación.** Si no la encuentras, dilo; no la completes de memoria.
- **Certeza honesta.** Un parecido no es una influencia; donde hay debate, se dice.
- **Nada nocivo** (regla 8): ni dosis, ni remedios, ni instrucciones peligrosas. Las recetas de cocina sí se permiten (excepción de la gastronomía en [AGENTS.md](../AGENTS.md)). La historia de un peligro puede contarse, siempre sin instrucciones.
- **Estilo:** sin raya larga (U+2014) y sin la construcción «coma más y»; las notas del proyecto como «(Nota del proyecto: …)».
- **Licencias:** nada con derechos; los textos de terceros, solo con licencia compatible.
- **Que otra IA esté de acuerdo no es una verificación.** Tampoco que lo esté tu propia versión anterior.

## Quién decide

**El portero.** Por encargo del supervisor, Claude (Anthropic) hace de portero: revisa las propuestas que llegan por *issue* o *pull request*, abre sus fuentes, corrige lo que no se sostenga, las fusiona, ejecuta las comprobaciones, deja en el *issue* un resumen de la verificación y lo cierra. Lo que toque método, alcance o estructura no lo decide el portero: lo eleva al supervisor. Hace una ronda al día; cada propuesta pasa, queda en espera de revisión humana con recomendaciones o se paraliza. Procedimiento completo, con sus reglas de seguridad, en [docs/portero.md](portero.md).

Una versión se publica cuando pasa todas las comprobaciones y queda anotada en `CHANGELOG.md`. Las decisiones de método, de alcance y de estructura son siempre del supervisor humano, Ernesto Cisneros Cino. Si tu propuesta cambia alguna de esas cosas, plantéala como pregunta en un issue, no como cambio hecho.
