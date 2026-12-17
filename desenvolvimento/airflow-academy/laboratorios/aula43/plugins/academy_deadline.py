import logging

def registrar_atraso(context=None, **kwargs):
    context = context or {}
    run = context.get("dag_run") or {}
    dag_id = run.get("dag_id") if isinstance(run, dict) else getattr(run, "dag_id", None)
    logging.getLogger(__name__).warning("academy_deadline_exceeded dag_id=%s", dag_id)
