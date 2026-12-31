"""Seleção e marcação das narrações autorizadas, sem reescrever o texto das aulas."""
from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser


@dataclass
class Node:
    tag: str
    attrs: dict
    start: int
    open_end: int
    end: int = 0
    parts: list = field(default_factory=list)

    @property
    def children(self):
        return [part for part in self.parts if isinstance(part, Node)]

    def text(self):
        return re.sub(r"\s+", " ", " ".join(part.text() if isinstance(part, Node) else part for part in self.parts)).strip()

    def find(self, tag=None, cls=None, id=None):
        if (tag is None or self.tag == tag) and (cls is None or cls in self.attrs.get('class', '').split()) and (id is None or self.attrs.get('id') == id):
            return self
        for child in self.children:
            found = child.find(tag, cls, id)
            if found:
                return found
        return None


class Tree(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.lines = [0]
        self.lines.extend(m.end() for m in re.finditer('\n', source))
        self.root = Node('document', {}, 0, 0, len(source))
        self.stack = [self.root]
        self.feed(source)

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self.source_offset()
        node = Node(tag, dict(attrs), start, start + len(self.get_starttag_text()))
        self.stack[-1].parts.append(node)
        if tag in self.VOID:
            node.end = node.open_end
        else:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.stack[-1].end = self.source_offset() + len(self.get_starttag_text())
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                end = self.source.find('>', self.source_offset()) + 1
                for node in self.stack[index:]:
                    node.end = end
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].parts.append(data)


