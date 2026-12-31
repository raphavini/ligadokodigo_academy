"""Gera páginas estáticas e o livro HTML a partir das mesmas fontes Markdown."""
from __future__ import annotations

import argparse
import base64
import html
import hashlib
import json
import mimetypes
import posixpath
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from string import Template

import markdown
from narracao import enhance, book_link

ROOT = Path(__file__).resolve().parents[1]


def esc(value):
    return html.escape(str(value), quote=True)


def json_script(value):
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


def read_markdown(relative, lab_id=None):
    source = (ROOT / relative).read_text(encoding="utf-8")
    if lab_id:
        def example(match):
            name = match[1]
            folder = (ROOT / "laboratorios" / lab_id).resolve()
            path = (folder / name).resolve()
            if not path.is_relative_to(folder):
                raise ValueError("Exemplo fora do diretório da aula")
            languages = {".py": "python", ".sql": "sql", ".yml": "yaml", ".yaml": "yaml", ".sh": "bash", ".json": "json", ".toml": "toml"}
            code = path.read_text(encoding="utf-8").rstrip("\n")
            return f'\n\n**Arquivo: `{name}`**\n\n```{languages.get(path.suffix, "text")}\n{code}\n```\n\n<a class="btn alt" href="laboratorios/{lab_id}/{name}" download>Baixar {esc(name)}</a>\n\n'
        source = re.sub(r"\{\{arquivo:([\w./-]+)\}\}", example, source)
    return markdown.markdown(source, extensions=["tables", "fenced_code"])


def label(lesson):
    return lesson.get("rotulo", f"{lesson['numero']:02d}")


def duration(lessons):
    values = [a["minutos"] for a in lessons if a.get("minutos")]
    if not values:
        return "A definir"
    totals = [sum(v[i] for v in values) for i in (0, 1)]
    labels = [f"{n // 60}h{n % 60:02d}" for n in totals]
    return labels[0] if totals[0] == totals[1] else "–".join(labels)


def course_summary(catalog):
    lessons = catalog["aulas"]
    return {"aulas": len(lessons), "conteudo": duration([a for a in lessons if not a.get("projeto")]),
            "projeto": duration([a for a in lessons if a.get("projeto")]), "total": duration(lessons)}


def lesson_card(lesson):
    return f'''<a class="lesson-link" href="{lesson['url']}">
      <span class="lesson-index">{label(lesson)}</span>
      <span><strong>{esc(lesson['titulo'])}</strong><small>Teoria, prática e exercícios</small></span>
      <span aria-hidden="true">→</span></a>'''


def module_cards(catalog):
    cards = []
    for module in catalog["modulos"]:
        lessons = [a for a in catalog["aulas"] if a["modulo"] == module["numero"]]
        cards.append(f'''<a class="module module-card" href="{module['url']}">
          <span class="modnum">MÓDULO {module['numero']:02d}</span>
          <h3>{esc(module['title'])}</h3><p>{esc(module['desc'])}</p>
          <div class="modulefoot"><span>{len(lessons)} aulas disponíveis</span><span>Explorar →</span></div></a>''')
    return '<div class="grid">' + "".join(cards) + '</div>'


