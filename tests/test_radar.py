import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from main import RAIZ, processar_fornecedores, gerar_resumo
from consulta_api import consulta_simulada
from validacao import padronizar_cnpj, validar_cnpj
from financeiro import calcular_cenario_manual


class RadarTest(unittest.TestCase):

    def test_padronizacao(self):
        cnpj = padronizar_cnpj('07.526.557/0001-00')
        self.assertEqual(cnpj, '07526557000100')

    def test_validacao(self):
        self.assertTrue(validar_cnpj('07526557000100'))
        self.assertFalse(validar_cnpj('12345'))

    def test_processamento(self):
        registros = processar_fornecedores(
            RAIZ / 'data/fornecedores.csv',
            consulta_simulada,
            'simulado'
        )

        resumo = gerar_resumo(registros)

        self.assertEqual(resumo['total'], 10)
        self.assertEqual(resumo['sucesso'], 5)
        self.assertEqual(resumo['duplicado'], 1)
        self.assertEqual(resumo['invalido'], 2)
        self.assertEqual(resumo['erro'], 1)
        self.assertEqual(resumo['pendente'], 1)

    def test_financeiro(self):
        atual = calcular_cenario_manual()
        self.assertAlmostEqual(atual['custo_total'], 5288.33, places=2)


if __name__ == '__main__':
    unittest.main()