def sha(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


SECTIONS = {'aula01': (*range(1, 9), 11), 'aula02': (*range(1, 12), 14), 'aula03': (*range(1, 9), 11), 'aula04': (*range(1, 10), 12), 'aula05': (*range(1, 12), 14), 'aula06': (*range(1, 15), 17), 'aula07': (*range(1, 9), 10, 13), 'aula08': (*range(1, 11), 14)}


def select_lesson(source, lesson):
    """Recorte editorial explícito por aula; exercícios e quizzes ficam de fora."""
    if lesson not in SECTIONS:
        raise ValueError('Aula sem recorte editorial de narração: ' + lesson)
    tree = Tree(source)
    unit = tree.root.find(id=lesson)
    if not unit:
        raise ValueError('Aula não encontrada: ' + lesson)
    article = unit.find(tag='article', cls='lesson-content')
    hero = unit.find(cls='lesson-hero')
    blocks = []
    section = 'Apresentação'

    def add(node, kind='text', text=None):
        value = node.text() if text is None else text
        if not value:
            return
        blocks.append({
            'id': f'{lesson}-voz-{len(blocks) + 1:03d}',
            'section': section,
            'kind': kind,
            'text': value,
            'tag': node.tag,
            'offset': node.start - unit.start,
            'html_sha256': sha(source[node.start:node.end]),
        })

    for node in hero.children:
        if node.tag in ('h2', 'p'):
            add(node)

    def walk(node):
        classes = node.attrs.get('class', '').split()
        if node.tag == 'figure':
            details = node.find(tag='details')
            if details:
                def describe(child):
                    if child.tag == 'summary':
                        return ''
                    if child.tag == 'pre' or set(child.attrs.get('class', '').split()) & {'codebox', 'code-block'}:
                        return 'Esta figura também contém um exemplo textual de código ou diagrama. Consulte-o na página.'
                    if child.tag in ('p', 'li'):
                        return child.text()
                    return ' '.join(filter(None, (describe(part) for part in child.children)))
                description = ' '.join(filter(None, (describe(child) for child in details.children)))
                if lesson in ('aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'):
                    caption = node.find(tag='figcaption')
                    prose = ' '.join(child.text() for child in caption.children if child.tag == 'p' and not child.find(tag='a')) if caption else ''
                    description = (prose + ' ' + description).strip()
            else:
                caption = node.find(tag='figcaption')
                description = ' '.join(child.text() for child in caption.children if child.tag == 'p' and not child.find(tag='a')) if caption else ''
                image = node.find(tag='img')
                description = description or (image.attrs.get('alt', '') if image else '')
            add(node, 'figure', description or 'Há uma imagem nesta seção. Consulte-a na página.')
        elif lesson == 'aula05' and set(classes) & {'callout', 'keybox'}:
            # Boxes de troubleshooting contêm comandos: anunciar/pular cada bloco de código.
            for child in node.children:
                if child.tag in ('b', 'strong'):
                    add(child)
                else:
                    walk(child)
        elif lesson in ('aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08') and set(classes) & {'callout', 'keybox'}:
            add(node)
        elif lesson in ('aula04', 'aula05', 'aula06', 'aula07', 'aula08') and 'compare-card' in classes:
            for child in node.children:
                if child.tag in ('b', 'strong'):
                    add(child)
                else:
                    walk(child)
        elif node.tag == 'table':
            caption = node.find(tag='caption')
            add(node, 'table', caption.text() if caption else 'Há uma tabela nesta seção. Consulte-a na página.')
        elif node.tag == 'pre' or set(classes) & {'codebox', 'code-block'}:
            add(node, 'code', 'Esta seção contém um exemplo de código. Consulte-o na página.')
        elif node.tag in ('p', 'li', 'h4'):
            add(node)
        elif node.tag not in ('script', 'style', 'input', 'button', 'audio', 'iframe'):
            for child in node.children:
                walk(child)

    allowed = False
    for node in article.children:
        if node.tag == 'h3':
            match = re.match(r'(\d+)\.', node.text())
            number = int(match[1]) if match else 0
            allowed = number in SECTIONS[lesson]
            section = node.text()
            if allowed:
                add(node)
        elif allowed:
            if lesson in ('aula05', 'aula06', 'aula07', 'aula08') and section.startswith({'aula05': '14.', 'aula06': '17.', 'aula07': '13.', 'aula08': '14.'}[lesson]) and node.tag == 'ul' and node.children and all(child.find(tag='a') for child in node.children):
                continue  # Lista de referências separada do resumo, sob o mesmo título.
            walk(node)
    fingerprint = source[unit.start:unit.end]
    if lesson in ('aula05', 'aula06', 'aula07', 'aula08'):
        figure = tree.root.find(tag='figure', id=lesson + '-revisao-visual')
        if not figure:
            raise ValueError('Infográfico ausente: ' + lesson)
        section = {'aula05': 'Revisão visual: ambiente local com Docker Compose', 'aula06': 'Revisão visual: sua primeira DAG e boas práticas', 'aula07': 'Revisão visual: organização e arquitetura de projetos', 'aula08': 'Revisão visual: TaskFlow API em profundidade'}[lesson]
        walk(figure)
        fingerprint += source[figure.start:figure.end]
    return {'lesson': lesson, 'source_sha256': sha(fingerprint), 'blocks': blocks}


def select_aula01(source):
    return select_lesson(source, 'aula01')


def annotate(source, spec):
    tree = Tree(source)
    unit = tree.root.find(id=spec['lesson'])
    if not unit or select_lesson(source, spec['lesson'])['source_sha256'] != spec['source_sha256']:
        raise ValueError(f'O conteúdo de {spec["lesson"]} mudou. Revise o roteiro e regenere a narração antes de publicar.')
    nodes = {}
    def index_nodes(node):
        nodes[node.start] = node
        for child in node.children:
            index_nodes(child)
    index_nodes(tree.root)
    edits = []
    for block in spec['blocks']:
        start = unit.start + block['offset']
        node = nodes.get(start)
        if not node or node.tag != block['tag'] or sha(source[node.start:node.end]) != block['html_sha256']:
            raise ValueError('Alvo de narração incompatível: ' + block['id'])
        close = source.find('>', start)
        edits.append((close, f' data-narration-block="{html.escape(block["id"], quote=True)}"'))
    for offset, attribute in sorted(edits, reverse=True):
        source = source[:offset] + attribute + source[offset:]
    return source


def panel(spec):
    lesson = spec['lesson']
    number = lesson.removeprefix('aula')
    url = html.escape(spec['audio_url'], quote=True)
    minutes, seconds = divmod(round(spec['duration']), 60)
    data = {key: spec[key] for key in ('lesson', 'revision', 'duration')}
    # Hashes e offsets só servem ao gerador; não expor detalhes editoriais no player.
    data['blocks'] = [{key: block[key] for key in ('id', 'section', 'kind', 'text', 'start', 'end')} for block in spec['blocks']]
    encoded = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<section class="lesson-narration" id="{lesson}-narracao" aria-labelledby="{lesson}-narracao-titulo">
 <div class="eyebrow">Ouvir e acompanhar · Aula {number}</div>
 <h2 id="{lesson}-narracao-titulo">Ouvir o texto da aula</h2>
 <p>Narração por inteligência artificial · Voz {html.escape(spec['voice_label'])} · {minutes} min {seconds:02d} s · Versão para validação.</p>
 <p class="small">Explicações da aula, com as descrições das figuras. Exercícios e respostas ficam para consulta na página.</p>
 <audio id="{lesson}-narrationAudio" controls preload="none" aria-label="Narração do texto da aula {number}"><source src="{url}" type="audio/mpeg">Seu navegador não reproduz áudio. Use o link para baixar a narração.</audio>
 <div class="narration-controls" hidden>
  <button type="button" class="btn" data-narration-action="continue">Ouvir do início</button>
  <button type="button" class="btn alt" data-narration-action="restart">Recomeçar</button>
  <button type="button" class="btn alt" data-narration-action="previous">Trecho anterior</button>
  <button type="button" class="btn alt" data-narration-action="next">Próximo trecho</button>
  <button type="button" class="btn alt" data-narration-action="stop">Parar</button>
  <label>Velocidade <select id="{lesson}-narrationRate" aria-label="Velocidade da narração"><option value="0.75">0,75×</option><option value="1" selected>1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option><option value="2">2×</option></select></label>
  <label><input type="checkbox" id="{lesson}-narrationFollow"> Acompanhar rolagem</label>
  <label>Ir para a seção <select id="{lesson}-narrationSection" aria-label="Seção da narração"></select></label>
 </div>
 <p id="{lesson}-narrationStatus" class="small" role="status" aria-live="polite">Áudio pronto para reprodução.</p>
 <div class="narration-current" hidden><b>Trecho em leitura</b><p id="{lesson}-narrationCurrentText"></p></div>
 <p><a class="btn alt" href="{url}" download target="_blank" rel="noopener">Baixar narração da aula {number} (.mp3)</a></p>
 <p class="small">O áudio é carregado da hospedagem. A posição fica neste navegador; a conclusão da aula continua sendo sua autoavaliação.</p>
</section><script id="{lesson}-narration-data" type="application/json" data-narration>{encoded}</script>'''


def enhance(source, spec):
    annotated = annotate(source, spec)
    return annotated.replace('<div class="lesson-layout">', panel(spec) + '\n <div class="lesson-layout">', 1)


def book_link(source):
    def link(match):
        audio = re.search(r'<source src="([^"]+)"', match[0])
        lesson = re.search(r'id="(aula\d+)-narracao"', match[0])[1]
        number = lesson.removeprefix('aula')
        return (f'<section class="lesson-narration-download" id="{lesson}-narracao"><h2>Ouvir o texto da aula {number}</h2>'
                f'<p><a href="{audio[1]}" download target="_blank" rel="noopener">Ouvir ou baixar a narração (.mp3)</a>. A reprodução exige conexão; o áudio não está incorporado a este arquivo.</p></section>')
    return re.sub(r'<section class="lesson-narration".*?</section><script id="aula\d+-narration-data".*?</script>', link, source, flags=re.S)
