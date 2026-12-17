from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m04_cliente import coletar


class PaginationContract(unittest.TestCase):
    def test_percorre_todas_as_paginas(self):
        def page(n):
            return {"items": [n], "next_page": n + 1 if n < 3 else None}
        self.assertEqual(coletar(page), [1, 2, 3])

    def test_cursor_repetido_falha(self):
        with self.assertRaisesRegex(ValueError, "repetido"):
            coletar(lambda n: {"items": [n], "next_page": n})

    def test_limite_de_registros_e_verificado(self):
        with self.assertRaisesRegex(ValueError, "registros"):
            coletar(lambda n: {"items": [1, 2], "next_page": None}, max_registros=1)

    def test_contrato_de_items_e_verificado(self):
        with self.assertRaisesRegex(ValueError, "lista"):
            coletar(lambda n: {"items": "invalido", "next_page": None})


if __name__ == "__main__":
    unittest.main()
