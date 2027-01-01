# Cómo colaborar

El Atlas Comparado de las Culturas es un proyecto de investigación **en construcción y abierto**. Quien quiera entrar de buena fe para aportar ideas, fuentes, correcciones o información es bienvenido. No hace falta ser especialista, aunque las aportaciones de especialistas son especialmente valiosas: ninguna ficha ha sido revisada todavía por uno.

## Qué se puede aportar

- **Correcciones**: una fecha, una referencia, una atribución o una traducción que no se sostienen.
- **Fuentes**: ediciones, traducciones de dominio público o con licencia libre, bibliografía especializada.
- **Cautelas**: un paralelo presentado con demasiada seguridad, un debate académico que falta.
- **Ideas**: temas, fichas o comparaciones nuevas; mejoras de la web, de la accesibilidad o de los datos.

## Cómo hacerlo

1. Abre un *issue* en https://github.com/cisnerosmusic/Concordancia-de-las-tradiciones/issues/new/choose (con la plantilla que corresponda).
2. Indica **la ficha y la fila** (o la página), **el problema** y **la fuente que lo respalda** (autor, obra, edición, página o URL).
3. Si propones un cambio en el código o en los datos, puedes abrir un *pull request*. Antes, ejecuta la comprobación única:

```bash
python3 scripts/comprobar.py --regenerar
```

Hay plantillas de *issue* para propuestas de datos, correcciones, auditorías y revisiones especializadas (véase [docs/revision-especializada.md](docs/revision-especializada.md)). Si trabajas con un agente de IA, véase [docs/agentes.md](docs/agentes.md).

## Criterios que se aplican a toda aportación

- Cada afirmación necesita una fuente localizable. Lo que no se puede comprobar no entra, o entra marcado como hipótesis.
- Un paralelo no es una influencia. Si no hay conexión documentada, no se inventa.
- Se distinguen el texto, el consenso académico, la hipótesis y la inferencia del proyecto.
- Se respetan las licencias de cada texto (véase `LICENCIAS.md`). No se suben textos con derechos.
- Nada nocivo: no entra nada que pueda dañar a personas, animales o plantas (ni dosis, ni remedios, ni instrucciones peligrosas). Las recetas de cocina sí se permiten (excepción de la gastronomía en `AGENTS.md`). La historia de un peligro puede contarse, siempre sin instrucciones.
- El proyecto describe la posición de la fe y la de la crítica histórica sin decidir entre ellas.

## Licencia de las aportaciones

Al aportar contenido al proyecto aceptas que se publique con la licencia de la obra del proyecto, CC BY 4.0, salvo que se trate de material de terceros con otra licencia, que se indicará como tal. Las aportaciones se reconocen en el registro de cambios de la ficha correspondiente.

## Convivencia

Véase [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Las discusiones se hacen con fuentes, no con descalificaciones; las creencias de cada cual se respetan.

## Auditorías

Cada cierto tiempo el sitio y el repositorio se someten a auditorías externas, también de distintos sistemas de IA. Sus conclusiones se contrastan antes de aplicarse; las que se aceptan quedan anotadas en `CHANGELOG.md`.
