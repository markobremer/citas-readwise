# citas-readwise

Skill de [Claude Code](https://claude.com/claude-code) para agregar citas de Readwise a una nota de Obsidian.

Busca highlights pertinentes a la nota con el MCP de Readwise (búsqueda semántica, en inglés y español), selecciona priorizando evidencia, ejemplos y contrapesos, y los agrega como notas al pie `[^Apellido-Año]`: una lista de etiquetas antes del header de referencias y, debajo, la cita, el comentario propio del highlight y enlaces a la fuente original y a la nota de Readwise. El año de publicación y el enlace original los busca `scripts/fuente.py` (metadatos de la página, Snipd, Open Library), porque Readwise no los exporta.

## Requisitos

- Claude Code con el MCP de Readwise conectado.
- Una bóveda de Obsidian con los highlights exportados por el plugin oficial de Readwise en `5. recursos/readwise/`, con el encabezado `### id<ID>` antes de cada highlight.
- [Obsidian CLI](https://help.obsidian.md/cli) para detectar la nota activa y verificar enlaces (opcional).

## Instalación

Copia la carpeta en `<bóveda>/.claude/skills/citas-readwise/`. El script `scripts/anclar.py` calcula la ruta de la bóveda a partir de su propia ubicación, así que debe quedar en esa posición. Si tus highlights viven en otra carpeta, ajusta `READWISE` en el script.

## Uso

En una sesión de Claude Code dentro de la bóveda: `/citas-readwise` o "agrega citas de Readwise a esta nota".

`anclar.py` y `fuente.py` también se pueden usar solos:

```bash
python3 -I scripts/anclar.py <id_highlight> [...] [--dry-run]
python3 -I scripts/fuente.py '[{"autor": "…", "titulo": "…", "url": "…", "categoria": "books"}]'
```

## Licencia

MIT
