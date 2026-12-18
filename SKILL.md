---
name: citas-readwise
description: Use when Marko pide agregar citas, highlights o referencias de Readwise a una nota de la bóveda ("agrega citas", "busca citas pertinentes", "citas de Readwise para esta nota", "/citas-readwise"). Busca por contenido semántico con el MCP de Readwise y agrega cada cita como nota al pie `[^Apellido-Año]`, con su comentario, el año de publicación y un enlace a la fuente original.
---

# Citas de Readwise para una nota

Encuentra highlights de Readwise pertinentes a una nota y los agrega al final como notas al pie: una lista de etiquetas `[^Apellido-Año]` antes del header de referencias y, debajo, una definición por cita con el texto, el comentario de Marko si existe y enlaces a la fuente original y a la nota de Readwise.

**Insumos:** el contenido actual de la nota objetivo y, si lo hay, el mensaje que Marko agregue al invocar la skill (foco, ángulo, exclusiones, cantidad). El mensaje de Marko manda sobre lo que se infiere de la nota.

## 1. Fijar la nota objetivo

- Si Marko nombra una nota, usar esa. Si no, usar la **nota activa** en Obsidian:
  `obsidian vault=Obsidian eval code="app.workspace.getActiveFile()?.path"`
- Si la nota activa no coincide con la nota de la que se venía hablando en la conversación, **preguntar cuál es** antes de seguir. Equivocarse de nota obliga a revertir cambios en dos lugares.
- Leer la nota completa, incluidas las citas que ya tenga embebidas (`![[…#^id]]`), para no repetirlas.

## 2. Precisar la búsqueda (preguntar si hace falta)

Extraer de la nota y del mensaje de Marko las **afirmaciones centrales** (2 a 6). Luego evaluar si hay ambigüedad real. Preguntar con `AskUserQuestion` (máximo 4 preguntas, con opción recomendada primero) solo sobre lo que cambie la búsqueda, por ejemplo:

- **Tipo de cita:** evidencia y datos duros, ejemplos concretos, framings o metáforas, contrapesos.
- **Alcance:** todas las ideas de la nota o una en particular.
- **Cantidad:** pocas y muy precisas (~5) o un repertorio amplio (~15-20).
- **Exclusiones:** fuentes, autores o periodos que no quiere.

Si la nota y el mensaje dejan todo claro, no preguntar y declarar en una línea la interpretación usada.

## 3. Buscar con el MCP de Readwise

Herramienta: `mcp__readwise__search_readwise_highlights` (cargar con ToolSearch si no está disponible). Cada llamada devuelve ~70 resultados con `id`, `highlight_plaintext`, `highlight_note`, `document_author` y `document_title`.

- Lanzar **en paralelo** varias consultas `vector_search_term`: una por afirmación central y otras orientadas a evidencia ("benchmark results", "cost decline per year", "concrete example of…"). Formularlas **en inglés y en español**, porque la mayoría de los highlights está en inglés.
- Usar `full_text_queries` para términos exactos (nombres propios, siglas, conceptos), con `field_name` `highlight_plaintext` o `highlight_note`.
- Los resultados son grandes y quedan guardados en un archivo. Procesarlos con `python3 -I` (`json.load` → `json.loads(d[0]["text"])`), unir por `id`, quitar duplicados y revisar el texto completo de los candidatos.
- **No acotar por autor ni por palabra clave antes de leer.** El error que motivó esta skill fue filtrar demasiado pronto y perder fuentes y evidencia concreta.
- Leer `highlight_note`: los comentarios de Marko suelen marcar el sentido del highlight o nombrar notas relacionadas. Si una nota suya menciona otra nota de la bóveda con un tema cercano, avisarle.

## 4. Seleccionar

