import time
from datetime import datetime, timezone
import requests

CAMPOS = {
    'razao_social': 'razao_social', 'situacao_cadastral': 'descricao_situacao_cadastral',
    'data_abertura': 'data_inicio_atividade', 'atividade_economica': 'cnae_fiscal_descricao',
    'municipio': 'municipio', 'uf': 'uf'
}


def resultado(status, motivo='', **dados):
    return dict(status_processamento=status, motivo_erro=motivo,
                data_consulta=datetime.now(timezone.utc).isoformat(timespec='seconds'), **dados)


def consultar_cnpj(cnpj):
    # Uma nova tentativa para falhas temporárias; 429 interrompe o lote no main.
    for tentativa in range(2):
        try:
            time.sleep(5)
            resposta = requests.get(
                f'https://brasilapi.com.br/api/cnpj/v1/{cnpj}',
                headers={'User-Agent': 'RadarFornecedores/1.0'},
                timeout=10)
            codigo = resposta.status_code
            if codigo == 200:
                dados = resposta.json()
                if not isinstance(dados, dict):
                    return resultado('pendente', 'Resposta inesperada da API.')
                campos = {nome: dados.get(origem) for nome, origem in CAMPOS.items()}
                if not all(campos.values()):
                    return resultado('pendente', 'Dados cadastrais incompletos.', **campos)
                return resultado('sucesso', **campos)
            if codigo == 404:
                return resultado('erro', 'Empresa não encontrada.')
            if codigo == 429:
                if tentativa == 0:
                    time.sleep(10)
                    continue
                return resultado('pendente', 'Limite de requisições da API.')
            if codigo < 500:
                return resultado('erro', f'HTTP {codigo}.')
            motivo = f'Falha temporária: HTTP {codigo}.'
        except requests.RequestException:
            motivo = 'Falha de comunicação ou resposta inválida.'
        if tentativa == 0:
            time.sleep(2)
    return resultado('pendente', motivo)


# Dados fictícios, não representam a situação real dos CNPJs.
SIMULADOS = {
    '33000167000101': ('Empresa A (simulada)', 'RJ', 'Rio de Janeiro', 'Energia'),
    '33592510000154': ('Empresa B (simulada)', 'RJ', 'Rio de Janeiro', 'Mineração'),
    '07526557000100': ('Empresa C (simulada)', 'SP', 'São Paulo', 'Bebidas'),
    '47960950000121': ('Empresa D (simulada)', 'SP', 'São Paulo', 'Varejo'),
    '84429695000111': ('Empresa E (simulada)', 'PR', 'Curitiba', 'Equipamentos'),
}


def consulta_simulada(cnpj):
    if cnpj == '99999999999999':
        return resultado('erro', 'Empresa não encontrada (simulação).')
    if cnpj == '12ABC34501DE35':
        return resultado('pendente', 'Falha temporária HTTP 503 (simulação).')
    if cnpj not in SIMULADOS:
        return resultado('pendente', 'Sem resposta simulada para este CNPJ.')
    nome, uf, municipio, atividade = SIMULADOS[cnpj]
    return resultado('sucesso', razao_social=nome, uf=uf, municipio=municipio,
                     atividade_economica=atividade, situacao_cadastral='ATIVA', data_abertura='2020-01-01')
