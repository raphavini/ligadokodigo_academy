"""Importação inicial e conservadora do v27. Não sobrescreve fontes existentes."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "airflow_academy_modulo6_aula31_v27.html"


class Sections(HTMLParser):
    """Localiza sections sem reserializar os exemplos de código."""

    def __init__(self, source: str):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.offsets = [0]
        self.offsets.extend(m.end() for m in re.finditer("\n", source))
        self.stack = []
        self.sections = {}
        self.feed(source)

    def position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            self.stack.append((dict(attrs).get("id"), self.position()))

    def handle_endtag(self, tag):
        if tag == "section" and self.stack:
            ident, start = self.stack.pop()
            if ident:
                self.sections[ident] = self.source[start:self.position() + len("</section>")]


def plain(value):
    return unescape(re.sub(r"<[^>]*>", "", value)).strip()


def write_new(relative, value):
    path = ROOT / relative
    if path.exists():
        raise FileExistsError(f"Fonte já existe: {path}. A migração é executada uma única vez.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def main():
    if (ROOT / "curso/curso.json").exists():
        raise SystemExit("Migração já realizada; use ferramentas/construir.py para gerar novamente.")
    source = ORIGINAL.read_text(encoding="utf-8")
    sections = Sections(source).sections
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, re.S)
    modules_literal = next(s for s in scripts if "const modules=" in s).split("const key=", 1)[0]
    result = subprocess.run(
        ["node", "-e", modules_literal + "\nprocess.stdout.write(JSON.stringify(modules));"],
        capture_output=True, check=True, text=True, encoding="utf-8",
    )
    modules = json.loads(result.stdout)
    lessons = []
    for ident, fragment in sorted(sections.items()):
        if not re.fullmatch(r"aula\d+", ident):
            continue
        number = int(ident[4:])
        module = 1 if number <= 6 else 2 if number <= 13 else 3 if number <= 19 else 5 if number <= 26 else 6
        title = plain(re.search(r"<h2[^>]*>(.*?)</h2>", fragment, re.S)[1])
        # Scripts são substituídos pelo componente de quiz compartilhado.
        fragment = re.sub(r"<script\b[^>]*>.*?</script>", "", fragment, flags=re.S)
        relative = f"curso/modulos/modulo-{module:02d}/{ident}.md"
        write_new(relative, f"<!-- Fonte migrada do v27; HTML preservado para fidelidade. -->\n\n{fragment}\n")
        meta = re.search(r'class="lesson-meta">(.*?)</div>', fragment, re.S)[1]
        duration = re.search(r"(\d+)(?:[–-](\d+))? minutos", plain(meta))
        lessons.append({
            "id": ident, "numero": number, "modulo": module, "titulo": title,
            "fonte": relative, "url": f"aulas/{ident}.html", "status": "disponivel",
            "validacao": "Conteúdo migrado; laboratório não executado nesta entrega.",
            "minutos": [int(duration[1]), int(duration[2] or duration[1])] if duration else None,
        })
    for i, module in enumerate(modules, 1):
        module["id"] = f"mod{i}"
        module["numero"] = i
        module["url"] = f"modulos/modulo{i:02d}.html"
        module["topicos"] = [
            {"id": f"m{i:02d}-t{j+1:02d}", "texto": topic, "chaveAntiga": f"{i-1}-{j}"}
            for j, topic in enumerate(module.pop("topics"))
        ]
        if i == 6:
            module["tituloOriginal"] = module["title"]
            module["title"] = "Segurança, governança e ambientes"
        plan = f"modulo{i}-aulas"
        if plan in sections:
            relative = f"curso/modulos/modulo-{i:02d}/planejamento-original.md"
            write_new(relative, sections[plan] + "\n")
            module["planoOriginal"] = relative
        if i == 3:
            module["aulasPlanejadas"] = [
                {"numero": n, "titulo": t} for n, t in [
                    (15, "Branching, Trigger Rules e Task Groups"), (16, "Dynamic Task Mapping"),
                    (17, "Sensors, deferrable operators e espera eficiente"),
                    (18, "Orquestração orientada a dados: Datasets 2.x e Assets 3.x"),
                    (19, "Desenho de workflows resilientes e reutilizáveis"),
                ]
            ]
        elif i == 6:
            module["aulasPlanejadas"] = [
                {"numero": 32, "titulo": "Ambientes, configuração e segregação dev/homologação/produção"},
                {"numero": 33, "titulo": "Laboratório integrado — implantação segura no GCP"},
            ]

    def between(a, b):
        return source[source.index(a):source.index(b)].strip()

    overview = between('<section class="hero" id="inicio">', '<div class="head" id="trilha">')
    pages = [
        ("inicio", "Visão geral", "index.html", overview),
        ("trilha", "Módulos e aulas", "modulos.html", between('<div class="head" id="trilha">', '<div class="head" id="cronograma">')),
        ("cronograma", "Cronograma", "cronograma.html", between('<div class="head" id="cronograma">', '<div class="head" id="projeto">')),
        ("projeto", "Projeto integrador", "projeto.html", between('<div class="head" id="projeto">', '<div class="head" id="recursos">')),
        ("recursos", "Documentação e referências", "referencias.html", between('<div class="head" id="recursos">', '<div class="head" id="aberto">')),
        ("aberto", "Sobre o curso aberto", "curso-aberto.html", between('<div class="head" id="aberto">', '<div id="moduleDetails">')),
    ]
    menu = []
    for ident, title, url, fragment in pages:
        relative = f"curso/paginas/{ident}.md"
        write_new(relative, fragment + "\n")
        menu.append({"id": ident, "titulo": title, "url": url, "fonte": relative})
    catalog = {"titulo": "Airflow Academy", "versao": 1, "airflow": "3.4.1", "paginas": menu, "modulos": modules, "aulas": lessons}
    write_new("curso/curso.json", json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")
    css = re.search(r"<style[^>]*>(.*?)</style>", source, re.S)[1]
    # O menu lateral é o único elemento que recebe os estilos globais antigos de aside.
    css = re.sub(r"(?<![\w.-])aside(?=\{|,)", "#sidebar", css)
    write_new("portal/assets/original.css", css.strip() + "\n")
    write_new("planejamento/inventario-migracao.json", json.dumps({
        "original": ORIGINAL.name,
        "sha256": hashlib.sha256(ORIGINAL.read_bytes()).hexdigest(),
        "aulas": [{"id": a["id"], "fonte": a["fonte"], "url": a["url"]} for a in lessons],
        "totalAulas": len(lessons), "totalModulos": len(modules),
        "observacao": "Preservação editorial; não representa execução de laboratórios.",
    }, ensure_ascii=False, indent=2) + "\n")
    print(f"Migradas {len(lessons)} aulas, {len(menu)} páginas do menu e {len(modules)} módulos.")


if __name__ == "__main__":
    main()
