"""Monta a plataforma estática sem publicar as fontes nos artefatos do Pages."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "_site"


def main():
    # Somente esta pasta gerada pode ser substituída; nunca as fontes dos cursos.
    if OUTPUT.is_symlink() or OUTPUT.resolve().parent != ROOT:
        raise SystemExit("Destino de geração inválido.")
    if OUTPUT.exists():
        marker = OUTPUT / ".academy-generated"
        if not marker.is_file() or marker.read_text(encoding="utf-8") != "ligadokodigo_academy\n":
            raise SystemExit("A pasta _site existe sem marcador de geração. Preserve seu conteúdo antes de continuar.")
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    (OUTPUT / ".academy-generated").write_text("ligadokodigo_academy\n", encoding="utf-8")
    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy2(ROOT / "index.html", OUTPUT / "index.html")
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")
    course = ROOT / "cursos/airflow-academy"
    subprocess.run([
        sys.executable, str(course / "ferramentas/construir.py"),
        "--saida", str(OUTPUT / "cursos/airflow-academy"), "--plataforma", "../../",
    ], check=True)
    print(f"Plataforma gerada em {OUTPUT}")


if __name__ == "__main__":
    main()
