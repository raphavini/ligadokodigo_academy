#!/usr/bin/env python3
"""Static integrity checks for the Databricks Academy course."""
from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit
import hashlib
import json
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
        self.media_elements: list[tuple[str, dict]] = []
        self.elements: list[tuple[str, dict]] = []

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype html"):
            self.doctype = True

    def handle_starttag(self, tag: str, attrs) -> None:
        values = dict(attrs)
        self.elements.append((tag, values))
        if tag in ("video", "audio", "source", "img", "a", "iframe"):
            self.media_elements.append((tag, values))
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


def check_support_materials() -> None:
    """Confere os players sem baixar mídias externas durante o CI."""
    manifest = json.loads((ROOT / "assets/midias.json").read_text(encoding="utf-8"))
    navigation = {
        "aula01": ("../modulos/modulo00.html", "aula02.html"),
        "aula02": ("aula01.html", "aula03.html"),
        "aula03": ("aula02.html", "aula04.html"),
        "aula04": ("aula03.html", "aula05.html"),
        "aula05": ("aula04.html", "aula06.html"),
    }
    for lesson, records in manifest["aulas"].items():
        page = ROOT / "aulas" / f"{lesson}.html"
        parser = PageParser(page)
        parser.feed(page.read_text(encoding="utf-8"))
        elements = parser.media_elements
        for kind, tag, mime in (("video", "video", "video/mp4"), ("podcast", "audio", "audio/mp4")):
            record = records[kind]
            if kind == "video" and "youtube_id" in record:
                video_id = record["youtube_id"]
                if not isinstance(video_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                    fail(f"{lesson}: ID de vídeo do YouTube ausente ou inválido")
                frames = [attrs for element, attrs in elements if element == "iframe"]
                expected = f"https://www.youtube-nocookie.com/embed/{video_id}"
                expected_urls = {expected}
                if "short" in records:
                    short = records["short"]
                    short_id = short.get("youtube_id", "")
                    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", short_id):
                        fail(f"{lesson}: ID do Short inválido")
                    expected_urls.add(f"https://www.youtube-nocookie.com/embed/{short_id}")
                    if short.get("formato") != "short" or short.get("largura", 0) >= short.get("altura", 0) or not 0 < short.get("duracao_segundos", 0) <= 180:
                        fail(f"{lesson}: metadados de vídeo vertical inválidos")
                    short_frames = [attrs for attrs in frames if "lesson-short-player" in attrs.get("class", "").split()]
                    if len(short_frames) != 1 or f"/embed/{short_id}?" not in short_frames[0].get("src", ""):
                        fail(f"{lesson}: Short deve usar seu player vertical")
                    if not any(element == "a" and attrs.get("href") == short.get("youtube_url") == f"https://www.youtube.com/shorts/{short_id}" for element, attrs in elements):
                        fail(f"{lesson}: link direto para o Short ausente")
                actual_urls = {urlsplit(attrs.get("src", ""))._replace(query="").geturl() for attrs in frames}
                if len(frames) != len(expected_urls) or actual_urls != expected_urls:
                    fail(f"{lesson}: embed do YouTube difere do manifesto")
                if any(attrs.get("loading") != "lazy" or not attrs.get("title") or "autoplay=0" not in attrs.get("src", "") or attrs.get("referrerpolicy") != "strict-origin-when-cross-origin" for attrs in frames):
                    fail(f"{lesson}: player deve carregar sob demanda e ter título acessível")
                continue
            players = [attrs for element, attrs in elements if element == tag]
            if len(players) != 1 or any("controls" not in attrs or "autoplay" in attrs or attrs.get("preload") != "none" for attrs in players):
                fail(f"{lesson}: player de {kind} deve ter controles, preload=none e não iniciar automaticamente")
            if not any(element == "source" and attrs.get("src") == record["url"] and attrs.get("type") == mime for element, attrs in elements):
                fail(f"{lesson}: URL ou tipo de {kind} difere do manifesto")
            if record["duracao_segundos"] <= 0 or record["bytes"] <= 0 or not re.fullmatch(r"[a-f0-9]{64}", record["sha256"]):
                fail(f"{lesson}: metadados inválidos para {kind}")
            local = ROOT / record["caminho"]
            if not local.is_file() or hashlib.sha256(local.read_bytes()).hexdigest() != record["sha256"]:
                fail(f"{lesson}: podcast ausente ou diferente do arquivo fornecido")
        image = ROOT / records["infografico"]["caminho"]
        if not image.is_file() or hashlib.sha256(image.read_bytes()).hexdigest() != records["infografico"]["sha256"]:
            fail(f"{lesson}: infográfico ausente ou diferente do arquivo fornecido")
        if not any(element == "img" and attrs.get("alt", "").strip() for element, attrs in elements):
            fail(f"{lesson}: infográfico sem descrição alternativa")
        for rel, target in zip(("prev", "next"), navigation[lesson]):
            links = [attrs for element, attrs in elements if element == "a" and attrs.get("rel") == rel and attrs.get("href") == target]
            if len(links) != 2:
                fail(f"{lesson}: navegação {rel} deve aparecer no início e no fim da aula")

def check_exercises() -> None:
    """Impede regressões na cobertura e na exibição inicial dos gabaritos."""
    for page in sorted((ROOT / "aulas").glob("aula*.html")):
        raw = page.read_text(encoding="utf-8")
        blocks = re.findall(r'<section class="lesson-exercises" aria-labelledby="([^"]+)">(.*?)</section>', raw, re.S)
        if len(blocks) != 1:
            fail(f"{page.name}: deve conter uma seção de exercícios com respostas")
            continue
        heading_id, body = blocks[0]
        parser = PageParser(page)
        parser.feed(body)
        elements = parser.elements
        expected = 6 if page.name == "aula01.html" else 5
        questions = [attrs.get("id") for tag, attrs in elements if tag == "p" and attrs.get("class") == "exercise-question"]
        answers = [attrs for tag, attrs in elements if tag == "details" and attrs.get("class") == "exercise-answer"]
        summaries = [attrs for tag, attrs in elements if tag == "summary"]
        if len(questions) != expected or len(answers) != expected or len(summaries) != expected:
            fail(f"{page.name}: esperadas {expected} perguntas e respostas individuais")
        if not all(questions) or len(set(questions)) != len(questions):
            fail(f"{page.name}: cada pergunta deve ter um ID próprio")
        if any("open" in attrs for attrs in answers):
            fail(f"{page.name}: respostas devem iniciar recolhidas")
        if [attrs.get("aria-describedby") for attrs in summaries] != questions:
            fail(f"{page.name}: controles de resposta devem identificar a pergunta correspondente")
        texts = re.findall(r'<div class="answer-content"><p>(.*?)</p></div>', body, re.S)
        if len(texts) != expected or any(not text.strip() or text.strip().lower() in ("undefined", "todo", "em breve") for text in texts):
            fail(f"{page.name}: há resposta ausente ou incompleta")
        if body.count('class="answer-show">VER RESPOSTA</span>') != expected:
            fail(f"{page.name}: controles devem apresentar VER RESPOSTA")
        if heading_id not in parser.ids or f'href="#{heading_id}"' not in raw:
            fail(f"{page.name}: exercícios devem ter título e atalho no sumário")


def main() -> int:
    if not HTML_FILES:
        fail("Nenhum HTML encontrado")
    for page in HTML_FILES:
        check_page(page)
        raw = page.read_text(encoding='utf-8')
        if 'class="course-navigation"' in raw:
            version = hashlib.sha256((ROOT / 'assets/navigation.css').read_bytes()).hexdigest()[:12]
            if f'assets/navigation.css?v={version}"' not in raw:
                fail(f'{page.name}: CSS da navegação ausente ou com versão desatualizada')
    check_support_materials()
    check_exercises()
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
