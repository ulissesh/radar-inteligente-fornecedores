import pandas as pd
from validacao import padronizar_cnpj, validar_cnpj

dados = pd.read_csv(
    "data/fornecedores.csv",
    dtype=str,
    keep_default_na=False
)

if "cnpj" not in dados.columns:
    raise ValueError("A coluna 'CNPJ' é obrigatória.")

if "categoria_informada" not in dados.columns:
    dados["categoria_informada"] = None

dados["cnpj_padronizado"] = dados["cnpj"].apply(padronizar_cnpj)

dados["cnpj_valido"] = dados["cnpj_padronizado"].apply(validar_cnpj)

dados["cnpj_duplicado"] = dados["cnpj_padronizado"].duplicated()

dados_validos = dados[
    (dados["cnpj_valido"] == True) &
    (dados["cnpj_duplicado"] == False)
]

print(dados_validos)
print(len(dados_validos))


