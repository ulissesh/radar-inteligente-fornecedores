
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
import streamlit as st

from main import RAIZ, processar_fornecedores, salvar_resultados, gerar_resumo
from consulta_api import consulta_simulada, consultar_cnpj
from assistente_ia import perguntar_ia
from financeiro import (
    calcular_cenario_manual,
    calcular_cenario_automatizado,
    calcular_retorno
)

st.set_page_config(
    page_title='Radar Inteligente de Fornecedores',
    page_icon='📊',
    layout='wide'
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
[data-testid="stMetricValue"] {
    font-size: 1.7rem;
}
</style>
""", unsafe_allow_html=True)


def caminho_resultado(modo):
    if modo == 'simulado':
        return RAIZ / 'data/resultado_simulado.csv'
    return RAIZ / 'data/resultado_real.csv'


def exibir_resumo(resumo):
    st.subheader('Resumo do lote')

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    c1.metric('Total', resumo['total'])
    c2.metric('Sucesso', resumo['sucesso'])
    c3.metric('Duplicado', resumo['duplicado'])
    c4.metric('Inválido', resumo['invalido'])
    c5.metric('Erro', resumo['erro'])
    c6.metric('Pendente', resumo['pendente'])


def exibir_distribuicao(df_sucessos):
    st.subheader('Distribuição por estado (sucessos)')

    if df_sucessos.empty:
        st.info('Não há registros com sucesso para exibir no gráfico.')
        return

    distribuicao = (
        df_sucessos['uf']
        .fillna('Não informado')
        .value_counts()
        .sort_index()
    )

    st.bar_chart(distribuicao, height=300)


def exibir_financeiro():
    st.subheader('Estimativa de benefício mensal')

    atual = calcular_cenario_manual()
    futuro = calcular_cenario_automatizado(50, 5, 1, 100, 50)
    retorno = calcular_retorno(
        round(atual['custo_total'], 2),
        futuro['custo_total']
    )

    st.caption(
        'Premissas: 500 CNPJs/mês, 50 revisões mensais de 5 min, '
        '1 h de coordenação, R$ 100 de infraestrutura e R$ 50 de IA por mês.'
    )

    c1, c2, c3 = st.columns(3)
    c4, c5, c6 = st.columns(3)

    c1.metric('Custo atual', f"R$ {atual['custo_total']:.2f}")
    c2.metric('Custo futuro', f"R$ {futuro['custo_total']:.2f}")
    c3.metric('Economia mensal', f"R$ {retorno['economia_mensal']:.2f}")
    c4.metric('Benefício líquido em 12 meses', f"R$ {retorno['beneficio_liquido']:.2f}")
    c5.metric('ROI em 12 meses', f"{retorno['roi']:.2f}%")
    c6.metric('Prazo de retorno', f"{retorno['payback']:.2f} meses")


st.title('Radar Inteligente de Fornecedores')
st.caption(
    'Protótipo para automatizar consultas cadastrais de fornecedores '
    'e apoiar a área de Compras com um resultado consolidado.'
)

st.divider()

arquivo_csv = st.file_uploader(
    'Selecione o arquivo de fornecedores',
    type=['csv']
)

st.caption('Caso nenhum arquivo seja enviado, será utilizada a amostra padrão.')

col1, col2 = st.columns([2, 1])

with col1:
    modo = st.radio(
        'Fonte dos dados',
        ['simulado', 'real'],
        horizontal=True
    )

with col2:
    st.write('')
    st.write('')
    processar = st.button(
        'Processar CSV',
        type='primary',
        width='stretch'
    )

if modo == 'simulado':
    st.warning('Dados fictícios para demonstração; não representam a situação cadastral real das empresas.')
else:
    st.info('No modo real, a consulta depende da disponibilidade e do limite da BrasilAPI.')

if 'registros' not in st.session_state:
    st.session_state['registros'] = []

if 'modo_processado' not in st.session_state:
    st.session_state['modo_processado'] = None

if processar:
    st.session_state['registros'] = []
    st.session_state['modo_processado'] = None

    with st.spinner('Processando fornecedores...'):
        consulta = consulta_simulada if modo == 'simulado' else consultar_cnpj

        try:
            with TemporaryDirectory() as pasta:
                if arquivo_csv is not None:
                    caminho_entrada = Path(pasta) / 'fornecedores.csv'
                    caminho_entrada.write_bytes(arquivo_csv.getvalue())
                else:
                    caminho_entrada = RAIZ / 'data/fornecedores.csv'

                registros = processar_fornecedores(
                    caminho_entrada,
                    consulta,
                    modo
                )

            salvar_resultados(registros, caminho_resultado(modo))

            st.session_state['registros'] = registros
            st.session_state['modo_processado'] = modo

        except (ValueError, OSError) as erro:
            st.error(f'Não foi possível processar o CSV: {erro}')
            st.stop()

if not st.session_state['registros']:
    st.info('Selecione a fonte de dados e clique em "Processar CSV" para visualizar os resultados.')
    st.stop()

registros = st.session_state['registros']

st.caption(
    f"Modo do último processamento: {st.session_state['modo_processado']}"
)

df = pd.DataFrame(registros).fillna('')

df['data_consulta'] = (
    pd.to_datetime(df['data_consulta'], utc=True, errors='coerce')
    .dt.tz_convert('America/Sao_Paulo')
    .dt.strftime('%d/%m/%Y %H:%M:%S')
    .fillna('')
)

resumo = gerar_resumo(registros)
exibir_resumo(resumo)

st.divider()

st.subheader('Relatório de fornecedores')

colunas_relatorio = [
    'cnpj_original',
    'cnpj_padronizado',
    'categoria_informada',
    'razao_social',
    'situacao_cadastral',
    'data_abertura',
    'atividade_economica',
    'municipio',
    'uf',
    'data_consulta',
    'status_processamento',
    'motivo_erro',
    'fonte'
]

colunas_existentes = [c for c in colunas_relatorio if c in df.columns]

st.dataframe(
    df[colunas_existentes],
    width='stretch',
    hide_index=True
)

arquivo_saida = caminho_resultado(st.session_state['modo_processado'])

if arquivo_saida.exists():
    with open(arquivo_saida, 'rb') as arquivo:
        st.download_button(
            label='Baixar CSV',
            data=arquivo,
            file_name=arquivo_saida.name,
            mime='text/csv'
        )

st.divider()

df_sucessos = df[df['status_processamento'] == 'sucesso']
exibir_distribuicao(df_sucessos)

st.divider()

st.subheader('Registros para revisão')

df_revisao = df[
    df['status_processamento'].isin(['invalido', 'erro', 'pendente'])
]

if df_revisao.empty:
    st.success('Não há registros pendentes de revisão.')
else:
    st.dataframe(
        df_revisao[colunas_existentes],
        width='stretch',
        hide_index=True
    )

st.divider()

st.subheader('Assistente de IA')

pergunta = st.selectbox(
    'Escolha uma pergunta',
    [
        'Quantos fornecedores foram processados?',
        'Quais registros precisam de revisão?'
    ]
)

if st.button('Consultar IA'):
    with st.spinner('Consultando IA...'):
        resposta = perguntar_ia(pergunta, registros)

    st.info(resposta)

st.divider()

exibir_financeiro()
