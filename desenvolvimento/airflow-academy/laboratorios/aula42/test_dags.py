from airflow.models.dagbag import DagBag

def test_dags_sao_importaveis():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert not bag.import_errors, bag.import_errors
    assert bag.dags, "Nenhuma DAG encontrada: confira o diretorio de entrega"
    for dag in bag.dags.values():
        assert dag.catchup is False, f"Revisar politica de catchup: {dag.dag_id}"
        assert dag.task_dict, f"DAG vazia: {dag.dag_id}"
