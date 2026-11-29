import argparse
import csv
from pathlib import Path
from collections import Counter
from validacao import padronizar_cnpj, validar_cnpj
from consulta_api import consultar_cnpj, consulta_simulada, CAMPOS

RAIZ = Path(__file__).resolve().parents[1]
COLUNAS = ['cnpj_original', 'cnpj_padronizado', 'categoria_informada', *CAMPOS,
           'data_consulta', 'status_processamento', 'motivo_erro', 'fonte']


def processar_fornecedores(caminho, consulta, fonte):
    resultados, vistos = [], set()
    limite = False
    with open(caminho, encoding='utf-8-sig', newline='') as arquivo:
        leitor = csv.DictReader(arquivo)
        if 'cnpj' not in (leitor.fieldnames or []):
            raise ValueError('O CSV precisa da coluna cnpj.')
        for linha in leitor:
            original = linha.get('cnpj') or ''
            cnpj = padronizar_cnpj(original)
            registro = dict.fromkeys(COLUNAS, '')
            registro.update(cnpj_original=original, cnpj_padronizado=cnpj,
                            categoria_informada=linha.get('categoria_informada') or '', fonte=fonte)
            if not validar_cnpj(cnpj):
                registro.update(status_processamento='invalido', motivo_erro='Formato inválido.')
            elif cnpj in vistos:
                registro.update(status_processamento='duplicado', motivo_erro='CNPJ repetido no CSV.')
            else:
                vistos.add(cnpj)
                if limite:
                    registro.update(status_processamento='pendente', motivo_erro='Lote interrompido por limite da API.')
                else:
                    registro.update(consulta(cnpj))
                    limite = registro['motivo_erro'] == 'Limite de requisições da API.'
            resultados.append(registro)
    return resultados


def salvar_resultados(registros, caminho):
    # O relatório é uma fotografia do último lote, não um histórico acumulado.
    with open(caminho, 'w', encoding='utf-8-sig', newline='') as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS)
        escritor.writeheader()
        escritor.writerows(registros)


def gerar_resumo(registros):
    contagem = Counter(r['status_processamento'] for r in registros)
    return {'total': len(registros), **{s: contagem[s] for s in
            ['sucesso', 'duplicado', 'invalido', 'erro', 'pendente']}}


def executar(modo):
    consulta = consultar_cnpj if modo == 'real' else consulta_simulada
    registros = processar_fornecedores(RAIZ / 'data/fornecedores.csv', consulta, modo)
    caminho = RAIZ / f'data/resultado_{modo}.csv'
    salvar_resultados(registros, caminho)
    return registros


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--modo', choices=['real', 'simulado'], default='simulado')
    args = parser.parse_args()
    print(gerar_resumo(executar(args.modo)))