def module_body(module, catalog):
    lessons = [a for a in catalog["aulas"] if a["modulo"] == module["numero"]]
    planned = module.get("aulasPlanejadas", [])
    topics = "".join(f'''<li><input type="checkbox" id="{t['id']}" data-topic="{t['id']}">
      <label for="{t['id']}">{esc(t['texto'])}</label></li>''' for t in module["topicos"])
    available = "".join(lesson_card(a) for a in lessons) or '<p class="empty-state">As aulas deste módulo ainda não foram desenvolvidas. Consulte o programa abaixo.</p>'
    pending = "".join(f'<li>Aula {a["numero"]:02d} — {esc(a["titulo"])} <span class="status">Planejada</span></li>' for a in planned)
    historical = ""
    if module.get("planoOriginal"):
        historical = '<details class="panel historical"><summary>Consultar o plano original preservado</summary>' + read_markdown(module["planoOriginal"]) + '</details>'
    old_title = f'<p class="small">Título no planejamento original: {esc(module["tituloOriginal"])}.</p>' if module.get("tituloOriginal") else ""
    refs = "".join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener">Referência oficial {i}</a></li>' for i, url in enumerate(module["refs"], 1))
    return f'''<section id="{module['id']}">
      <div class="eyebrow">Módulo {module['numero']:02d}</div><h1>{esc(module['title'])}</h1>
      <p class="intro">{esc(module['desc'])}</p>{old_title}
      <div class="page-note">{len(lessons)} aulas disponíveis · carga de estudo estimada: {duration(lessons)}.
      A duração inclui leitura e prática; ajuste o ritmo ao seu ambiente e aos resultados dos exercícios.</div>
      <h2>Aulas</h2><div class="lesson-list">{available}</div>
      {('<div class="panel planned"><h2>Próximas aulas planejadas</h2><ul>' + pending + '</ul></div>') if pending else ''}
      <div class="panel module-program"><h2>Conteúdo programático</h2><ul class="topics">{topics}</ul>
      <div class="lab"><b>LABORATÓRIO PREVISTO</b><p>{esc(module['lab'])}</p></div>
      <h3>Entregável</h3><p>{esc(module['deliver'])}</p>
      <p class="small">Marque um tópico após conseguir explicá-lo ou demonstrá-lo. As marcações são uma autoavaliação.</p>
      <h3>Referências</h3><ul>{refs}</ul></div>{historical}</section>'''


