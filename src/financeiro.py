
def calcular_cenario_manual():
    quantidade_cnpjs = 500
    tempo_consulta = 8
    percentual_retrabalho = 0.10
    tempo_retrabalho = 5

    custo_analista = 70
    horas_coordenador = 3
    custo_coordenador = 110

    horas_consultas = quantidade_cnpjs * tempo_consulta / 60

    quantidade_retrabalho = quantidade_cnpjs * percentual_retrabalho

    horas_retrabalho = quantidade_retrabalho * tempo_retrabalho / 60

    horas_analista = horas_consultas + horas_retrabalho

    custo_total_analista = horas_analista * custo_analista

    custo_total_coordenador = horas_coordenador * custo_coordenador

    horas_totais = horas_analista + horas_coordenador

    custo_total = custo_total_analista + custo_total_coordenador

    return {
        "horas_totais": horas_totais,
        "custo_analista": custo_total_analista,
        "custo_coordenador": custo_total_coordenador,
        "custo_total": custo_total
    }


def calcular_cenario_automatizado(
    quantidade_revisoes,
    minutos_por_revisao,
    horas_coordenador,
    custo_infraestrutura,
    custo_ia
):
    custo_analista = 70
    custo_coordenador = 110

    horas_revisao = quantidade_revisoes * minutos_por_revisao / 60

    custo_revisao = horas_revisao * custo_analista

    custo_coordenacao = horas_coordenador * custo_coordenador

    custo_total = (
        custo_revisao
        + custo_coordenacao
        + custo_infraestrutura
        + custo_ia
    )

    return {
        "horas_revisao": horas_revisao,
        "custo_revisao": custo_revisao,
        "custo_coordenacao": custo_coordenacao,
        "custo_infraestrutura": custo_infraestrutura,
        "custo_ia": custo_ia,
        "custo_total": custo_total
    }


def calcular_retorno(custo_atual, custo_futuro):
    investimento_inicial = 15000

    economia_mensal = custo_atual - custo_futuro

    economia_anual = economia_mensal * 12

    beneficio_liquido = economia_anual - investimento_inicial

    roi = beneficio_liquido / investimento_inicial * 100

    payback = None

    if economia_mensal > 0:
        payback = investimento_inicial / economia_mensal

    return {
        "economia_mensal": economia_mensal,
        "economia_anual": economia_anual,
        "beneficio_liquido": beneficio_liquido,
        "roi": roi,
        "payback": payback
    }
