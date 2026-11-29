import unittest
from unittest.mock import Mock

from main import processar_fornecedores


class TestProcessamento(unittest.TestCase):

    def test_limite_requisicoes(self):

        consulta = Mock(return_value={
            "status_http": 429,
            "status_processamento": "pendente",
            "motivo_erro": "Limite de requisicoes atingido.",
            "tentativas": 3
        })

        resultados = processar_fornecedores(consulta)

        self.assertEqual(consulta.call_count, 1)
        self.assertEqual(len(resultados), 20)

        pendentes = [
            registro for registro in resultados
            if registro["status_processamento"] == "pendente"
        ]

        self.assertEqual(len(pendentes), 15)


if __name__ == "__main__":
    unittest.main()