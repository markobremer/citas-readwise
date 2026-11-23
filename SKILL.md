---
name: citas-readwise
description: Use when Marko pide agregar citas, highlights o referencias de Readwise a una nota de la bóveda ("agrega citas", "busca citas pertinentes", "citas de Readwise para esta nota", "/citas-readwise"). Busca por contenido semántico con el MCP de Readwise y las embebe por ID de bloque, agrupadas por fuente, con titular y su comentario.
---

# Citas de Readwise para una nota

Encuentra highlights de Readwise pertinentes a una nota y los embebe al final, agrupados por fuente, con un titular breve sobre cada cita y el comentario de Marko debajo cuando existe.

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

## 5. Anclar los highlights

```bash
python3 -I "<bóveda>/.claude/skills/citas-readwise/scripts/anclar.py" <id1> <id2> ...
```

Por cada ID, el script ubica la nota de `5. recursos/readwise/` con el encabezado `### id<ID>`, agrega `^xxxxxx` bajo la cita si no lo tiene (o reutiliza el existente) y devuelve `enlace`, `autor`, `titulo`, `block_id` y `comentario` (el comentario de Marko en cursiva bajo la cita; `""` si no hay). Los IDs que no están en la bóveda (Readwise sin sincronizar) se informan a Marko y se omiten. `--dry-run` muestra el resultado sin escribir.

## 6. Escribir en la nota

Ubicación: **después del último header** de la nota (normalmente `### Referencias`), al final del archivo.

Formato: un callout plegado por fuente, titulado `Autor - Título`, en orden alfabético por autor. Cada cita tiene tres partes:

1. **Titular** en negrita y subrayado (`**<u>…</u>**`, no heading), en español, que resume la idea central en **máximo 10 palabras**.
2. **Embed** de la cita por ID de bloque.
3. **Comentario de Marko**, solo si el script devolvió `comentario` no vacío: copiado tal cual, en cursiva y resaltado (`==*…*==`). Si tiene varias líneas, envolver **cada línea** por separado con `==*…*==`, porque el resaltado no siempre se mantiene a través de un salto de línea.

```markdown
> [!quote]- Ethan Mollick - Co-Existence
> **<u>La fórmula: modelo más grande, más datos, más cómputo</u>**
> ![[Ethan Mollick - co-existence#^9cc9ce]]
> ==*Leyes de escala.*==
>
> **<u>GPT-4 genérico superó a BloombergGPT, entrenado para finanzas</u>**
> ![[Ethan Mollick - co-existence#^a2e8eb]]
> ==*Un modelo generalista con más compute vence a uno especialista.*==

> [!quote]- The Synthesis - The Jevons Machine
> **<u>El costo de inferencia cae 50 veces por año</u>**
> ![[The Synthesis - the jevons machine#^66b2cb]]
```

- El enlace usa el `enlace` que devuelve el script (basename del archivo), no el título.
- El comentario se copia, no se embebe. Así no hace falta un segundo ID de bloque en Readwise, aunque la copia no se actualiza si Marko edita el comentario después.
- Limpiar el título del callout: quitar sufijos como "from One Useful Thing", "| Every" o dominios (`antirez.com` → `antirez`) y acortar títulos muy largos.
- Si ya existe un callout de esa fuente, agregar las citas nuevas dentro de él. Dentro de cada fuente, ordenar las citas según el hilo argumental de la nota.
- Contar las palabras de cada titular antes de escribir (máximo 10).
- Escribir con un script `python3 -I` que reemplace todo el bloque de callouts, o con Edit. No tocar el cuerpo de la nota.

## 7. Verificar y reportar

- Enlaces sin resolver (debe dar `{}`):
  `obsidian vault=Obsidian eval code="JSON.stringify(app.metadataCache.unresolvedLinks['<ruta de la nota>'])"`
- Reportar a Marko en estilo breve: cuántas citas y fuentes se agregaron, una tabla corta (fuente → titulares o qué aporta), los contrapesos incluidos, lo que se buscó y no se encontró en Readwise, y un siguiente paso concreto.

## Errores que evitar

| Error | Corrección |
|---|---|
| Escribir en la nota equivocada | Confirmar la nota activa cuando difiere del contexto (paso 1) |
| `grep` por palabras clave y filtro por autor | Búsqueda semántica amplia, filtrar después de leer |
| Elegir citas que solo calzan con el párrafo | Priorizar evidencia y ejemplos; incluir contrapesos |
| Embeber por heading `#id…` | Embeber por bloque `#^xxxxxx`, para que se vea solo la cita |
| Agregar citas que la nota ya tiene | Revisar los `#^id` existentes antes de seleccionar |
