#!/usr/bin/env python3
"""Static integrity checks for the Databricks Academy course."""
from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
ERRORS: list[str] = []
HTML_FILES = sorted(ROOT.rglob("*.html"))

class PageParser(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.title = False
        self.doctype = False

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype html"):
            self.doctype = True

    def handle_starttag(self, tag: str, attrs) -> None:
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "title":
            self.title = True
        for attr in ("href", "src"):
            value = values.get(attr)
            if value:
                self.links.append((attr, value))

def fail(message: str) -> None:
    ERRORS.append(message)

def check_page(path: Path) -> None:
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(f"{path.relative_to(REPO)}: não é UTF-8")
        return
    parser = PageParser(path)
    try:
        parser.feed(raw)
        parser.close()
    except Exception as exc:
        fail(f"{path.relative_to(REPO)}: HTML inválido: {exc}")
        return
    rel = path.relative_to(REPO)
    if not raw.lstrip().lower().startswith("<!doctype html"):
        fail(f"{rel}: DOCTYPE HTML ausente")
    if not parser.title:
        fail(f"{rel}: elemento title ausente")
    duplicates = [item for item, count in Counter(parser.ids).items() if count > 1]
    for item in duplicates:
        fail(f"{rel}: id duplicado: #{item}")

    for attr, value in parser.links:
        parsed = urlsplit(value.strip())
        if parsed.scheme or parsed.netloc or value.startswith(("mailto:", "tel:", "data:", "javascript:")):
            continue
        target_text, fragment = urldefrag(value)
        target_path = urlsplit(target_text).path
        target = (path.parent / target_path).resolve() if target_path else path.resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            fail(f"{rel}: {attr} aponta para arquivo inexistente: {value}")
            continue
        if fragment and target.suffix.lower() in (".html", ".htm"):
            try:
                target_parser = PageParser(target)
                target_parser.feed(target.read_text(encoding="utf-8"))
                target_ids = set(target_parser.ids)
            except Exception:
                continue
            if fragment not in target_ids:
                fail(f"{rel}: âncora inexistente em {value}")

def check_sequence(pattern: str, expected: list[int], label: str) -> None:
    found = sorted(int(match.group(1)) for p in ROOT.rglob("*.html")
                   if (match := re.search(pattern, p.name)))
    if found != expected:
        fail(f"{label}: sequência esperada {expected[0]}–{expected[-1]}, encontrada {found}")

def main() -> int:
    if not HTML_FILES:
        fail("Nenhum HTML encontrado")
    for page in HTML_FILES:
        check_page(page)
    check_sequence(r"modulo(\d+)\.html", list(range(20)), "Módulos")
    check_sequence(r"aula(\d+)\.html", list(range(1, 155)), "Aulas")
    check_sequence(r"lab(\d+)\.html", list(range(20)), "Laboratórios")
    lab_pages = [ROOT / "laboratorios" / f"lab{i:02d}.html" for i in range(20)]
    for lab in lab_pages:
        if not lab.exists():
            fail(f"Laboratório ausente: {lab.relative_to(REPO)}")
            continue
        content = lab.read_text(encoding="utf-8")
        if 'id="ficha-tecnica-execucao"' not in content:
            fail(f"{lab.relative_to(REPO)}: ficha técnica de execução ausente")
        if "<table>" not in content or "Teardown e alternativa" not in content:
            fail(f"{lab.relative_to(REPO)}: matriz de permissões/custos/teardown incompleta")
    if ERRORS:
        print(f"FALHA: {len(ERRORS)} problema(s) encontrado(s)")
        for error in ERRORS:
            print(f"::error::{error}")
        return 1
    print(f"OK: {len(HTML_FILES)} páginas HTML verificadas; módulos 00–19, aulas 01–154 e labs 00–19 presentes.")
    print("Links relativos, âncoras, IDs, DOCTYPE e títulos validados. Links externos não são consultados.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
