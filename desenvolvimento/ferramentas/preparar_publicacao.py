"""Copia o site já pronto para o artefato interno do Pages, sem gerar páginas."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
DESTINATION = ROOT / "_publicacao"


def main():
    DESTINATION.mkdir(exist_ok=True)
    for name in ("index.html", ".nojekyll"):
        shutil.copy2(ROOT / name, DESTINATION / name)
    for name in ("assets", "cursos"):
        shutil.copytree(ROOT / name, DESTINATION / name, dirs_exist_ok=True)
    print("Arquivos prontos copiados para o artefato do Pages; nenhuma página foi gerada.")


if __name__ == "__main__":
    main()