Priorizar, en este orden:
1. Datos, cifras, resultados de estudios o benchmarks.
2. Ejemplos y casos concretos.
3. Mecanismos o explicaciones que sostienen las afirmaciones de la nota.
4. **Contrapesos** que la maticen o contradigan. Incluir al menos uno si existe, salvo que Marko diga lo contrario.

Descartar citas redundantes (misma idea, menos concreta) y las que solo mencionan el tema de pasada. Cubrir todas las afirmaciones centrales, no solo una.

## 5. Anclar los highlights y completar la fuente

```bash
python3 -I "<bóveda>/.claude/skills/citas-readwise/scripts/anclar.py" <id1> <id2> ...
```

Por cada ID, el script ubica la nota de `5. recursos/readwise/` con el encabezado `### id<ID>`, agrega `^xxxxxx` bajo la cita si no lo tiene (o reutiliza el existente) y devuelve `enlace`, `autor`, `titulo`, `block_id`, `comentario` (el comentario de Marko en cursiva bajo la cita; `""` si no hay), `cita` (el texto, en una línea; en podcasts solo el resumen, sin la transcripción), `url` y `categoria`. Los IDs que no están en la bóveda (Readwise sin sincronizar) se informan a Marko y se omiten. `--dry-run` muestra el resultado sin escribir.

Luego, **una vez por fuente** (no por cita), buscar el año de publicación y el enlace original:

```bash
python3 -I "<bóveda>/.claude/skills/citas-readwise/scripts/fuente.py" '[{"autor":…,"titulo":…,"url":…,"categoria":…}, …]'
```

Devuelve `anio`, `enlace` y `origen`. Busca en este orden: metadatos de la página original si hay `url` (`datePublished`, `article:published_time`, fecha del episodio en Snipd) y, para libros, Open Library (año de la primera edición y ficha de la obra como enlace).

Readwise no exporta el año de publicación: el campo `date` de las notas es otra fecha y no sirve. Completar lo que falte y revisar lo que se encontró:

- **Sin año**: completarlo con el conocimiento propio de Claude solo si hay confianza razonable; si no, buscar en la web (año y, si falta, enlace, p. ej. la versión pública de un artículo que llegó por correo).
- **Año dudoso**: Open Library a veces da el año de otra edición (p. ej. *The Hidden Spring*: 2022 en vez de 2021). Si Claude sabe con seguridad que es otro, usar el correcto.
- **Sin enlace**: libros sin ficha en Open Library → buscar la ficha por título y autor; artículos sin `url` → buscar el original en la web.
- Todo año o enlace que no salga de `fuente.py` se informa a Marko en el reporte final para que lo verifique.
- No usar `readwise.io/open/<id>` como enlace: solo funciona con la sesión de Marko iniciada.

## 6. Escribir en la nota

Formato (decisión de Marko, 2026-12-18): **sin callouts**. Cada cita es una nota al pie. Arriba del header de referencias va la lista de etiquetas; debajo, las definiciones.

```markdown
- [^Anthropic-2026]
- [^Seth-2021]
- [^Solms-2021a]
- [^Solms-2021b]

### Referencias

[^Anthropic-2026]: “As you read this sentence, … without our awareness.” — ==*Procesamiento consciente vs inconsciente.*== — [Fuente](https://www.anthropic.com/research/global-workspace) · [[anthropic.com - a global workspace in language models#^3f5985|Nota]]

[^Seth-2021]: “I don’t agree. In my view, consciousness has more to do with being alive …” — [Fuente](https://openlibrary.org/works/OL25224018W) · [[Seth, Anil - being you#^95e8f8|Nota]]
```

