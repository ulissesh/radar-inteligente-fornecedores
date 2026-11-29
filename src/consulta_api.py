import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests


def consultar_cnpj(cnpj):
    url = f"https://brasilapi.com.br/api/cnpj/v1/{cnpj}"

    empresa = {
        "cnpj": cnpj,
        "status_http": None,
        "status_processamento": "erro",
        "motivo_erro": None,
        "data_consulta": None,
        "razao_social": None,
        "municipio": None,
        "uf": None,
        "situacao_cadastral": None,
        "data_abertura": None,
        "atividade_economica": None,
        "retry_after": None
    }

    try:
        resposta = requests.get(url, timeout=10)

        empresa["status_http"] = resposta.status_code
        empresa["retry_after"] = resposta.headers.get("Retry-After")

        if resposta.status_code == 200:
            dados = resposta.json()

            if isinstance(dados, dict):
                empresa["razao_social"] = dados.get("razao_social")
                empresa["municipio"] = dados.get("municipio")
                empresa["uf"] = dados.get("uf")
                empresa["situacao_cadastral"] = dados.get("descricao_situacao_cadastral")
                empresa["data_abertura"] = dados.get("data_inicio_atividade")
                empresa["atividade_economica"] = dados.get("cnae_fiscal_descricao")

                empresa["status_processamento"] = "sucesso"

                campos = [
                    "razao_social",
                    "municipio",
                    "uf",
                    "situacao_cadastral",
                    "data_abertura",
                    "atividade_economica"
                ]

                for campo in campos:
                    if not empresa[campo]:
                        empresa["status_processamento"] = "pendente"
                        empresa["motivo_erro"] = "Informacoes cadastrais incompletas."
                        break

            else:
                empresa["motivo_erro"] = "Formato de resposta inesperado."

        elif resposta.status_code == 400:
            empresa["motivo_erro"] = "Requisicao invalida."

        elif resposta.status_code == 404:
            empresa["motivo_erro"] = "Empresa nao encontrada."

        elif resposta.status_code == 429:
            empresa["motivo_erro"] = "Limite de requisicoes atingido."

        elif 500 <= resposta.status_code <= 599:
            empresa["motivo_erro"] = "Erro no servidor da API."

        else:
            empresa["motivo_erro"] = "Erro desconhecido na consulta."

    except requests.exceptions.Timeout:
        empresa["motivo_erro"] = "Tempo limite de consulta excedido."

    except requests.exceptions.ConnectionError:
        empresa["motivo_erro"] = "Falha de conexao com a API."

    except requests.exceptions.JSONDecodeError:
        empresa["motivo_erro"] = "Resposta JSON invalida."

    except requests.exceptions.RequestException:
        empresa["motivo_erro"] = "Erro inesperado na requisicao."

    empresa["data_consulta"] = datetime.now().isoformat(timespec="seconds")

    return empresa


def calcular_espera(retry_after, tentativa):
    espera = 5 * tentativa

    if retry_after:
        try:
            if retry_after.isdigit():
                segundos = int(retry_after)

            else:
                data_limite = parsedate_to_datetime(retry_after)

                if data_limite.tzinfo is None:
                    data_limite = data_limite.replace(tzinfo=timezone.utc)

                segundos = (
                    data_limite - datetime.now(timezone.utc)
                ).total_seconds()

            espera = max(espera, segundos)

        except (ValueError, TypeError, OverflowError):
            pass

    return espera


def consultar_com_tentativas(cnpj, max_tentativas=3):

    if max_tentativas < 1:
        raise ValueError("Informe pelo menos uma tentativa.")

    for tentativa in range(1, max_tentativas + 1):

        empresa = consultar_cnpj(cnpj)
        empresa["tentativas"] = tentativa

        status = empresa["status_http"]
        motivo = empresa["motivo_erro"]

        erro_temporario = (
            status == 429
            or (status is not None and 500 <= status <= 599)
            or motivo == "Tempo limite de consulta excedido."
            or motivo == "Falha de conexao com a API."
        )

        if not erro_temporario:
            return empresa

        if tentativa < max_tentativas:
            espera = calcular_espera(empresa["retry_after"], tentativa)

            if espera > 60:
                break

            time.sleep(espera)

    empresa["status_processamento"] = "pendente"

    return empresa


if __name__ == "__main__":
    resultado = consultar_com_tentativas("33000167000101")
    print(resultado)