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
from xml.etree import ElementTree
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ferramentas"))
from migrar import Sections  # noqa: E402
from construir import read_markdown
from narracao import Tree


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


def without_material_navigation(source):
    source = re.sub(r' data-narration-block="[^"]+"', '', source)
    source = re.sub(r'<section class="lesson-narration".*?</section><script id="aula\d+-narration-data".*?</script>', '', source, flags=re.S)
    source = re.sub(r'<section class="lesson-narration-download".*?</section>', '', source, flags=re.S)
    # Exclui apenas os dois menus gerados ao comparar o conteúdo histórico.
    return re.sub(r'<nav class="lesson-(?:resources|resource-menu)"[^>]*>.*?</nav>', '', source, flags=re.S)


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
    book_sections = Sections(without_material_navigation(book_source)).sections
    preserved_code = 0
    original_count = new_count = 0
    for lesson in catalog["aulas"]:
        source = (output / lesson["url"]).read_text(encoding="utf-8")
        if lesson['id'] in ('aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'):
            assert source.count(f'id="{lesson["id"]}-narrationAudio"') == 1, 'Narração ausente ou duplicada: ' + lesson['id']
            assert source.count('src="../assets/narracao.js?') == 1, 'Inicialização da narração ausente ou duplicada'
        else:
            assert not re.search(r'<audio\b[^>]*\bid="aula\d+-narrationAudio"', source) and 'src="../assets/narracao.js' not in source, 'Narração expandida para aula não autorizada'
        has_material = '<figure class="lesson-figure"' in source or bool(re.search(r'<section\b[^>]*id="' + lesson["id"] + r'-(?:podcast|video)"', source))
        if not has_material:
            assert 'class="lesson-resources"' not in source and 'class="lesson-resource-menu"' not in source, "Menu de materiais vazio"
        sections = Sections(without_material_navigation(source)).sections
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
            elif lesson["id"] == "aula02":
                # Diagrama do item 3 substituído; acréscimos visuais nos itens 5 e 14.
                preserved_source = sections[lesson["id"]]
                old_diagram = re.search(r'<div class="codebox">\s*extrair_pedidos.*?publicar_gold</div>', originals["aula02"], re.S)
                figure = re.search(r'<figure class="lesson-figure" id="aula02-dag-exemplo"[^>]*>.*?</figure>', preserved_source, re.S)
                assert old_diagram and figure, "Diagrama visual da aula 02 ausente"
                preserved_source = preserved_source.replace(figure[0], old_diagram[0], 1)
                for figure_id in ("aula02-dependencias", "aula02-revisao-visual"):
                    figure = re.search(r'<figure class="lesson-figure" id="' + figure_id + r'"[^>]*>.*?</figure>', preserved_source, re.S)
                    assert figure, (figure_id, "Infográfico da aula 02 ausente")
                    preserved_source = preserved_source.replace(figure[0], "", 1)
                preserved = Document(preserved_source)
            elif lesson["id"] == "aula03":
                # Imagem no item 4 com o código original recolhido; revisão após o resumo.
                flow_figure = re.search(r'<figure class="lesson-figure" id="aula03-fluxo-componentes"[^>]*>.*?</figure>', sections[lesson["id"]], re.S)
                assert flow_figure, "Fluxo visual da aula 03 ausente"
                original_flow = re.search(r'<pre class="code-block"><code>Autor publica os arquivos da DAG.*?</code></pre>', flow_figure[0], re.S)
                assert original_flow, "Descrição textual original do fluxo ausente"
                figure = re.search(r'<figure class="lesson-figure" id="aula03-revisao-visual"[^>]*>.*?</figure>', sections[lesson["id"]], re.S)
                assert figure, "Revisão visual da aula 03 ausente"
                preserved = Document(sections[lesson["id"]].replace(flow_figure[0], original_flow[0], 1).replace(figure[0], "", 1))
            elif lesson["id"] == "aula04":
                # Revisão visual autorizada após o resumo, mantendo o conteúdo histórico.
                figure = re.search(r'<figure class="lesson-figure" id="aula04-revisao-visual"[^>]*>.*?</figure>', sections[lesson["id"]], re.S)
                assert figure, "Revisão visual da aula 04 ausente"
                preserved = Document(sections[lesson["id"]].replace(figure[0], "", 1))
            elif lesson["id"] == "aula05":
                # Revisão técnica autorizada: preparação do .env e diagnóstico do laboratório.
                # Compara página pronta à fonte atual, preservando a DAG didática original.
                source = read_markdown(lesson["fonte"], lesson["id"])
                unit = Tree(source).root.find(id=lesson["id"])
                revised = Document(source[unit.start:unit.end])
                assert actual.normalized() == revised.normalized(), "Aula05 publicada difere da fonte revisada"
                assert actual.code == revised.code, "Comandos da aula05 diferem da fonte revisada"
                original_dag = [code for code in expected.code if 'from datetime import datetime' in code]
                assert len(original_dag) == 1 and original_dag[0] in actual.code, "DAG original da aula05 alterada"
                preserved_code += len(expected.code)
                original_count += 1
                continue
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
    # Complementos de mídia ficam fora da seção histórica. As figuras são incorporadas ao livro.
    media = (
        ("aula01", (("aula01-pipeline", "aula01-pipeline-google-cloud.png"),
                    ("aula01-revisao-visual", "aula01-guia-visual-orquestracao.png")),
         "aula01-a-verdadeira-funcao-do-apache-airflow.m4a", "Kfq5bwuS3H4"),
        ("aula02", (("aula02-dag-exemplo", "aula02-exemplo-dag.svg"),
                    ("aula02-dependencias", "aula02-dependencias-paralelismo.png"),
                    ("aula02-revisao-visual", "aula02-conceitos-fundamentais.png")),
         "aula02-os-pilares-fundamentais-do-apache-airflow.m4a", "YT_U6nXN-iE"),
        ("aula03", (("aula03-fluxo-componentes", "aula03-fluxo-componentes.jpg"),
                    ("aula03-revisao-visual", "aula03-arquitetura-airflow3.png")),
         "aula03-arquitetura-interna-do-apache-airflow-3.m4a", "fw01ry_StqM"),
        ("aula04", (("aula04-revisao-visual", "aula04-mudancas-airflow3.png"),),
         "aula04-a-nova-arquitetura-do-airflow-3.m4a", "TYgSKXNkoow"),
    )
    review_figures = (
        ("aula05", (("aula05-revisao-visual", "aula05-ambiente-docker-compose.png"),)),
        ("aula06", (("aula06-revisao-visual", "aula06-primeira-dag-resiliente.png"),)),
        ("aula07", (("aula07-revisao-visual", "aula07-arquitetura-projetos.png"),)),
        ("aula08", (("aula08-revisao-visual", "aula08-taskflow-api.png"),)),
    )
    illustrations = tuple((lesson_id, figures) for lesson_id, figures, _, _ in media) + review_figures
    for lesson_id, figures in illustrations:
        lesson_source = (output / f"aulas/{lesson_id}.html").read_text(encoding="utf-8")
        lesson_sections = Sections(lesson_source).sections
        for figure_id, filename in figures:
            illustration = "assets/ilustracoes/" + filename
            assert f'src="../{illustration}"' in lesson_source
            assert f'href="../{illustration}" target="_blank" rel="noopener"' in lesson_source
            image_bytes = (ROOT / "portal" / illustration).read_bytes()
            assert (output / illustration).read_bytes() == image_bytes, "Ilustração alterada na publicação"
            book_figure = re.search(r'<figure class="lesson-figure" id="' + figure_id + r'"[^>]*>.*?</figure>', book_source, re.S)
            assert book_figure, (figure_id, "Ilustração ausente no livro")
            embedded_illustration = re.search(r'<img src="data:image/(?:png|jpeg|svg\+xml);base64,([^"]+)"[^>]+alt="([^"]+)"', book_figure[0])
            assert embedded_illustration and embedded_illustration[2], "Imagem do livro sem conteúdo offline ou descrição"
            assert base64.b64decode(embedded_illustration[1], validate=True) == image_bytes
        if (lesson_id, figures) in review_figures:
            assert f'href="../{illustration}" download' in lesson_source
            figure = re.search(r'<figure class="lesson-figure" id="' + lesson_id + r'-revisao-visual"[^>]*>.*?</figure>', lesson_source, re.S)
            assert figure and '<details><summary>Descrição textual do infográfico</summary>' in figure[0]
            assert 'loading="lazy" decoding="async"' in figure[0]
            assert lesson_source.index(f'id="{lesson_id}-infografico"') < lesson_source.index(f'id="{lesson_id}-video"')
            assert f'id="{lesson_id}-revisao-visual"' not in Sections(lesson_source).sections[lesson_id], "Revisão deve preservar a seção histórica"
    podcasts = tuple((lesson_id, podcast_file) for lesson_id, _, podcast_file, _ in media) + (
        ("aula05", "aula05-airflow-3-no-docker-compose-do-zero.m4a"),
        ("aula06", "aula06-como-criar-dags-resilientes-no-airflow-3.m4a"),
        ("aula07", "aula07-como-nao-derrubar-seu-cluster-no-airflow.m4a"),
        ("aula08", "aula08-a-nova-taskflow-api-no-airflow-3.m4a"),
    )
    for lesson_id, podcast_file in podcasts:
        lesson_source = (output / f"aulas/{lesson_id}.html").read_text(encoding="utf-8")
        lesson_sections = Sections(lesson_source).sections
        podcast_url = "https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/podcasts/" + podcast_file
        supplement = lesson_sections[lesson_id + "-podcast"]
        assert 'controls preload="none"' in supplement and "autoplay" not in supplement
        assert f'src="{podcast_url}" type="audio/mp4"' in supplement
        assert f'href="{podcast_url}" download' in supplement and f'href="{podcast_url}" download' in book_source
        assert lesson_source.count('class="lesson-podcast-player"') == 1, "Player de podcast duplicado"
        for markup in (lesson_source, book_source):
            top = re.search(r'<nav class="lesson-resources" id="' + lesson_id + r'-materiais"[^>]*>.*?</nav>', markup, re.S)
            assert top, (lesson_id, "Atalhos iniciais ausentes")
            unit = Sections(markup).sections[lesson_id]
            side = re.search(r'<nav class="lesson-resource-menu"[^>]*>.*?</nav>', unit, re.S)
            assert side, (lesson_id, "Atalhos laterais ausentes")
            expected_targets = {lesson_id + "-podcast", lesson_id + "-video"}
            if f'id="{lesson_id}-narracao"' in lesson_source:
                expected_targets.add(lesson_id + '-narracao')
            for figure_id, _ in dict(illustrations)[lesson_id]:
                expected_targets.add(figure_id)
            for nav in (top[0], side[0]):
                assert set(Document(nav).links) == {"#" + target for target in expected_targets}, (lesson_id, "Atalhos incorretos")
            assert unit.index('class="lesson-resources"') < unit.index('class="lesson-layout"'), "Atalhos devem preceder o conteúdo"
            assert f'href="#{lesson_id}-materiais">↑ Voltar aos materiais de apoio</a>' in markup
    videos = tuple((lesson_id, video_id) for lesson_id, _, _, video_id in media) + (
        ("aula05", "neKfcQ4IVyc"),
        ("aula06", "Fxm20F1qx6Q"),
        ("aula07", "kpnHIOUES_Y"),
        ("aula08", "CFNhkOgxdCk"),
    )
    for lesson_id, video_id in videos:
        lesson_source = (output / f"aulas/{lesson_id}.html").read_text(encoding="utf-8")
        assert len(Document(lesson_source).iframes) == 1, "Player duplicado na página"
        lesson_sections = Sections(lesson_source).sections
        video_supplement = lesson_sections[lesson_id + "-video"]
        players = Document(video_supplement).iframes
        assert len(players) == 1, "A aula deve incluir um único player YouTube"
        player = players[0]
        assert player.get("src") == f"https://www.youtube-nocookie.com/embed/{video_id}?playsinline=1&autoplay=0"
        assert player.get("loading") == "lazy" and player.get("title")
        assert player.get("referrerpolicy") == "strict-origin-when-cross-origin", "YouTube exige referenciador HTTP"
        assert "allowfullscreen" in player and "autoplay" not in player.get("allow", "")
        assert f'href="https://youtu.be/{video_id}"' in video_supplement and f'href="https://youtu.be/{video_id}"' in book_source
    for assets_folder in (output / "assets", ROOT / "portal/assets"):
        assert not any(p.suffix.lower() in (".mp4", ".m4a", ".mp3", ".wav") for p in assets_folder.rglob("*")), "Mídias externas não devem integrar os assets versionados"
    assert '<audio' not in book_source and '<iframe' not in book_source and '<video' not in book_source, "Livro deve manter as mídias como links on-line"
    aula01_source = without_material_navigation((output / "aulas/aula01.html").read_text(encoding="utf-8"))
    assert aula01_source.index("11. Resumo da aula") < aula01_source.index('id="aula01-revisao-visual"') < aula01_source.index("12. Referências para aprofundamento")
    aula02_source = without_material_navigation((output / "aulas/aula02.html").read_text(encoding="utf-8"))
    assert aula02_source.index("3. DAG:") < aula02_source.index('id="aula02-dag-exemplo"') < aula02_source.index("4. Task:")
    dag_figure = re.search(r'<figure class="lesson-figure" id="aula02-dag-exemplo"[^>]*>.*?</figure>', aula02_source, re.S)[0]
    assert '<details><summary>Descrição textual do fluxo</summary>' in dag_figure
    assert dag_figure.index('<details>') < dag_figure.index('<div class="codebox">') < dag_figure.index('</details>')
    svg = ElementTree.parse(ROOT / "portal/assets/ilustracoes/aula02-exemplo-dag.svg").getroot()
    assert svg.tag == "{http://www.w3.org/2000/svg}svg"
    tasks = {node.attrib["data-task"] for node in svg.iter() if "data-task" in node.attrib}
    assert tasks == {"extrair_pedidos", "extrair_clientes", "extrair_produtos", "consolidar_dados", "publicar_gold"}
    edges = {(node.attrib["data-upstream"], node.attrib["data-downstream"]) for node in svg.iter() if "data-upstream" in node.attrib}
    assert edges == {(task, "consolidar_dados") for task in ("extrair_pedidos", "extrair_clientes", "extrair_produtos")} | {("consolidar_dados", "publicar_gold")}
    assert aula02_source.index("5. Dependências:") < aula02_source.index('id="aula02-dependencias"') < aula02_source.index("6. DAG Run:")
    assert aula02_source.index("14. Resumo da aula") < aula02_source.index('id="aula02-revisao-visual"') < aula02_source.index("15. Referências oficiais")
    aula03_source = without_material_navigation((output / "aulas/aula03.html").read_text(encoding="utf-8"))
    assert aula03_source.index("4. Como os componentes trabalham juntos") < aula03_source.index('id="aula03-fluxo-componentes"') < aula03_source.index("5. O ciclo completo")
    flow_figure = re.search(r'<figure class="lesson-figure" id="aula03-fluxo-componentes"[^>]*>.*?</figure>', aula03_source, re.S)[0]
    assert '<details><summary>Descrição textual do fluxo</summary>' in flow_figure
    assert flow_figure.index('<details>') < flow_figure.index('<pre ') < flow_figure.index('</details>')
    assert flow_figure.count('<pre ') == 1
    assert aula03_source.index("11. Resumo da aula") < aula03_source.index('id="aula03-revisao-visual"') < aula03_source.index("12. Referências oficiais")
    aula03_figure = re.search(r'<figure class="lesson-figure" id="aula03-revisao-visual"[^>]*>.*?</figure>', aula03_source, re.S)[0]
    assert '<details><summary>Descrição textual do infográfico</summary>' in aula03_figure
    assert "uma pasta local não garante versões históricas" in aula03_figure
    assert "o Scheduler reavalia as downstream" in aula03_figure
    aula04_source = without_material_navigation((output / "aulas/aula04.html").read_text(encoding="utf-8"))
    assert aula04_source.index("12. Resumo da aula") < aula04_source.index('id="aula04-revisao-visual"') < aula04_source.index("<h3>Referências oficiais</h3>")
    aula04_figure = re.search(r'<figure class="lesson-figure" id="aula04-revisao-visual"[^>]*>.*?</figure>', aula04_source, re.S)[0]
    assert '<details><summary>Descrição textual do infográfico</summary>' in aula04_figure
    assert "o parsing já podia ser separado" in aula04_figure
    assert "backup e plano de retorno" in aula04_figure
    for lesson_source, filename in ((aula01_source, "aula01-guia-visual-orquestracao.png"),
                                    (aula02_source, "aula02-dependencias-paralelismo.png"),
                                    (aula02_source, "aula02-conceitos-fundamentais.png"),
                                    (aula03_source, "aula03-arquitetura-airflow3.png"),
                                    (aula03_source, "aula03-fluxo-componentes.jpg"),
                                    (aula04_source, "aula04-mudancas-airflow3.png")):
        assert f'href="../assets/ilustracoes/{filename}" download' in lesson_source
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
    print(f"OK: {original_count} aulas originais e {preserved_code} blocos históricos conferidos (aula05 com revisão autorizada); {new_count} aulas novas verificadas.")
    print(f"OK: {sum(len(figures) for _, figures in illustrations)} ilustrações das aulas 01 a 08 incorporadas ao livro; grafo SVG, players e links externos conferidos.")
    print(f"OK: sintaxe de {len(python_files)} arquivos Python; downloads correspondem às fontes.")
    print("OK: hash do v27 original inalterado. Não foram executados laboratórios Airflow/GCP.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path)
    main(parser.parse_args().saida)
