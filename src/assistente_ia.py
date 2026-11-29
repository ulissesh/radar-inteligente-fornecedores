import json
import os

import requests
from dotenv import load_dotenv

from main import RAIZ, gerar_resumo

PERGUNTA_RESUMO = 'Quantos fornecedores foram processados?'
PERGUNTA_REVISAO = 'Quais registros precisam de revisão?'


def perguntar_ia(pergunta, registros):
    """Envia uma pergunta predefinida e os dados correspondentes para a IA."""
    if not registros:
        return 'Não há dados processados para consultar.'

    if pergunta not in (PERGUNTA_RESUMO, PERGUNTA_REVISAO):
        return 'Pergunta não disponível.'

    load_dotenv(RAIZ / '.env')
    chave = os.getenv('OPENROUTER_API_KEY')

    if not chave:
        return 'Configure OPENROUTER_API_KEY no arquivo .env.'

    if pergunta == PERGUNTA_RESUMO:
        dados = gerar_resumo(registros)
    else:
        pendencias = [
            {
                'cnpj': registro['cnpj_original'],
                'situacao': registro['status_processamento'],
                'motivo': registro['motivo_erro']
            }
            for registro in registros
            if registro['status_processamento'] in ('erro', 'pendente', 'invalido')
        ]
        dados = {'total_para_revisao': len(pendencias), 'registros': pendencias}

    contexto = {
        'fonte': registros[0].get('fonte', 'não informada'),
        'dados': dados
    }

    instrucao = (
        'Você é um assistente da área de Compras. Responda à pergunta usando '
        'somente os dados fornecidos. Não invente informações. Se faltarem '
        'dados, informe isso. Não aprove nem reprove fornecedores. '
        'Responda de forma clara e objetiva em português.'
    )

    try:
        resposta = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {chave}',
                'Content-Type': 'application/json'
            },
            json={
                'model': os.getenv('OPENROUTER_MODEL', 'openrouter/free'),
                'messages': [
                    {'role': 'system', 'content': instrucao},
                    {
                        'role': 'user',
                        'content': (
                            f'Pergunta: {pergunta}\n'
                            f'Dados processados: {json.dumps(contexto, ensure_ascii=False)}'
                        )
                    }
                ],
                'temperature': 0.2,
                'max_tokens': 600
            },
            timeout=30
        )
        resposta.raise_for_status()
        texto = resposta.json()['choices'][0]['message']['content']
        return texto.strip() if texto else 'A IA não retornou uma resposta.'

    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        return 'Não foi possível consultar a IA. Verifique a conexão e a configuração.'
