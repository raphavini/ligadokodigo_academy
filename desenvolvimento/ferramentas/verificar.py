"""Valida as páginas prontas do repositório, sem gerar o site."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import json
from urllib.parse import unquote, urlsplit
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.ids = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])


def main():
    public_files = [SITE / "index.html", *(SITE / "cursos").rglob("*.html")]
    documents = {p.resolve(): Page(p.read_text(encoding="utf-8")) for p in public_files}
    catalog_path = ROOT / "desenvolvimento/airflow-academy/curso/curso.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    # O catálogo descreve apenas o Airflow; outros cursos também entram nas
    # verificações de links abaixo, mas não nesta contagem de preservação.
    airflow_site = SITE / "cursos/airflow-academy"
    airflow_pages = sum(path.is_relative_to(airflow_site) for path in documents)
    expected_airflow_pages = len(catalog["aulas"]) + len(catalog["modulos"]) + len(catalog["paginas"]) + 3
    assert airflow_pages == expected_airflow_pages, ("airflow-academy", airflow_pages, expected_airflow_pages)
    for path, page in documents.items():
        assert all(n == 1 for n in Counter(page.ids).values()), (path, "IDs duplicados")
        for link in page.links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            assert not parsed.path.startswith("/"), (path, "Caminho absoluto quebra o subdiretório do Pages", link)
            target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
            assert target.is_relative_to(SITE), (path, "Link escapa do site", link)
            if target.is_dir():
                target /= "index.html"
            assert target.is_file(), (path, "Destino não existe", link)
            if parsed.fragment and target in documents:
                assert unquote(parsed.fragment) in documents[target].ids, (path, "Âncora não existe", link)
    for path in (SITE / "cursos/airflow-academy").rglob("*"):
        if path.is_file():
            if path.suffix in (".py", ".md", ".pyc"):
                assert path.is_relative_to(SITE / "cursos/airflow-academy/laboratorios") and path.suffix != ".pyc", (path, "Fonte fora da área de exemplos para download")
    course = ROOT / "desenvolvimento/airflow-academy"
    subprocess.run([sys.executable, str(course / "verificacoes/verificar_site.py"), "--saida", str(SITE / "cursos/airflow-academy")], check=True)
    subprocess.run(["node", "--test", str(course / "verificacoes/progresso.test.cjs")], check=True)
    subprocess.run([sys.executable, str(course / "verificacoes/test_narracao.py")], check=True)
    subprocess.run([sys.executable, str(course / "verificacoes/test_aula05.py")], check=True)
    subprocess.run(["node", "--test", str(course / "verificacoes/narracao.test.cjs")], check=True)
    subprocess.run(["node", "--test", str(ROOT / "desenvolvimento/verificacoes/analytics.test.cjs")], check=True)
    for folder in (course / "laboratorios/aula45/tests", course / "laboratorios/m04-a02"):
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(folder), "-p", "test_*.py"], check=True)
    print(f"OK: {len(documents)} HTMLs prontos, caminhos relativos e exemplos para download.")


if __name__ == "__main__":
    main()
