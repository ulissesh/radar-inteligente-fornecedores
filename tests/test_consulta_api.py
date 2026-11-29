import unittest
from unittest.mock import patch

from consulta_api import consultar_com_tentativas


class TestConsultaAPI(unittest.TestCase):

    @patch("consulta_api.time.sleep")
    @patch("consulta_api.consultar_cnpj")
    def test_tres_tentativas(self, consulta, espera):
        consulta.return_value = {
            "status_http": 503,
            "status_processamento": "erro",
            "motivo_erro": "Erro no servidor da API.",
            "retry_after": None
        }

        resultado = consultar_com_tentativas("33000167000101")

        self.assertEqual(consulta.call_count, 3)
        self.assertEqual(resultado["tentativas"], 3)
        self.assertEqual(resultado["status_processamento"], "pendente")


    @patch("consulta_api.consultar_cnpj")
    def test_empresa_nao_encontrada(self, consulta):
        consulta.return_value = {
            "status_http": 404,
            "status_processamento": "erro",
            "motivo_erro": "Empresa nao encontrada."
        }

        resultado = consultar_com_tentativas("99999999999999")

        self.assertEqual(consulta.call_count, 1)
        self.assertEqual(resultado["tentativas"], 1)


if __name__ == "__main__":
    unittest.main()