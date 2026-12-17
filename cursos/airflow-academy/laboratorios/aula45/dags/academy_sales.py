"""Regras puras do projeto. Não importa Airflow nem clientes cloud."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def instant(value):
    if not isinstance(value, str):
        raise ValueError("Timestamp precisa ser string ISO 8601")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("Timestamp invalido") from error
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("Timestamp sem fuso")
    return result.astimezone(timezone.utc)


def window_bounds(start, end):
    start, end = instant(start), instant(end)
    if not 0 < (end - start).total_seconds() <= 86400:
        raise ValueError("A janela precisa ser positiva e de no maximo um dia UTC")
    return start, end


def normalize_records(records):
    latest = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Registro precisa ser objeto")
        order_id = record.get("order_id")
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id ausente")
        if isinstance(record.get("amount"), bool):
            raise ValueError("amount booleano")
        try:
            amount = Decimal(str(record.get("amount")))
        except InvalidOperation as error:
            raise ValueError("amount invalido") from error
        if not amount.is_finite() or not Decimal(0) <= amount <= Decimal("1000000000"):
            raise ValueError("amount fora do dominio")
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        updated_at = instant(record.get("updated_at"))
        status = record.get("status")
        if status not in ("paid", "pending", "cancelled"):
            raise ValueError("status invalido")
        row = {"order_id": order_id.strip(), "amount": str(amount),
               "updated_at": updated_at.isoformat(), "status": status}
        previous = latest.get(row["order_id"])
        if previous:
            previous_time = instant(previous["updated_at"])
            if updated_at == previous_time and row != previous:
                raise ValueError("Atualizacoes conflitantes no mesmo instante")
            if updated_at < previous_time:
                continue
        latest[row["order_id"]] = row
    return [latest[key] for key in sorted(latest)]


def merge_latest(current, incoming):
    """Modelo local da regra de atualização monotônica usada no MERGE."""
    return normalize_records([*current, *incoming])
