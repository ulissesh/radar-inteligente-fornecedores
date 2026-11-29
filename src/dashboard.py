import csv
from collections import Counter
import streamlit as st
from main import RAIZ, executar, gerar_resumo
from assistente_ia import perguntar_ia, PERGUNTA_RESUMO, PERGUNTA_REVISAO
from financeiro import calcular_cenario_manual, calcular_cenario_automatizado, calcular_retorno

st.title('Radar Inteligente de Fornecedores')
modo = st.radio('Fonte dos dados', ['simulado', 'real'])
if modo == 'simulado':
    st.warning('Dados fictícios para demonstração; não representam empresas reais.')
if st.button('Processar CSV'):
    with st.spinner('Processando...'):
        executar(modo)
caminho = RAIZ / f'data/resultado_{modo}.csv'
if not caminho.exists():
    st.info('Clique em Processar CSV.')
    st.stop()
with caminho.open(encoding='utf-8-sig', newline='') as arquivo:
    registros = list(csv.DictReader(arquivo))
resumo = gerar_resumo(registros)
st.subheader('Resumo do lote')
st.write(resumo)
st.subheader('Relatório de fornecedores')
st.dataframe(registros)
st.download_button('Baixar CSV', caminho.read_bytes(), file_name=caminho.name)
st.subheader('Distribuição por estado (sucessos)')
st.write(dict(Counter(r['uf'] for r in registros if r['status_processamento'] == 'sucesso')))
st.subheader('Registros para revisão')
st.dataframe([r for r in registros if r['status_processamento'] in ('erro', 'pendente', 'invalido')])
st.subheader('Assistente de IA')
pergunta = st.selectbox('Escolha uma pergunta', [PERGUNTA_RESUMO, PERGUNTA_REVISAO])
if st.button('Consultar IA'):
    with st.spinner('A IA está analisando os dados...'):
        resposta = perguntar_ia(pergunta, registros)
    st.write(resposta)
st.subheader('Estimativa de benefício mensal')
atual = calcular_cenario_manual()['custo_total']
futuro = calcular_cenario_automatizado(50, 5, 1, 100, 50)['custo_total']
retorno = calcular_retorno(round(atual, 2), futuro)
st.caption('Premissas: 50 revisões de 5 min, 1 h de coordenação, R$ 100 de infraestrutura e R$ 50 de IA por mês.')
st.write(f'Custo atual: R$ {atual:.2f} | Futuro: R$ {futuro:.2f}')
st.write(f"Economia mensal: R$ {retorno['economia_mensal']:.2f} | ROI em 12 meses: {retorno['roi']:.1f}% | Retorno: {retorno['payback']:.2f} meses")
