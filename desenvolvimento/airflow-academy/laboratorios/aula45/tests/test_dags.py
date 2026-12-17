"""Executar com pytest no ambiente Airflow, separado dos testes puros unittest."""
from pathlib import Path
import sys


def test_grafo_do_projeto():
    from airflow.models.dagbag import DagBag
    folder = Path(__file__).resolve().parents[1] / "dags"
    sys.path.insert(0, str(folder))
    bag = DagBag(dag_folder=str(folder), include_examples=False)
    assert not bag.import_errors, bag.import_errors
    assert "academy_projeto_vendas" in bag.dags
    dag = bag.dags["academy_projeto_vendas"]
    assert dag.max_active_runs == 1
    assert dag.catchup is False
    assert dag.task_dict["validar_gold"].upstream_task_ids == {"publicar_gold"}
    assert dag.task_dict["publicar_gold"].upstream_task_ids == {"carregar_staging"}
