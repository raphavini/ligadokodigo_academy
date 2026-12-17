"""Verifica preservação das aulas, navegação e integridade dos artefatos."""
from __future__ import annotations

import hashlib
import argparse
import ast
import base64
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
        self.iframes = []
        self.text = []
        self.code = []
        self.in_script = 0
        self.in_pre = 0
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag in ("a", "link", "script", "img", "audio", "video", "source", "iframe"):
            for key in ("href", "src"):
                if attrs.get(key):
                    self.links.append(attrs[key])
        if tag == "iframe":
            self.iframes.append(attrs)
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
    expected_pages = len(catalog["aulas"]) + len(catalog["modulos"]) + len(catalog["paginas"]) + 3
    assert len(files) == expected_pages, ("Quantidade de páginas incorreta", len(files), expected_pages)
    lesson_ids = {a["id"] for a in catalog["aulas"]}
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
    original_count = new_count = 0
    for lesson in catalog["aulas"]:
        source = (output / lesson["url"]).read_text(encoding="utf-8")
        sections = Sections(source).sections
        actual = Document(sections[lesson["id"]])
        standalone = Document(book_sections[lesson["id"]])
        assert actual.normalized() == standalone.normalized(), (lesson["id"], "Site e livro divergentes")
        assert actual.code == standalone.code, (lesson["id"], "Exemplos divergentes no livro")
        if lesson["id"] in originals:
            expected = Document(originals[lesson["id"]])
            preserved = actual
            if lesson["id"] == "aula01":
                # Mudanças visuais autorizadas: item 6 substituído e revisão no item 11.
                old_diagram = re.search(r'<div class="codebox">DAG: atualiza_indicadores_comerciais.*?validar_resultado</div>', originals["aula01"], re.S)
                figure = re.search(r'<figure class="lesson-figure" id="aula01-pipeline">.*?</figure>', sections[lesson["id"]], re.S)
                assert old_diagram and figure, "Substituição do diagrama da aula 01 ausente"
                review = re.search(r'<figure class="lesson-figure" id="aula01-revisao-visual"[^>]*>.*?</figure>', sections[lesson["id"]], re.S)
                assert review, "Revisão visual da aula 01 ausente"
                preserved_source = sections[lesson["id"]].replace(figure[0], old_diagram[0], 1).replace(review[0], "", 1)
                preserved = Document(preserved_source)
            assert preserved.normalized() == expected.normalized(), (lesson["id"], "Texto original alterado fora das substituições autorizadas")
            assert actual.code == expected.code, (lesson["id"], "Código original alterado")
            preserved_code += len(actual.code)
            original_count += 1
        else:
            new_count += 1
            markdown_source = (ROOT / lesson["fonte"]).read_text(encoding="utf-8")
            expected_code = []
            for match in re.finditer(r"\{\{arquivo:([\w./-]+)\}\}|```[^\n]*\n(.*?)```", markdown_source, re.S):
                code = (ROOT / "laboratorios" / lesson["id"] / match[1]).read_text(encoding="utf-8") if match[1] else match[2]
                expected_code.append(code.rstrip("\n"))
            assert [code.rstrip("\n") for code in actual.code] == expected_code, (lesson["id"], "Exemplo não corresponde ao arquivo")
            assert len(actual.quiz) >= 3, (lesson["id"], "Quiz incompleto")
            for heading in ("Objetivos de aprendizagem", "Laboratório guiado", "Exercícios e gabarito", "Critérios de conclusão", "Referências oficiais"):
                assert heading in actual.normalized(), (lesson["id"], heading)
        assert len(set(sections) & lesson_ids) == 1, (lesson["id"], "Mais de uma aula na página")
    assert len(set(book_sections) & lesson_ids) == len(lesson_ids)
    # O complemento fica fora da seção histórica para preservar a aula original.
    podcast = "assets/podcasts/aula01-a-verdadeira-funcao-do-apache-airflow.m4a"
    podcast_url = "https://academy.ligadokodigo.com.br/cursos/airflow-academy/" + podcast
    aula01_source = (output / "aulas/aula01.html").read_text(encoding="utf-8")
    for figure_id, filename in (("aula01-pipeline", "aula01-pipeline-google-cloud.png"),
                               ("aula01-revisao-visual", "aula01-guia-visual-orquestracao.png")):
        illustration = "assets/ilustracoes/" + filename
        assert f'src="../{illustration}"' in aula01_source
        assert f'href="../{illustration}" target="_blank" rel="noopener"' in aula01_source
        image_bytes = (ROOT / "portal" / illustration).read_bytes()
        assert (output / illustration).read_bytes() == image_bytes, "Ilustração alterada na publicação"
        book_figure = re.search(r'<figure class="lesson-figure" id="' + figure_id + r'"[^>]*>.*?</figure>', book_source, re.S)
        assert book_figure, (figure_id, "Ilustração ausente no livro")
        embedded_illustration = re.search(r'<img src="data:image/png;base64,([^"]+)"[^>]+alt="([^"]+)"', book_figure[0])
        assert embedded_illustration and embedded_illustration[2], "Imagem do livro sem conteúdo offline ou descrição"
        assert base64.b64decode(embedded_illustration[1], validate=True) == image_bytes
    assert aula01_source.index("11. Resumo da aula") < aula01_source.index('id="aula01-revisao-visual"') < aula01_source.index("12. Referências para aprofundamento")
    assert 'href="../assets/ilustracoes/aula01-guia-visual-orquestracao.png" download' in aula01_source
    supplement = Sections(aula01_source).sections["aula01-podcast"]
    assert 'controls preload="none"' in supplement and "autoplay" not in supplement
    assert f'src="{podcast_url}" type="audio/mp4"' in supplement
    assert f'href="{podcast_url}" download' in supplement
    assert not (output / podcast).exists(), "Podcast externo não deve integrar os arquivos de publicação"
    assert not (ROOT / "portal" / podcast).exists(), "Podcast externo não deve integrar as fontes locais"
    assert '<audio' not in book_source, "Livro deve manter o áudio como download separado"
    assert f'href="{podcast_url}" download' in book_source
    video = "assets/videos/aula01-orquestracao-airflow.mp4"
    video_supplement = Sections(aula01_source).sections["aula01-video"]
    players = Document(video_supplement).iframes
    assert len(players) == 1, "A aula deve incluir um único player YouTube"
    player = players[0]
    assert player.get("src") == "https://www.youtube-nocookie.com/embed/Kfq5bwuS3H4?playsinline=1&autoplay=0"
    assert player.get("loading") == "lazy" and player.get("title")
    assert player.get("referrerpolicy") == "strict-origin-when-cross-origin", "YouTube exige referenciador HTTP"
    assert "allowfullscreen" in player and "autoplay" not in player.get("allow", "")
    assert 'href="https://youtu.be/Kfq5bwuS3H4"' in video_supplement
    assert not (output / video).exists(), "MP4 externo não deve integrar os arquivos de publicação"
    assert not (ROOT / "portal" / video).exists(), "MP4 externo não deve integrar as fontes locais"
    assert video not in aula01_source and video not in book_source
    assert '<iframe' not in book_source and '<video' not in book_source, "Livro deve manter o vídeo como link on-line"
    assert 'href="https://youtu.be/Kfq5bwuS3H4"' in book_source
    embedded = re.findall(r'<(?:script|link|img)\b[^>]*\b(?:src|href)="([^"]+)"', book_source)
    assert all(url.startswith("data:") for url in embedded), "Livro depende de recursos externos"
    # As páginas institucionais e os planos antigos também precisam sobreviver à geração.
    for page in catalog["paginas"]:
        actual = docs[(output / page["url"]).resolve()].normalized()
        assert "{{resumo:" not in actual, (page["id"], "Resumo não resolvido")
        if page["id"] not in ("inicio", "cronograma"):
            expected = Document((ROOT / page["fonte"]).read_text(encoding="utf-8")).normalized()
            assert expected in actual, (page["id"], "Conteúdo do menu perdido")
    for module in catalog["modulos"]:
        if module.get("planoOriginal"):
            ident = f"modulo{module['numero']}-aulas"
            module_sections = Sections((output / module["url"]).read_text(encoding="utf-8")).sections
            assert Document(module_sections[ident]).normalized() == Document(originals[ident]).normalized(), (ident, "Plano original perdido")
    for script in (ROOT / "portal/assets").glob("*.js"):
        subprocess.run(["node", "--check", str(script)], check=True)
    python_files = list((ROOT / "laboratorios").rglob("*.py"))
    for path in python_files:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        public = output / path.relative_to(ROOT)
        assert public.read_bytes() == path.read_bytes(), (path, "Download divergente")
    for path in (ROOT / "laboratorios").rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    print(f"OK: {len(files)} HTMLs, links/âncoras locais, IDs, quizzes e scripts.")
    print(f"OK: {original_count} aulas originais e {preserved_code} blocos preservados; {new_count} aulas novas verificadas.")
    print("OK: diagrama e revisão visual da aula 01; ilustrações incorporadas ao livro offline.")
    print(f"OK: sintaxe de {len(python_files)} arquivos Python; downloads correspondem às fontes.")
    print("OK: hash do v27 original inalterado. Não foram executados laboratórios Airflow/GCP.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path)
    main(parser.parse_args().saida)