def create_pages(catalog):
    pages = []
    summary = course_summary(catalog)
    for source in catalog["paginas"]:
        page = dict(source, tipo="pagina")
        body = read_markdown(page["fonte"])
        for name, value in summary.items():
            body = body.replace("{{resumo:" + name + "}}", str(value))
        if page["id"] == "inicio":
            body += '''<div class="page-note">Conteúdo dos oito módulos disponível. Estude em sequência, execute os laboratórios no ambiente indicado e registre as evidências de aprendizagem.</div>
              <div class="quick-actions"><a class="btn" href="modulos.html">Explorar módulos</a>
              <a class="btn alt" href="aulas/aula01.html">Começar pela aula 01</a>
              <a class="btn alt" href="downloads.html">Baixar curso completo</a></div>'''
            body += '<h2>Seu caminho de aprendizagem</h2>' + module_cards(catalog)
        elif page["id"] == "trilha":
            body = body.replace('<div class="grid" id="moduleGrid"></div>', module_cards(catalog))
            body += f'<p class="page-note">{len(catalog["aulas"])} aulas disponíveis, nos oito módulos. A identificação 4.1–4.6 preserva a numeração histórica das demais aulas.</p>'
        elif page["id"] == "cronograma":
            body += f'<p class="page-note">Carga total estimada: {summary["total"]}, incluindo o projeto integrador. Reserve tempo adicional para preparar ambientes cloud; a execução depende de seus recursos e permissões.</p>'
        elif page["id"] == "aberto":
            body += '<p class="page-note">O texto acima foi preservado do v27. Esta edição oferece um site com páginas separadas e uma versão HTML única na página de downloads. A licença continua pendente de definição.</p>'
        page["body"] = body
        pages.append(page)
    for module in catalog["modulos"]:
        pages.append({"id": module["id"], "titulo": module["title"], "url": module["url"], "tipo": "modulo", "modulo": module["numero"], "body": module_body(module, catalog)})
    lessons = sorted(catalog["aulas"], key=lambda a: (a["modulo"], a["numero"]))
    for i, lesson in enumerate(lessons):
        body = read_markdown(lesson["fonte"], lesson["id"])
        if lesson.get("formato") == "markdown":
            body = f'<section class="course-unit" id="{lesson["id"]}"><div class="lesson-hero"><div class="eyebrow">MÓDULO {lesson["modulo"]} · AULA {label(lesson)}</div><h2>{esc(lesson["titulo"])}</h2><div class="lesson-meta"><span>{duration([lesson])}</span><span>Airflow 3.4.1</span><span>Teoria + laboratório</span></div></div><article class="lesson-content">{body}</article></section>'
        previous = lessons[i - 1] if i else None
        following = lessons[i + 1] if i + 1 < len(lessons) else None
        navigation = '<nav class="lesson-pagination" aria-label="Navegação entre aulas">'
        if previous:
            navigation += f'<a href="{previous["url"]}"><small>← Aula anterior</small><strong>{label(previous)} · {esc(previous["titulo"])}</strong></a>'
        if following:
            navigation += f'<a href="{following["url"]}"><small>Próxima aula →</small><strong>{label(following)} · {esc(following["titulo"])}</strong></a>'
        navigation += '</nav>'
        body = f'<div class="lesson-toolbar"><a href="modulos/modulo{lesson["modulo"]:02d}.html">← Voltar ao módulo {lesson["modulo"]:02d}</a><button type="button" class="btn alt" data-action="print">Imprimir aula</button></div>' + body
        body += f'''<div class="completion panel"><label for="concluida-{lesson['id']}">
          <input id="concluida-{lesson['id']}" type="checkbox" data-lesson="{lesson['id']}"> Marcar esta aula como estudada</label>
          <p class="small">Autoavaliação pessoal. {esc(lesson['validacao'])}</p></div>''' + navigation
        pages.append(dict(lesson, tipo="aula", body=body))
    pages.append({"id": "progresso", "titulo": "Seu progresso", "url": "progresso.html", "tipo": "pagina", "body": '''
      <h1>Seu progresso</h1><p>As marcações são compartilhadas entre as páginas neste navegador e endereço.</p>
      <div class="stats"><div class="stat"><b data-progress-text>0%</b><span>Tópicos marcados</span><div class="track"><i data-progress-bar></i></div></div>
      <div class="stat"><b data-lessons-count>0 / 26</b><span>Aulas marcadas como estudadas</span></div></div>
      <section class="panel"><h2>Backup e transferência</h2><p>Exporte seu progresso antes de trocar de dispositivo, navegador ou endereço do site.
      Arquivos exportados pelo portal v27 também podem ser importados.</p>
      <div class="quick-actions"><button class="btn" data-action="export">Exportar progresso (JSON)</button>
      <button class="btn alt" data-action="import">Importar progresso (JSON)</button>
      <button class="btn alt" data-action="reset">Limpar progresso</button></div>
      <input type="file" id="progressFile" accept="application/json,.json" hidden>
      <p class="small">Use o servidor local descrito no README para compartilhar o armazenamento entre páginas.
      Ao abrir arquivos diretamente, o comportamento depende do navegador.</p></section>
      <div id="progressModules" class="grid"></div>'''})
    pages.append({"id": "downloads", "titulo": "Downloads", "url": "downloads.html", "tipo": "pagina", "body": '''
      <h1>Leve o curso com você</h1><p>O site é organizado por páginas. Para consultar todo o conteúdo em um único arquivo, baixe a edição completa.</p>
      <section class="panel"><h2>Curso completo em HTML</h2><p>Todas as aulas disponíveis, programas, quizzes e gabaritos.
      Estilos e scripts incorporados; leitura sem conexão após salvar o arquivo. Referências externas exigem internet.</p>
      <a class="btn" href="downloads/airflow-academy-completo.html" download>Baixar HTML único</a>
      <p><a href="downloads/airflow-academy-completo.html">Abrir a versão completa</a></p></section>
      <p class="page-note">O download e o site são gerados das mesmas fontes. Os exemplos passaram por verificações estáticas e testes de regras isoladas; a execução dos laboratórios em Airflow e GCP ainda precisa ser validada.</p>'''})
    for page in pages:
        page["body"] = page["body"].replace('0 / 26', '0 / ' + str(len(lessons)))
    return pages


