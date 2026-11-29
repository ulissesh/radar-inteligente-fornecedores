import pandas as pd
from validacao import padronizar_cnpj, validar_cnpj


def carregar_fornecedores(caminho="data/fornecedores.csv"):

    dados = pd.read_csv(caminho, dtype=str, keep_default_na=False)

    if "cnpj" not in dados.columns:
        raise ValueError("A coluna 'cnpj' é obrigatória.")

    if "categoria_informada" not in dados.columns:
        dados["categoria_informada"] = None

    dados["cnpj_padronizado"] = dados["cnpj"].apply(padronizar_cnpj)
    dados["cnpj_valido"] = dados["cnpj_padronizado"].apply(validar_cnpj)
    dados["cnpj_duplicado"] = dados["cnpj_padronizado"].duplicated()

    return dados