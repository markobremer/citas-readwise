#!/usr/bin/env python3
"""Año de publicación y enlace original de una fuente de Readwise.

Uso:
    python3 -I fuente.py '<json>'
donde <json> es una lista de objetos con "autor", "titulo", "url" y "categoria"
(los campos que devuelve anclar.py).

Por cada fuente devuelve "anio" (str o ""), "enlace" (str o "") y "origen"
(de dónde salió el año). Orden de búsqueda:
  1. Con url: metadatos de la página (datePublished, article:published_time,
     o la fecha del episodio en Snipd).
  2. Libros: Open Library (primer año de publicación de la obra) y su ficha
     como enlace.
Lo que quede vacío lo completa Claude con su conocimiento y lo informa a Marko.
"""
import json
import re
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (citas-readwise)"}
DATE_RES = [
    r'"datePublished"\s*:\s*"(\d{4})-\d{2}',
    r'article:published_time"\s+content="(\d{4})-\d{2}',
    r'"(?:published_at|pubDate|uploadDate)"\s*:\s*"(\d{4})-\d{2}',
]
MONTHS = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? (\d{4})"


def get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def year_from_page(url):
    html = get(url)
    for rx in DATE_RES:
        m = re.search(rx, html)
        if m:
            return m.group(1)
    if "snipd.com" in url:
        # La página del episodio muestra la fecha de publicación como "Oct 3, 2022".
        m = re.search(MONTHS, html)
        if m:
            return m.group(1)
    return ""


def norm(s):
    s = re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()
    return re.sub(r"^(the|a|an) ", "", s)  # Open Library a veces omite el artículo inicial


def open_library(titulo, autor):
    titulo = re.split(r" - |: ", titulo)[0]  # sin subtítulo
    apellido = autor.replace(",", " ").split()
    q = urllib.parse.urlencode({"title": titulo, "author": autor.split(" and ")[0].strip(),
                                "limit": 5, "fields": "title,author_name,first_publish_year,key"})
    docs = json.loads(get("https://openlibrary.org/search.json?" + q)).get("docs", [])
    docs = [d for d in docs if norm(titulo) in norm(d.get("title", ""))
            and any(a.lower() in norm(" ".join(d.get("author_name", []))) for a in apellido)]
    if not docs:
        return "", ""
    years = [d["first_publish_year"] for d in docs if d.get("first_publish_year")]
    return (str(min(years)) if years else ""), "https://openlibrary.org" + docs[0]["key"]


def resolve(f):
    url = (f.get("url") or "").strip()
    out = {"anio": "", "enlace": url, "origen": ""}
    if url.startswith("http"):
        try:
            out["anio"] = year_from_page(url)
            out["origen"] = "página original" if out["anio"] else ""
        except Exception as exc:  # noqa: BLE001
            out["error_url"] = str(exc)
    if f.get("categoria") == "books" and (not out["anio"] or not out["enlace"]):
        try:
            anio, enlace = open_library(f.get("titulo", ""), f.get("autor", ""))
            if anio and not out["anio"]:
                out["anio"], out["origen"] = anio, "Open Library"
            out["enlace"] = out["enlace"] or enlace
        except Exception as exc:  # noqa: BLE001
            out["error_ol"] = str(exc)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    fuentes = json.loads(sys.argv[1])
    print(json.dumps([dict(f, **resolve(f)) for f in fuentes], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