class Ids(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.ids.extend(value for key, value in attrs if key == "id")


def interactive_markup(body):
    def quiz(match):
        return f'data-quiz-name="{match[1]}" data-answer="{match[2]}" data-feedback="{match[3]}"'
    body = re.sub(r'''onclick="check(?:Quiz|A\d+)\('([^']+)','([^']+)','([^']+)'\)"''', quiz, body)
    body = body.replace('onclick="window.print()"', 'data-action="print"')
    return body


def rewrite_links(body, current_url, anchors, page_routes, book=False):
    if book:
        body = book_link(body)
        # O livro mantém a leitura offline sem incorporar arquivos de mídia.
        body = re.sub(r'<audio\b[^>]*class="lesson-podcast-player"[^>]*>.*?</audio>',
                      '<p class="small">Para ouvir este complemento, use o link de download abaixo. O áudio não está incorporado ao HTML único; o download exige conexão.</p>',
                      body, flags=re.S)
        body = re.sub(r'<iframe\b[^>]*class="lesson-video-player"[^>]*>.*?</iframe>',
                      '<p class="small">Para assistir a este complemento, use o link do YouTube abaixo. A reprodução exige conexão; o vídeo não está incorporado ao HTML único.</p>',
                      body, flags=re.S)
    def replace(match):
        target = html.unescape(match[2])
        if target.startswith("#"):
            anchor = target[1:]
            if anchor in anchors:
                owner = anchors[anchor]
                target = "#" + anchor if book or owner == current_url else owner + "#" + anchor
            elif target not in ("",):
                raise ValueError(f"Âncora desconhecida em {current_url}: {target}")
        elif book and target.startswith("laboratorios/"):
            target = "../" + target
        elif book and target.startswith("assets/ilustracoes/") and match[1].startswith("<img"):
            resource = ROOT / "portal" / target
            mime = mimetypes.guess_type(resource.name)[0] or "image/png"
            target = f"data:{mime};base64," + base64.b64encode(resource.read_bytes()).decode("ascii")
        elif book and target.startswith(("assets/podcasts/", "assets/videos/", "assets/ilustracoes/")):
            target = "https://academy.ligadokodigo.com.br/cursos/airflow-academy/" + target
        elif target.split("#", 1)[0] in page_routes:
            path, _, fragment = target.partition("#")
            if book:
                target = "#" + (fragment or "pagina-" + page_routes[path])
        if not book and not re.match(r"(?:[a-zA-Z][\w+.-]*:|//|#)", target):
            path, sep, fragment = target.partition("#")
            target = posixpath.relpath(path, posixpath.dirname(current_url) or ".") + (sep + fragment if sep else "")
        return f'{match[1]}{esc(target)}{match[3]}'
    return re.sub(r'(<(?:a|audio|video|source|img)\b[^>]*?\b(?:href|src)=")([^"]*)(")', replace, body)


def material_navigation(body, lesson_id):
    """Cria atalhos estáticos somente para os complementos presentes na aula."""
    def plain(text):
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()

    icons = {
        "Narração": '<path d="M4 14v-3a8 8 0 0 1 16 0v3M4 12h3v8H4zM17 12h3v8h-3z"/>',
        "Vídeo": '<path d="m9 6 9 6-9 6Z"/>',
        "Podcast": '<path d="M4 14v-3a8 8 0 0 1 16 0v3M4 12h3v8H4zM17 12h3v8h-3z"/>',
        "Infográfico": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m3 16 5-5 5 5 3-3 5 5"/>',
    }
    resources = []
    for kind, suffix in (("Narração", "narracao"), ("Vídeo", "video"), ("Podcast", "podcast")):
        anchor = lesson_id + "-" + suffix
        section = re.search(r'<section\b[^>]*\bid="' + re.escape(anchor) + r'"[^>]*>(.*?)</section>', body, re.S)
        if section:
            duration = re.search(r'Duração aproximada:\s*([^<·]+)', section[1])
            resources.append((anchor, kind, duration[1].strip() if duration else "Complemento da aula"))
    for figure in re.finditer(r'<figure class="lesson-figure" id="([^"]+)"[^>]*>(.*?)</figure>', body, re.S):
        title = re.search(r'<h[2-4][^>]*>(.*?)</h[2-4]>', figure[2], re.S)
        resources.append((figure[1], "Infográfico", plain(title[1]) if title else "Diagrama do pipeline"))
    if not resources:
        return body

    def links():
        result = []
        for anchor, kind, detail in resources:
            icon = '<svg class="resource-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + icons[kind] + '</svg>'
            result.append(f'<a href="#{esc(anchor)}">{icon}<span><strong>{kind}</strong><small>{esc(detail)}</small></span></a>')
        return "".join(result)

    top = (f'<nav class="lesson-resources" id="{lesson_id}-materiais" aria-label="Materiais de apoio da aula">'
           '<p><b>Materiais de apoio</b><span>Escolha um complemento para revisar ou aprofundar a aula.</span></p>'
           '<div class="resource-links">' + links() + '</div></nav>')
    side = ('<nav class="lesson-resource-menu" aria-label="Atalhos de materiais de apoio">'
            '<h3>Materiais de apoio</h3>' + links() + '</nav>')
    assert '<div class="lesson-layout">' in body and '<aside class="lesson-aside">' in body
    body = body.replace('<div class="lesson-layout">', top + '\n <div class="lesson-layout">', 1)
    body = body.replace('<aside class="lesson-aside">', '<aside class="lesson-aside">' + side, 1)
    return body + f'<p class="resource-return"><a href="#{lesson_id}-materiais">↑ Voltar aos materiais de apoio</a></p>'


def sidebar(catalog, pages, current):
    menu_ids = [p["id"] for p in catalog["paginas"]] + ["progresso", "downloads"]
    links = []
    for page in pages:
        if page["id"] in menu_ids:
            active = ' class="active" aria-current="page"' if page["id"] == current["id"] else ""
            links.append(f'<a href="{page["url"]}"{active}>{esc(page["titulo"])}</a>')
    result = '<nav class="nav primary-nav" aria-label="Curso">' + "".join(links) + '</nav><div class="navlabel">Programa</div>'
    for module in catalog["modulos"]:
        lessons = [a for a in catalog["aulas"] if a["modulo"] == module["numero"]]
        opened = " open" if current.get("modulo") == module["numero"] else ""
        result += f'<details class="nav-module"{opened}><summary>{module["numero"]:02d} · {esc(module["title"])}</summary><nav class="nav" aria-label="Módulo {module["numero"]}">'
        active = ' class="active" aria-current="page"' if current["id"] == module["id"] else ""
        result += f'<a href="{module["url"]}"{active}>Plano e aulas do módulo</a>'
        for lesson in lessons:
            active = ' class="active" aria-current="page"' if current["id"] == lesson["id"] else ""
            result += f'<a href="{lesson["url"]}"{active}><span class="n">{label(lesson)}</span>{esc(lesson["titulo"])}</a>'
        result += '</nav></details>'
    result += '<div class="sidebox"><b>Seu progresso</b><p><span data-progress-text>0%</span> dos tópicos marcados</p><div class="track"><i data-progress-bar></i></div><a href="progresso.html">Gerenciar e exportar →</a></div>'
    return result


def build(output, plataforma=None):
    catalog = json.loads((ROOT / "curso/curso.json").read_text(encoding="utf-8"))
    pages = create_pages(catalog)
    narrations = {lesson: json.loads(path.read_text(encoding="utf-8"))
                  for lesson in ('aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08')
                  if (path := ROOT / f"curso/narracoes/{lesson}.json").exists()}
    for page in pages:
        if page['id'] in narrations:
            page['body'] = enhance(page['body'], narrations[page['id']])
    for page in pages:
        if page["tipo"] == "aula":
            page["body"] = material_navigation(page["body"], page["id"])
    anchors = {}
    for page in pages:
        for anchor in Ids(page["body"]).ids:
            if anchor in anchors:
                raise ValueError(f"ID duplicado entre fontes: {anchor}")
            anchors[anchor] = page["url"]
    routes = {p["url"]: p["id"] for p in pages}
    # Os placeholders do v27 agora levam a páginas construídas estaticamente.
    anchors.update({"moduleGrid": "modulos.html", "moduleDetails": "modulos.html"})
    template = Template((ROOT / "portal/templates/pagina.html").read_text(encoding="utf-8"))
    css = "\n".join((ROOT / f"portal/assets/{name}").read_text(encoding="utf-8") for name in ("original.css", "portal.css", "brand.css"))
    logo_data = "data:image/png;base64," + base64.b64encode((ROOT / "portal/assets/logo-liga-do-kodigo.png").read_bytes()).decode("ascii")
    js = (ROOT / "portal/assets/app.js").read_text(encoding="utf-8")
    portal_version = hashlib.sha256((js + css).encode("utf-8")).hexdigest()[:12]
    narration_version = hashlib.sha256(b''.join((ROOT / ('portal/assets/' + name)).read_bytes() for name in ('narracao.js', 'narracao.css'))).hexdigest()[:12]
    progress_catalog = {
        "topics": [dict(t, module=m["numero"]) for m in catalog["modulos"] for t in m["topicos"]],
        "lessons": [a["id"] for a in catalog["aulas"]],
        "modules": [{"id": m["numero"], "title": m["title"], "url": m["url"]} for m in catalog["modulos"]],
        "anchors": anchors,
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copytree(ROOT / "portal/assets", output / "assets", dirs_exist_ok=True)
    shutil.copy2(ROOT.parent / "assets/analytics.js", output / "assets/analytics.js")
    if (ROOT / "laboratorios").exists():
        shutil.copytree(ROOT / "laboratorios", output / "laboratorios", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def render(page, body, book=False):
        nav = rewrite_links(sidebar(catalog, pages, page), page["url"], anchors, routes, book)
        prefix = posixpath.relpath(".", posixpath.dirname(page["url"]) or ".")
        prefix = "" if prefix == "." else prefix + "/"
        data = dict(progress_catalog, pageId=page["id"], book=book)
        rendered = template.substitute(
            title=esc(page["titulo"]), sidebar=nav, body=body,
            styles=f'<style>{css}</style>' if book else f'<link rel="stylesheet" href="{prefix}assets/original.css"><link rel="stylesheet" href="{prefix}assets/portal.css?v={portal_version}"><link rel="stylesheet" href="{prefix}assets/brand.css">' + (f'<link rel="stylesheet" href="{prefix}assets/narracao.css?v={narration_version}">' if page['id'] in narrations else ''),
            script=f'<script>{js}</script>' if book else f'<script src="{prefix}assets/app.js?v={portal_version}" defer></script>' + (f'<script src="{prefix}assets/narracao.js?v={narration_version}" defer></script>' if page['id'] in narrations else ''),
            analytics="" if book else f'  <script src="{prefix}assets/analytics.js" defer></script>\n',
            data=json_script(data), home="#pagina-inicio" if book else prefix + "index.html",
            breadcrumb=esc(page["titulo"]), body_class="book" if book else "", page_id=esc(page["id"]),
            platform_link=(f'<a class="academy-home" href="{esc(prefix + plataforma + "index.html")}">← Liga do Kódigo Academy</a>' if plataforma and not book else ""),
            logo=logo_data if book else prefix + "assets/logo-liga-do-kodigo.png",
        )
        # Limpa linhas vazias do layout sem tocar nos espaços dos exemplos de código.
        fragments = re.split(r"(<pre\b[^>]*>.*?</pre>)", rendered, flags=re.S)
        return "".join(part if i % 2 else re.sub(r"(?m)^[ \t]+$", "", part) for i, part in enumerate(fragments))

    for page in pages:
        body = rewrite_links(interactive_markup(page["body"]), page["url"], anchors, routes)
        target = output / page["url"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, body), encoding="utf-8", newline="\n")
    book_sections = []
    # Menu, seguido de cada módulo e suas aulas, em ordem didática.
    ordered = [p for p in pages if p["id"] in [v["id"] for v in catalog["paginas"]]]
    for module in catalog["modulos"]:
        ordered.extend(p for p in pages if p["id"] == module["id"])
        ordered.extend(p for p in pages if p["tipo"] == "aula" and p["modulo"] == module["numero"])
    ordered.extend(p for p in pages if p["id"] in ("progresso", "downloads"))
    for page in ordered:
        body = rewrite_links(interactive_markup(page["body"]), page["url"], anchors, routes, book=True)
        # A edição única não depende de um segundo arquivo de download.
        body = body.replace('href="downloads/airflow-academy-completo.html" download', 'href="#pagina-inicio"').replace('href="downloads/airflow-academy-completo.html"', 'href="#pagina-inicio"')
        book_sections.append(f'<article class="book-page" id="pagina-{page["id"]}" data-page-id="{page["id"]}">{body}</article>')
    book_page = {"id": "livro", "titulo": "Curso completo", "url": "downloads/airflow-academy-completo.html"}
    book_path = output / book_page["url"]
    book_path.parent.mkdir(exist_ok=True)
    book_path.write_text(render(book_page, "\n".join(book_sections), book=True), encoding="utf-8", newline="\n")
    print(f"Geradas {len(pages)} páginas + HTML único em {output}")
    return pages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=ROOT / "dist")
    parser.add_argument("--plataforma", help="Caminho relativo da raiz do curso até a plataforma, com barra final.")
    args = parser.parse_args()
    build(args.saida.resolve(), args.plataforma)
