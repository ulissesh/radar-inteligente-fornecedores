from ingestao import carregar_fornecedores
from consulta_api import consultar_com_tentativas
from banco import conectar_banco, criar_tabelas, salvar_resultados


def processar_fornecedores(funcao_consulta=consultar_com_tentativas):
    dados = carregar_fornecedores()
    resultados = []
    limite_atingido = False

    for _, fornecedor in dados.iterrows():

        registro = {
            "cnpj_original": fornecedor["cnpj"],
            "cnpj_padronizado": fornecedor["cnpj_padronizado"],
            "categoria_informada": fornecedor["categoria_informada"],
            "status_http": None,
            "status_processamento": None,
            "motivo_erro": None,
            "data_consulta": None,
            "razao_social": None,
            "municipio": None,
            "uf": None,
            "situacao_cadastral": None,
            "data_abertura": None,
            "atividade_economica": None,
            "tentativas": 0
        }

        if not fornecedor["cnpj_valido"]:
            registro["status_processamento"] = "invalido"
            registro["motivo_erro"] = "Formato de CNPJ invalido."

        elif fornecedor["cnpj_duplicado"]:
            registro["status_processamento"] = "duplicado"
            registro["motivo_erro"] = "CNPJ duplicado no arquivo."

        elif limite_atingido:
            registro["status_processamento"] = "pendente"
            registro["motivo_erro"] = "Consultas suspensas por limite da API."

        else:
            consulta = funcao_consulta(fornecedor["cnpj_padronizado"])

            for campo in registro:
                if campo in consulta:
                    registro[campo] = consulta[campo]

            if consulta["status_http"] == 429:
                limite_atingido = True

        resultados.append(registro)

    return resultados


def consulta_simulada(cnpj):
    if cnpj == "99999999999999":
        return {
            "status_http": 404,
            "status_processamento": "erro",
            "motivo_erro": "Empresa nao encontrada.",
            "data_consulta": "2026-11-28T00:00:00",
            "tentativas": 1
        }

    if cnpj == "12ABC34501DE35":
        return {
            "status_http": 503,
            "status_processamento": "pendente",
            "motivo_erro": "Erro no servidor da API.",
            "data_consulta": "2026-11-28T00:00:00",
            "tentativas": 3
        }

    return {
        "status_http": 200,
        "status_processamento": "sucesso",
        "motivo_erro": None,
        "razao_social": "Empresa simulada",
        "municipio": "Sao Paulo",
        "uf": "SP",
        "situacao_cadastral": "ATIVA",
        "data_abertura": "2020-01-01",
        "atividade_economica": "Comercio",
        "data_consulta": "2026-11-28T00:00:00",
        "tentativas": 1
    }


if __name__ == "__main__":
    print("1 - Consulta real")
    print("2 - Consulta simulada")

    opcao = input("Escolha uma opcao: ")

    if opcao == "1":
        resultados = processar_fornecedores(consultar_com_tentativas)
        caminho_banco = "data/fornecedores.db"

    elif opcao == "2":
        resultados = processar_fornecedores(consulta_simulada)
        caminho_banco = "data/fornecedores_simulados.db"

    else:
        print("Opcao invalida.")
        raise SystemExit

    conexao = conectar_banco(caminho_banco)

    try:
        criar_tabelas(conexao)
        salvar_resultados(conexao, resultados)

    finally:
        conexao.close()

    for registro in resultados:
        print(registro["cnpj_padronizado"], registro["status_processamento"])

    print("Total de registros:", len(resultados))
    print("Resultados salvos com sucesso.")