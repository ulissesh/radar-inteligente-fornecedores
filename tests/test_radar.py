import sys
import unittest
import tempfile
import csv
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from main import RAIZ, processar_fornecedores, salvar_resultados, gerar_resumo
from consulta_api import consulta_simulada, consultar_cnpj
from validacao import padronizar_cnpj, validar_cnpj
from assistente_ia import perguntar_ia, PERGUNTA_RESUMO, PERGUNTA_REVISAO
from financeiro import calcular_cenario_manual, calcular_cenario_automatizado, calcular_retorno

class RadarTest(unittest.TestCase):
    def setUp(self):
        self.registros = processar_fornecedores(RAIZ / 'data/fornecedores.csv', consulta_simulada, 'simulado')

    def test_validacao(self):
        self.assertEqual(padronizar_cnpj('07.526.557/0001-00'), '07526557000100')
        self.assertTrue(validar_cnpj('12ABC34501DE35'))
        self.assertFalse(validar_cnpj('12345'))

    def test_lote(self):
        self.assertEqual(gerar_resumo(self.registros), dict(total=10, sucesso=5, duplicado=1, invalido=2, erro=1, pendente=1))
        self.assertEqual(len({r['cnpj_padronizado'] for r in self.registros if r['status_processamento']=='sucesso'}), 5)

    def test_reexecucao(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / 'resultado.csv'
            for _ in range(2): salvar_resultados(self.registros, caminho)
            with caminho.open(encoding='utf-8-sig') as arquivo:
                self.assertEqual(len(list(csv.DictReader(arquivo))), 10)

    @patch('consulta_api.requests.get')
    @patch('consulta_api.time.sleep')
    def test_falha_temporaria(self, sleep, get):
        get.return_value = Mock(status_code=503)
        self.assertEqual(consultar_cnpj('33000167000101')['status_processamento'], 'pendente')
        self.assertEqual(get.call_count, 2)

    @patch('consulta_api.requests.get')
    def test_nao_encontrado(self, get):
        get.return_value = Mock(status_code=404)
        self.assertEqual(consultar_cnpj('33000167000101')['status_processamento'], 'erro')

    def test_perguntas_predefinidas(self):
        self.assertIn('não disponível', perguntar_ia('Aprovar fornecedores', self.registros))
        self.assertIn('Não há dados', perguntar_ia(PERGUNTA_RESUMO, []))

    @patch('assistente_ia.requests.post')
    @patch('assistente_ia.load_dotenv')
    @patch.dict('os.environ', {'OPENROUTER_API_KEY': 'teste'})
    def test_ia_simulada(self, dotenv, post):
        post.return_value.json.side_effect = [
            {'choices': [{'message': {'content': 'Foram processados 10 fornecedores.'}}]},
            {'choices': [{'message': {'content': 'Existem 4 registros para revisão.'}}]}
        ]

        resposta_resumo = perguntar_ia(PERGUNTA_RESUMO, self.registros)
        resposta_revisao = perguntar_ia(PERGUNTA_REVISAO, self.registros)

        self.assertIn('10 fornecedores', resposta_resumo)
        self.assertIn('4 registros', resposta_revisao)
        self.assertEqual(post.call_count, 2)
        dados_resumo = post.call_args_list[0].kwargs['json']['messages'][1]['content']
        dados_revisao = post.call_args_list[1].kwargs['json']['messages'][1]['content']
        self.assertIn('"total": 10', dados_resumo)
        self.assertIn('"total_para_revisao": 4', dados_revisao)

    def test_financeiro(self):
        atual = calcular_cenario_manual()['custo_total']
        futuro = calcular_cenario_automatizado(50, 5, 1, 100, 50)['custo_total']
        self.assertAlmostEqual(atual, 5288.33, places=2)
        self.assertAlmostEqual(futuro, 551.6666667)
        self.assertAlmostEqual(calcular_retorno(round(atual, 2), futuro)['payback'], 3.16679, places=3)

if __name__ == '__main__': unittest.main()
