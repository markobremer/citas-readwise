# citas-readwise

Skill de [Claude Code](https://claude.com/claude-code) para agregar citas de Readwise a una nota de Obsidian.

Busca highlights pertinentes a la nota con el MCP de Readwise (búsqueda semántica, en inglés y español), selecciona priorizando evidencia, ejemplos y contrapesos, y los embebe al final de la nota por ID de bloque, en un callout plegado por fuente, con un titular breve y el comentario propio del highlight.

## Requisitos

- Claude Code con el MCP de Readwise conectado.
- Una bóveda de Obsidian con los highlights exportados por el plugin oficial de Readwise en `5. recursos/readwise/`, con el encabezado `### id<ID>` antes de cada highlight.
- [Obsidian CLI](https://help.obsidian.md/cli) para detectar la nota activa y verificar enlaces (opcional).

## Instalación

Copia la carpeta en `<bóveda>/.claude/skills/citas-readwise/`. El script `scripts/anclar.py` calcula la ruta de la bóveda a partir de su propia ubicación, así que debe quedar en esa posición. Si tus highlights viven en otra carpeta, ajusta `READWISE` en el script.

## Uso

En una sesión de Claude Code dentro de la bóveda: `/citas-readwise` o "agrega citas de Readwise a esta nota".

`anclar.py` también se puede usar solo:

```bash
python3 -I scripts/anclar.py <id_highlight> [...] [--dry-run]
```

## Licencia

MIT