**Etiqueta** `[^Apellido-Año]`:
- Apellido del primer autor con mayúscula inicial y su forma original (`LeDoux`, `Lewis-Kraus`). Dos autores: `Greene-Murphy`. Tres o más: el primero. Organización como autor: su nombre (`Anthropic`).
- En artículos de revistas o diarios, el autor es la persona que lo firma, no el medio (*The New Yorker* → `Lewis-Kraus`). En podcasts, el invitado cuya idea se cita (`Sterling`, `Dehaene`), como Marko los nombra.
- Sin espacios ni comas: Obsidian no reconoce `[^Harris, 2014]`. Solo letras, números y `-`.
- Si no hay año, solo el apellido (`[^Sterling]`).
- Varias citas de la misma fuente: `a`, `b`, `c` en el orden de la nota (`Solms-2021a`).

**Lista**: una viñeta por cita, en orden alfabético por etiqueta, justo antes del header de referencias (normalmente `### Referencias`). Solo la etiqueta, sin texto adicional.

**Definición** (una por cita, en el mismo orden, **separadas por una línea en blanco**: si van seguidas, Obsidian solo reconoce la primera):
1. La cita entre comillas tipográficas “…”, tal cual (texto de `cita`).
2. ` — ` y el comentario de Marko en `==*…*==`, solo si `comentario` no está vacío. Si tiene varias líneas, unirlas en una con cada línea envuelta por separado en `==*…*==`.
3. ` — [Fuente](<enlace>) · [[<enlace de anclar.py>#^<block_id>|Nota]]`. El enlace a la nota de Readwise mantiene la conexión en el grafo de Obsidian; en el sitio web queda como texto, porque esas notas no se publican.

Reglas:
- Si la nota ya tiene citas de esta skill, agregar las nuevas a la lista y a las definiciones respetando el orden alfabético. Si una cita ya está, no duplicarla.
- Si la nota tiene **callouts de citas del formato anterior** (`> [!quote]- Autor - Título` con embeds), convertirlos a este formato (cita, comentario, fuente) y avisar a Marko. Conservar sus definiciones de notas al pie propias (p. ej. `[^1]`) sin tocarlas.
- No insertar referencias `[^…]` en el cuerpo de la nota: las pone Marko donde quiera citar.
- Escribir con un script `python3 -I` que reemplace la lista y el bloque de definiciones, o con Edit. No tocar el resto del cuerpo de la nota.

## 7. Verificar y reportar

- Enlaces sin resolver (los nuevos no deben aparecer):
  `obsidian vault=Obsidian eval code="JSON.stringify(app.metadataCache.unresolvedLinks['<ruta de la nota>'])"`
- Notas al pie que Obsidian reconoce (deben estar todas las etiquetas):
  `obsidian vault=Obsidian eval code="(app.metadataCache.getCache('<ruta de la nota>').footnotes||[]).map(f=>f.id).join(' ')"`
- Reportar a Marko en estilo breve: cuántas citas y fuentes se agregaron, una tabla corta (etiqueta → qué aporta), los contrapesos incluidos, **los años o enlaces que completó Claude y no un script** (para que los verifique), lo que se buscó y no se encontró en Readwise, y un siguiente paso concreto.

## Errores que evitar

| Error | Corrección |
|---|---|
| Escribir en la nota equivocada | Confirmar la nota activa cuando difiere del contexto (paso 1) |
| `grep` por palabras clave y filtro por autor | Búsqueda semántica amplia, filtrar después de leer |
| Elegir citas que solo calzan con el párrafo | Priorizar evidencia y ejemplos; incluir contrapesos |
| Enlazar a la nota de Readwise por heading `#id…` | Enlazar por bloque `#^xxxxxx` |
| Agregar citas que la nota ya tiene | Revisar los `#^id` y las etiquetas existentes antes de seleccionar |
| Definiciones de notas al pie en líneas seguidas | Separarlas con una línea en blanco |
| Etiquetas con espacios o comas (`[^Harris, 2014]`) | `[^Harris-2014]` |
| Usar el `date` de la nota de Readwise como año | Año de publicación vía `fuente.py`, web o conocimiento, informado |
| Insertar `[^…]` en el cuerpo de la nota | Solo la lista y las definiciones; las referencias en el texto las pone Marko |
