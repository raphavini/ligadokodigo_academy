"""Autoria de aulas com fontes Markdown, gabaritos e exemplos para download."""
from pathlib import Path
from html import escape
import json
import textwrap

COURSE = Path(__file__).resolve().parents[1] / "airflow-academy"


def lesson(ident, module, number, title, minutes, prerequisites, goals, body, lab,
           exercises, quiz, refs, files=None, label=None, project=False):
    catalog_path = COURSE / "curso/curso.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    source = f"curso/modulos/modulo-{module:02d}/{ident}.md"
    content = "## Objetivos de aprendizagem\n\n" + "\n".join(f"- {v}" for v in goals)
    content += f"\n\n**Pré-requisitos:** {prerequisites}\n\n" + textwrap.dedent(body).strip()
    content += "\n\n## Laboratório guiado\n\n" + textwrap.dedent(lab).strip()
    content += "\n\n## Exercícios e gabarito comentado\n\n"
    for i, (question, answer) in enumerate(exercises, 1):
        content += f"{i}. {question}\n\n<details><summary>Consultar gabarito do exercício {i}</summary><p>{escape(answer)}</p></details>\n\n"
    content += "## Quiz de consolidação\n\n"
    for i, (question, options, correct, explanation) in enumerate(quiz, 1):
        name = f"{ident}-quiz-{i}"
        content += f'<div class="quiz"><p>{i}. {escape(question)}</p>\n'
        for key, option in zip("abc", options):
            content += f'<label><input type="radio" name="{name}" value="{key}">{escape(option)}</label>\n'
        content += f'<button type="button" data-quiz-name="{name}" data-answer="{correct}" data-feedback="{name}-resultado">Verificar resposta</button><p class="feedback" id="{name}-resultado"></p></div>\n\n'
        content += f'<details><summary>Entender a resposta da questão {i}</summary><p>{escape(explanation)}</p></details>\n\n'
    content += "## Critérios de conclusão\n\n- Explique as decisões do exemplo sem consultar o código.\n- Execute o roteiro e registre o resultado esperado e a falha provocada.\n- Resolva os exercícios antes de abrir os gabaritos.\n\n"
    content += "## Referências oficiais\n\n" + "\n".join(f"- [{name}]({url})" for name, url in refs)
    content += "\n\n**Validação desta edição:** exemplos sujeitos à verificação estática descrita no relatório do curso. A disponibilidade de uma aula não comprova execução em Airflow, Composer ou GCP. Os resultados esperados do laboratório são critérios para a sua execução.\n"
    target = COURSE / source
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    for name, value in (files or {}).items():
        target = COURSE / "laboratorios" / ident / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(textwrap.dedent(value).lstrip("\n"), encoding="utf-8", newline="\n")
    item = {"id": ident, "numero": number, "modulo": module, "titulo": title, "fonte": source,
            "url": f"aulas/{ident}.html", "status": "disponivel", "formato": "markdown",
            "validacao": "Material didático novo; confira o relatório de validação e execute o laboratório no ambiente indicado.",
            "minutos": [minutes, minutes]}
    if label:
        item["rotulo"] = label
    if project:
        item["projeto"] = True
    catalog["aulas"] = [a for a in catalog["aulas"] if a["id"] != ident] + [item]
    catalog["aulas"].sort(key=lambda a: (a["modulo"], a["numero"]))
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


CORE = "https://airflow.apache.org/docs/apache-airflow/3.4.1/"
