#!/usr/bin/env python3
"""Ancla highlights de Readwise para embeberlos por ID de bloque.

Uso:
    python3 -I anclar.py <id_highlight> [<id_highlight> ...] [--dry-run]

Para cada ID de highlight (el `id` que devuelve el MCP de Readwise) busca en
`5. recursos/readwise/` la nota que contiene el encabezado `### id<ID>`, ubica
el blockquote de la cita y, si no tiene ID de bloque, agrega debajo una línea
en blanco y `^xxxxxx` (6 caracteres hex). Si ya tiene uno, lo reutiliza.

Imprime JSON con, por cada ID: archivo, nombre de enlace (basename sin .md),
autor, título, block_id, si fue creado, el comentario de Marko (bloque en
cursiva bajo la cita; "" si no hay), el texto de la cita, y la url y la
categoría de la fuente según el frontmatter. Los IDs que no están en la bóveda
salen con "error".
"""
import json
import os
import re
import secrets
import sys
import unicodedata

VAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
READWISE = os.path.join(VAULT, "5. recursos", "readwise")
BLOCK_RE = re.compile(r"\^[\w-]+")


def index_headings():
    idx = {}
    for root, _, files in os.walk(READWISE):
        for name in files:
            if not name.endswith(".md"):
                continue
            path = os.path.join(root, name)
            with open(path, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    m = re.match(r"### id(\d+)\s*$", line)
                    if m:
                        idx.setdefault(m.group(1), path)
    return idx


def frontmatter(lines):
    meta = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            m = re.match(r"(title|author|url|category):\s*(.*)", line)
            if m:
                meta[m.group(1)] = m.group(2).strip()
    return meta


def anchor(path, hid, dry):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    head = next(i for i, l in enumerate(lines) if l.strip() == f"### id{hid}")
    # primer blockquote después del encabezado y antes del siguiente highlight
    start = None
    for i in range(head + 1, len(lines)):
        if lines[i].startswith("### id"):
            break
        if lines[i].startswith(">"):
            start = i
            break
    if start is None:
        raise ValueError("no se encontró el blockquote de la cita")
    end = start
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    j = end
    while j < len(lines) and lines[j].strip() == "":
        j += 1
    if j < len(lines) and BLOCK_RE.fullmatch(lines[j].strip()):
        return lines, lines[j].strip()[1:], False, comment_after(lines, j + 1), quote(lines[start:end])
    bid = secrets.token_hex(3)
    lines[end:end] = ["", "^" + bid]
    if not dry:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
    return lines, bid, True, comment_after(lines, end + 2), quote(lines[start:end])


def quote(block):
    """Texto de la cita en una línea. En podcasts (Snipd) queda solo el resumen, sin la transcripción."""
    text = " ".join(l[1:].strip() for l in block if l.startswith(">")).strip()
    return text.split(" Transcript:")[0].strip()


def comment_after(lines, i):
    """Comentario de Marko: bloque en cursiva (*…*) bajo la cita, antes de tags y del link."""
    while i < len(lines) and lines[i].strip() == "":
        i += 1
    if i >= len(lines):
        return ""
    first = lines[i].strip()
    if not first.startswith("*") or first.startswith("**"):
        return ""
    out = []
    while i < len(lines):
        text = lines[i].strip()
        if text.startswith("### id") or text.startswith("[→ Readwise]"):
            break
        out.append(text)
        if text.endswith("*") and (len(out) > 1 or len(text) > 1):
            break
        i += 1
    joined = "\n".join(out).strip()
    if joined.startswith("*") and joined.endswith("*"):
        joined = joined[1:-1].strip()
    return "\n".join(l.strip() for l in joined.split("\n") if l.strip())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if not args:
        sys.exit(__doc__)
    idx = index_headings()
    out = {}
    for hid in args:
        path = idx.get(hid)
        if not path:
            out[hid] = {"error": "no está en la bóveda (¿falta sincronizar Readwise?)"}
            continue
        try:
            lines, bid, created, note, cita = anchor(path, hid, dry)
        except Exception as exc:  # noqa: BLE001
            out[hid] = {"error": str(exc), "archivo": os.path.relpath(path, VAULT)}
            continue
        meta = frontmatter(lines)
        base = unicodedata.normalize("NFC", os.path.splitext(os.path.basename(path))[0])
        out[hid] = {
            "archivo": unicodedata.normalize("NFC", os.path.relpath(path, VAULT)),
            "enlace": base,
            "autor": meta.get("author", ""),
            "titulo": meta.get("title", ""),
            "block_id": bid,
            "creado": created,
            "comentario": note,
            "cita": cita,
            "url": meta.get("url", ""),
            "categoria": meta.get("category", ""),
        }
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
