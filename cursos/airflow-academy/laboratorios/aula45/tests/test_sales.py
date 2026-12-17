from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dags"))
from academy_sales import normalize_records, merge_latest, window_bounds


def record(order_id="P1", amount="10.00", updated_at="2026-01-01T12:00:00Z", status="paid"):
    return dict(order_id=order_id, amount=amount, updated_at=updated_at, status=status)


class SalesContract(unittest.TestCase):
    def test_repetir_o_lote_nao_muda_o_estado(self):
        initial = normalize_records([record(), record("P2", "20")])
        self.assertEqual(merge_latest(initial, initial), initial)

    def test_atualizacao_atrasada_nao_regride_o_pedido(self):
        old = record(amount="10", updated_at="2026-01-01T10:00:00Z")
        new = record(amount="20", updated_at="2026-01-01T11:00:00Z")
        self.assertEqual(merge_latest([new], [old])[0]["amount"], "20.00")

    def test_empate_conflitante_e_rejeitado(self):
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            normalize_records([record(amount=10), record(amount=20)])

    def test_fuso_equivalente_e_mesmo_registro(self):
        result = normalize_records([record(), record(updated_at="2026-01-01T09:00:00-03:00")])
        self.assertEqual(len(result), 1)

    def test_dinheiro_nao_aceita_nan_infinito_booleano_ou_negativo(self):
        for amount in ("NaN", "Infinity", True, "-1"):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                normalize_records([record(amount=amount)])

    def test_campos_de_identidade_sao_obrigatorios(self):
        for item in (record(order_id=""), record(updated_at="2026-01-01"), record(status="unknown")):
            with self.assertRaises(ValueError):
                normalize_records([item])

    def test_ordenacao_e_independente_da_ordem_de_chegada(self):
        a, b = record("P2"), record("P1")
        self.assertEqual(normalize_records([a, b]), normalize_records([b, a]))

    def test_janela_precisa_ser_positiva_e_curta(self):
        window_bounds("2026-01-01T00:00:00Z", "2026-01-02T00:00:00Z")
        with self.assertRaises(ValueError):
            window_bounds("2026-01-02T00:00:00Z", "2026-01-01T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
