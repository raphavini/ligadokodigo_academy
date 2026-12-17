"""Verifica preservação das aulas, navegação e integridade dos artefatos."""
from __future__ import annotations

import hashlib
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ferramentas"))
from migrar import Sections  # noqa: E402


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.links = []
        self.handlers = []
        self.quiz = []
        self.radio = []
        self.text = []
        self.code = []
        self.in_script = 0
        self.in_pre = 0
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag in ("a", "link", "script", "img"):
            for key in ("href", "src"):
                if attrs.get(key):
                    self.links.append(attrs[key])
        self.handlers.extend(key for key in attrs if key.startswith("on"))
        if attrs.get("data-quiz-name"):
            self.quiz.append((attrs["data-quiz-name"], attrs["data-feedback"]))
        if tag == "input" and attrs.get("type") == "radio":
            self.radio.append(attrs.get("name"))
        if tag in ("script", "style"):
            self.in_script += 1
        if tag == "pre":
            self.in_pre += 1
            self.code.append("")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.in_script -= 1
        if tag == "pre":
            self.in_pre -= 1

    def handle_data(self, data):
        if not self.in_script:
            self.text.append(data)
            if self.in_pre:
                self.code[-1] += data

    def normalized(self):
        return re.sub(r"\s+", " ", " ".join(self.text)).strip()


def main(output=None):
    output = (output or ROOT / "dist").resolve()
    catalog = json.loads((ROOT / "curso/curso.json").read_text(encoding="utf-8"))
    inventory = json.loads((ROOT / "planejamento/inventario-migracao.json").read_text(encoding="utf-8"))
    original = ROOT / inventory["original"]
    assert hashlib.sha256(original.read_bytes()).hexdigest() == inventory["sha256"], "O original foi alterado"
    originals = Sections(original.read_text(encoding="utf-8")).sections
    files = sorted(output.rglob("*.html"))
    docs = {path.resolve(): Document(path.read_text(encoding="utf-8")) for path in files}
    assert len(files) == 43, f"Esperadas 42 páginas e um livro; encontradas {len(files)}"
    for path, doc in docs.items():
        duplicates = [key for key, count in Counter(doc.ids).items() if count > 1]
        assert not duplicates, (path, "IDs duplicados", duplicates)
        assert not doc.handlers, (path, "Handlers inline não migrados", doc.handlers)
        assert "conteudo" in doc.ids and "sidebar" in doc.ids, (path, "Estrutura incompleta")
        for name, feedback in doc.quiz:
            assert name in doc.radio, (path, "Quiz sem alternativas", name)
            assert feedback in doc.ids, (path, "Quiz sem feedback", feedback)
        for link in doc.links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
            assert target.is_file(), (path, "Arquivo inexistente", link)
            if parsed.fragment and target.suffix == ".html":
                target_doc = docs.get(target) or Document(target.read_text(encoding="utf-8"))
                assert unquote(parsed.fragment) in target_doc.ids, (path, "Âncora inexistente", link)
    book_path = (output / "downloads/airflow-academy-completo.html").resolve()
    book_source = book_path.read_text(encoding="utf-8")
    book_sections = Sections(book_source).sections
    preserved_code = 0
    for lesson in catalog["aulas"]:
        expected = Document(originals[lesson["id"]])
        source = (output / lesson["url"]).read_text(encoding="utf-8")
        sections = Sections(source).sections
        actual = Document(sections[lesson["id"]])
        standalone = Document(book_sections[lesson["id"]])
        assert actual.normalized() == expected.normalized(), (lesson["id"], "Texto alterado")
        assert actual.code == expected.code, (lesson["id"], "Código alterado")
        assert standalone.normalized() == expected.normalized(), (lesson["id"], "Texto alterado no livro")
        assert standalone.code == expected.code, (lesson["id"], "Código alterado no livro")
        preserved_code += len(actual.code)
        assert len(re.findall(r'<section[^>]*id="aula\d+"', source)) == 1, (lesson["id"], "Mais de uma aula na página")
    assert len(re.findall(r'<section[^>]*id="aula\d+"', book_source)) == 26
    embedded = re.findall(r'<(?:script|link|img)\b[^>]*\b(?:src|href)="([^"]+)"', book_source)
    assert all(url.startswith("data:") for url in embedded), "Livro depende de recursos externos"
    # As páginas institucionais e os planos antigos também precisam sobreviver à geração.
    for page in catalog["paginas"]:
        expected = Document((ROOT / page["fonte"]).read_text(encoding="utf-8")).normalized()
        actual = docs[(output / page["url"]).resolve()].normalized()
        assert expected in actual, (page["id"], "Conteúdo do menu perdido")
    for module in catalog["modulos"]:
        if module.get("planoOriginal"):
            ident = f"modulo{module['numero']}-aulas"
            module_sections = Sections((output / module["url"]).read_text(encoding="utf-8")).sections
            assert Document(module_sections[ident]).normalized() == Document(originals[ident]).normalized(), (ident, "Plano original perdido")
    for script in (ROOT / "portal/assets").glob("*.js"):
        subprocess.run(["node", "--check", str(script)], check=True)
    print(f"OK: {len(files)} HTMLs, links/âncoras locais, IDs, quizzes e scripts.")
    print(f"OK: 26 aulas e {preserved_code} blocos de código preservados no site e no livro.")
    print("OK: hash do v27 original inalterado. Não foram executados laboratórios Airflow/GCP.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path)
    main(parser.parse_args().saida)
