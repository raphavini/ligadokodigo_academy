"""Atualiza o menu estático a partir dos planos dos módulos, sem etapa de build."""
from html import escape, unescape
from pathlib import Path
import hashlib
import os
import re

ROOT = Path(__file__).resolve().parents[1]
START = '<!-- course-navigation:start -->'
END = '<!-- course-navigation:end -->'


def update():
    css_version = hashlib.sha256((ROOT / 'assets/navigation.css').read_bytes()).hexdigest()[:12]
    modules = []
    for page in sorted((ROOT / 'modulos').glob('modulo*.html')):
        raw = page.read_text(encoding='utf-8')
        title = unescape(re.search(r'<h1>(.*?)</h1>', raw, re.S)[1])
        plan = re.search(r'<h2>Plano do módulo</h2>(.*?</ol>)', raw, re.S)[1]
        links = [(page.parent / href, unescape(label)) for href, label in
                 re.findall(r'<a href="([^"]+)">(.*?)</a>', plan, re.S)]
        modules.append((page, title, links))

    for page in sorted(ROOT.rglob('*.html')):
        raw = page.read_text(encoding='utf-8')
        if '</header>' not in raw:
            continue
        def link(target, label):
            href = Path(os.path.relpath(target, page.parent)).as_posix()
            active = ' aria-current="page"' if target.resolve() == page.resolve() else ''
            return f'<a href="{escape(href)}"{active}>{escape(label)}</a>'

        parts = [START, '<details class="course-navigation" open><summary>Módulos e aulas</summary>',
                 '<nav aria-label="Aulas por módulo">', link(ROOT / 'index.html', 'Visão geral'),
                 link(ROOT / 'modulos.html', 'Programa completo')]
        for module, title, links in modules:
            current = page.resolve() in [p.resolve() for p, _ in links] or page == module
            number = module.stem.removeprefix('modulo')
            parts.append(f'<details class="course-module"{ " open" if current else ""}><summary>{number} · {escape(title)}</summary>')
            parts.append(link(module, 'Plano do módulo'))
            parts.extend(link(target, label) for target, label in links)
            parts.append('</details>')
        parts.extend(['</nav></details>', END])
        menu = '\n'.join(parts)
        if START in raw:
            raw = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: menu, raw, flags=re.S)
        else:
            raw = raw.replace('</header>', '</header>\n<div class="course-layout">' + menu + '<div class="course-content">', 1)
            raw = raw.replace('</body>', '</div></div></body>', 1)
        script = Path(os.path.relpath(ROOT / 'assets/navigation.js', page.parent)).as_posix()
        stylesheet = Path(os.path.relpath(ROOT / 'assets/navigation.css', page.parent)).as_posix()
        css_link = f'<link rel="stylesheet" href="{stylesheet}?v={css_version}">'
        raw = re.sub(r'<link rel="stylesheet" href="[^"]*assets/navigation\.css(?:\?[^"]*)?">', '', raw)
        raw = raw.replace('</head>', css_link + '</head>', 1)
        if 'assets/navigation.js' not in raw:
            raw = raw.replace('</head>', f'<script src="{script}" defer></script></head>', 1)
        page.write_text(raw, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    update()
