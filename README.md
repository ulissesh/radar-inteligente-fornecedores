# Radar Inteligente de Fornecedores

Aplicação em Python que automatiza a consulta de dados cadastrais de fornecedores por CNPJ, centralizando os resultados em um painel para a área de Compras.

## Instalação

Requisito: Python 3.10 ou superior.

Na raiz do projeto, execute os comandos abaixo no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para habilitar o assistente de IA, crie o arquivo `.env`:

```powershell
Copy-Item .env.example .env
```

Preencha o arquivo com uma chave da [OpenRouter](https://openrouter.ai/settings/keys):

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

O arquivo `.env` não deve ser versionado. O processamento de CNPJs funciona independentemente da chave de IA.

## Execução

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/dashboard.py
```

O painel utiliza o arquivo `data/fornecedores.csv`, que deve conter a coluna `cnpj` e `categoria_informada`.

Também é possível enviar um CSV pelo próprio painel, seguindo a mesma estrutura de colunas. Caso nenhum arquivo seja enviado, será utilizada a amostra padrão. Para consultar novos fornecedores, utilize o modo real.

Selecione o modo de processamento e clique em **Processar CSV**:

- **Simulado:** utiliza respostas fictícias, sem consultar a BrasilAPI.
- **Real:** consulta os dados cadastrais na BrasilAPI.

O painel apresenta o relatório concreto, os totais por situação de processamento, distribuição por estado, registros para revisão, assistente de IA e a estimativa financeira. O relatório pode ser exportado em CSV.

## Funcionamento e decisões técnicas

| Componente | Funcionamento |
|---|---|
| Validação | Remove a formatação do CNPJ, converte letras para maiúsculas e verifica se há 14 caracteres alfanuméricos ASCII. |
| Duplicidades | Identifica CNPJs repetidos no lote e evita consultas adicionais, sinalizando os registros duplicados. |
| Consulta à API | Utiliza Requests para obter os dados cadastrais na BrasilAPI e registrar a data e hora da consulta. |
| Tratamento de falhas | Identifica empresas não encontradas, registra dados incompletos e realiza uma nova tentativa em caso de falha temporária. Ao receber HTTP 429, interrompe as consultas do lote e sinaliza os registros restantes para revisão. |
| Armazenamento | Utiliza CSV em vez de um banco de dados, por ser suficiente para o volume da amostra. Cada execução substitui o relatório anterior do mesmo modo, evitando o acúmulo de registros. |
| Interface | Utiliza Streamlit para reunir o processamento e a visualização dos resultados sem precisar de um servidor de API separado. |
| Inteligência artificial | Envia à OpenRouter apenas os dados necessários para responder às duas perguntas predefinidas. A consulta ocorre mediante solicitação do usuário. |

O assistente utiliza os dados processados para elaborar respostas sobre os totais e os registros que precisam de revisão. As instruções do modelo restringem as respostas aos dados fornecidos, orientam a indicação de informações ausentes e proíbem a aprovação ou reprovação de fornecedores.

Os relatórios são armazenados em `data/resultado_simulado.csv` e `data/resultado_real.csv`. Ao abrir o painel, o relatório salvo do modo selecionado é carregado sem uma nova consulta à API.

Na versão atual, os resultados são exibidos após clicar em **Processar CSV** e permanecem disponíveis durante a sessão do painel.

As requisições à BrasilAPI utilizam um cabeçalho `User-Agent` personalizado para identificar a aplicação.

## Estrutura do código

| Arquivo | Responsabilidade |
|---|---|
| `src/validacao.py` | Padronização e validação dos CNPJs. |
| `src/consulta_api.py` | Consultas reais e simuladas. |
| `src/main.py` | Processamento do CSV e armazenamento dos resultados. |
| `src/dashboard.py` | Interface e visualização dos dados. |
| `src/assistente_ia.py` | Integração com a OpenRouter. |
| `src/financeiro.py` | Cálculos de custos, economia e retorno. |
| `tests/test_radar.py` | Testes automatizados. |

## Estimativa financeira

O cenário mensal considera 500 CNPJs, 8 minutos de consulta manual por registro, 5 minutos adicionais de retrabalho em 10% dos registros, custo do analista de R$ 70/h e 3 horas de coordenação a R$ 110/h.

Para o cenário automatizado, estima-se 50 revisões humanas mensais de 5 minutos, 1 hora de coordenação, R$ 100 de infraestrutura e R$ 50 de IA por mês, com investimento inicial de R$ 15.000.

| Indicador | Valor estimado |
|---|---:|
| Custo mensal atual | R$ 5.288,33 |
| Custo mensal futuro | R$ 551,67 |
| Economia mensal | R$ 4.736,66 |
| Benefício líquido em 12 meses | R$ 41.839,96 |
| ROI em 12 meses | 278,93% |
| Prazo de retorno | 3,17 meses |

Os custos futuros são estimativas. 

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Os testes verificam a validação, o processamento, a reexecução, o tratamento de falhas, a integração simulada com a IA e os cálculos financeiros.

Na versão atual, a suíte automatizada foi simplificada para quatro testes: padronização, validação, processamento do lote simulado e custo do cenário manual. 

A amostra simulada contém 10 entradas: 5 sucessos, 1 duplicidade, 2 inválidas, 1 empresa não encontrada e 1 pendência. Os dados simulados não representam a situação cadastral real das empresas.

## Limitações

A validação é de formato, sem cálculo dos dígitos verificadores. O processamento real depende da disponibilidade e dos limites da BrasilAPI. O CSV mantém o último relatório de cada modo, sem histórico acumulado. As respostas da IA podem conter imprecisões e não substituem a análise humana, utilizando recursos free da Openrouter.


## Desenvolvimento

O desenvolvimento contou com o apoio de ferramentas de inteligência artificial, utilizadas na elaboração e revisão do código, na investigação de problemas técnicos e na documentação. As soluções foram ajustadas aos requisitos do desafio e verificadas por meio de testes automatizados e manuais.

## Demonstração online

A aplicação está disponível na web através do Streamlit
Community Cloud, permitindo sua utilização diretamente
pelo navegador, sem necessidade de instalação local.

[Acessar Radar Inteligente de Fornecedores](https://radar-inteligente-fornecedores-ulissesh.streamlit.app/)