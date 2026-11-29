import unittest

from banco import conectar_banco, criar_tabelas, salvar_fornecedor


class TestBanco(unittest.TestCase):

    def test_preservar_fornecedor(self):
        conexao = conectar_banco(":memory:")
        criar_tabelas(conexao)

        registro = {
            "cnpj_padronizado": "33000167000101",
            "status_processamento": "sucesso",
            "razao_social": "Empresa Teste",
            "municipio": "Sao Paulo",
            "uf": "SP",
            "situacao_cadastral": "ATIVA",
            "data_abertura": "2020-01-01",
            "atividade_economica": "Comercio",
            "data_consulta": "2026-11-28T00:00:00"
        }

        salvar_fornecedor(conexao, registro)

        registro["status_processamento"] = "pendente"
        registro["razao_social"] = None

        salvar_fornecedor(conexao, registro)

        resultado = conexao.execute(
            "SELECT razao_social FROM fornecedores"
        ).fetchone()

        self.assertEqual(resultado[0], "Empresa Teste")

        conexao.close()


if __name__ == "__main__":
    unittest.main()