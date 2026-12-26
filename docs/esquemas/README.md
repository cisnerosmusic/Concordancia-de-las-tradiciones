# Esquemas JSON de los datos

Para agentes y colaboradores que quieran proponer datos nuevos sin clonar el repositorio: cada esquema describe la forma de un tipo de datos (JSON Schema, versión 2020-12). Los validadores del proyecto siguen siendo la autoridad: comprueban además que las fuentes existan y se usen, que los enlaces lleven a algo real y las reglas de estilo.

| Esquema | Datos | Validador |
|---|---|---|
| [ficha.schema.json](ficha.schema.json) | `datos/fichas/<id>.json` | `scripts/datos/integridad.py` |
| [tema-transversal.schema.json](tema-transversal.schema.json) | `datos/matematicas.json`, `datos/dinero.json` | `scripts/matematicas/validar.py` |
| [moderno.schema.json](moderno.schema.json) | `datos/moderno/mundo.json` | `scripts/moderno/validar.py` |
| [lenguas.schema.json](lenguas.schema.json) | `datos/lenguas/catalogo.json` | `scripts/lenguas/validar.py` |
| [curiosidad.schema.json](curiosidad.schema.json) | `datos/curiosidad/humor.json` (Fase V) | `scripts/curiosidad/validar.py` |

El método del catálogo de lenguas (qué significa cada campo y por qué) está explicado en [docs/lenguas/esquema.md](../lenguas/esquema.md).

Los esquemas describen el archivo completo. Una propuesta del camino B es un fragmento (solo las entradas nuevas, agrupadas por colección): cada entrada sigue la forma de su colección y se fusiona con `scripts/fusionar.py`. Véase [docs/agentes.md](../agentes.md).

`scripts/comprobar.py` verifica que estos esquemas sigan describiendo los datos reales (si está instalado el paquete opcional `jsonschema`). Quien cambie la forma de unos datos actualiza su esquema en el mismo cambio.
