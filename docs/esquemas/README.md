# Esquemas JSON de los datos

Para agentes y colaboradores que quieran proponer datos nuevos sin clonar el repositorio: cada esquema describe la forma de un tipo de datos (JSON Schema, versión 2020-12). Los validadores del proyecto siguen siendo la autoridad: comprueban además que las fuentes existan y se usen, que los enlaces lleven a algo real y las reglas de estilo.

| Esquema | Datos | Validador |
|---|---|---|
| [ficha.schema.json](ficha.schema.json) | `datos/fichas/<id>.json` | `scripts/datos/integridad.py` |
| [tema-transversal.schema.json](tema-transversal.schema.json) | `datos/matematicas.json`, `datos/dinero.json` | `scripts/matematicas/validar.py` |
| [moderno.schema.json](moderno.schema.json) | `datos/moderno/mundo.json` | `scripts/moderno/validar.py` |

El catálogo de lenguas tiene su propio esquema explicado en [docs/lenguas/esquema.md](../lenguas/esquema.md).

`scripts/comprobar.py` verifica que estos esquemas sigan describiendo los datos reales (si está instalado el paquete opcional `jsonschema`). Quien cambie la forma de unos datos actualiza su esquema en el mismo cambio.
