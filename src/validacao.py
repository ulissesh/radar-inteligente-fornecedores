def padronizar_cnpj(cnpj):
    cnpj = cnpj.replace(".", "")
    cnpj = cnpj.replace("/", "")
    cnpj = cnpj.replace("-", "")
    cnpj = cnpj.replace(" ", "")
    cnpj = cnpj.upper()

    return cnpj


def validar_cnpj(cnpj):
    if len(cnpj) == 14 and cnpj.isalnum() and cnpj.isascii():
        return  True
    else: 
        return False
