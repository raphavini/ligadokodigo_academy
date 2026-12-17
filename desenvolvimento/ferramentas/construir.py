"""Ferramenta opcional dos autores: atualiza os HTMLs finais versionados."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    shutil.copy2(ROOT / "desenvolvimento/assets/analytics.js", ROOT / "assets/analytics.js")
    course = ROOT / "desenvolvimento/airflow-academy"
    subprocess.run([
        sys.executable, str(course / "ferramentas/construir.py"),
        "--saida", str(ROOT / "cursos/airflow-academy"), "--plataforma", "../../",
    ], check=True)
    print("Páginas finais atualizadas em cursos/airflow-academy. Inclua os HTMLs no commit.")


if __name__ == "__main__":
    main()
