# Radar Inteligente de Fornecedores

Protótipo para Compras: lê uma amostra CSV, consulta dados cadastrais, identifica pendências, apresenta relatório e permite perguntas simples com IA. O enunciado original está em `DESAFIO.md`.

## Instalação (Python 3.10+)

Na pasta do projeto, no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run src/dashboard.py
```

O primeiro comando cria um ambiente isolado, o segundo instala as dependências nele e o terceiro abre o painel no navegador. Não é necessário ativar o ambiente. Escolha `simulado` para a demonstração offline da BrasilAPI e clique em Processar CSV. O arquivo de entrada é `data/fornecedores.csv`. Para uma consulta real, escolha `real` e processe apenas essa amostra. Também é possível executar pelo terminal:

```powershell
.\.venv\Scripts\python.exe src/main.py --modo simulado
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

O primeiro comando gera o CSV consolidado; o segundo executa os testes sem chamadas externas.

## IA

Copie `.env.example` para `.env` (`Copy-Item .env.example .env` no PowerShell) e preencha `OPENROUTER_API_KEY` com sua chave. O modelo padrão é `openrouter/free`, sujeito à disponibilidade; altere `OPENROUTER_MODEL` se necessário. Não versione `.env`. Reinicie o painel se alterar a configuração.

O painel oferece duas perguntas predefinidas: “Quantos fornecedores foram processados?” e “Quais registros precisam de revisão?”. Python seleciona os dados correspondentes da base processada e os envia junto com a pergunta à OpenRouter. A IA escreve a resposta em linguagem natural usando somente esses dados. A chamada acontece apenas quando o usuário clica em “Consultar IA”. A IA não aprova nem reprova fornecedores. Sem chave ou conexão, o painel e os relatórios continuam disponíveis, mas a consulta à IA não funciona.

## Estrutura e decisões

- `validacao.py`: remove pontuação e valida 14 caracteres alfanuméricos ASCII, conforme o enunciado. Não verifica dígitos verificadores.
- `consulta_api.py`: consulta a BrasilAPI, guarda apenas os campos necessários, registra hora UTC, tenta novamente uma vez em falhas temporárias e interrompe o lote em caso de HTTP 429. Contém também respostas fictícias de demonstração.
- `main.py`: lê o CSV (categoria opcional), identifica duplicados, processa e sobrescreve a saída do modo escolhido. Cada entrada aparece uma vez no relatório, inclusive duplicados sinalizados, mas apenas uma consulta por CNPJ válido distinto por lote. A reexecução não acumula linhas; não preserva histórico.
- `dashboard.py`: Streamlit apresenta relatório, resumo, distribuição por UF, pendências, IA e benefício. Não requer servidor de API separado.
- `assistente_ia.py`: envia à OpenRouter uma das duas perguntas predefinidas e somente os dados necessários para respondê-la.
- `financeiro.py`: funções de cálculo mantidas do projeto original.
- `tests/test_radar.py`: testes básicos de validação, processamento, reexecução, API simulada, perguntas predefinidas, IA simulada e finanças.

CSV foi escolhido no lugar de SQLite porque o desafio pede uma amostra pequena e uma saída consolidada, não histórico ou múltiplos usuários. Não são guardados dados de sócios. Resultados reais e simulados são separados. Horário de consulta simulada representa a execução da simulação. Não há consultas para entradas inválidas, duplicadas ou suspensas, então a data fica vazia nesses casos.

## Amostra de resultado

`data/resultado_simulado.csv` contém 10 entradas: 5 sucessos, 1 duplicado, 2 inválidos, 1 não encontrado e 1 pendente por falha temporária. São 4 registros para revisão. Distribuição dos sucessos: RJ 2, SP 2, PR 1. Os cinco cadastros simulados são fictícios, associados a CNPJs da amostra original; não representam a situação cadastral real. Nenhuma disponibilidade real foi verificada nesta revisão.

## Estimativa de benefício

Atual: 500 × 8 / 60 = 66,67 h de consulta; 50 × 5 / 60 = 4,17 h extras; mais 3 h de coordenação = 73,83 h. Custo: (66,67 + 4,17) × R$ 70 + 3 × R$ 110 = R$ 5.288,33 (sem arredondamento intermediário).

Premissas futuras ilustrativas, não medidas: 50 revisões mensais de 5 minutos a R$ 70/h (R$ 291,67), 1 h de coordenação (R$ 110), infraestrutura R$ 100 e IA R$ 50. Assume que consultas automatizadas não exigem revisão individual adicional; estimativa inclui apenas essas atividades e custos, devendo ser validada em piloto.

| Indicador | Estimativa |
|---|---:|
| Custo futuro mensal | R$ 551,67 |
| Economia mensal | R$ 4.736,66 |
| Investimento inicial | R$ 15.000,00 |
| Benefício líquido em 12 meses | R$ 41.839,96 |
| ROI em 12 meses | 278,93% |
| Prazo de retorno | 3,17 meses |

Economia = custo atual - futuro; benefício líquido = economia × 12 - investimento; ROI = benefício líquido / investimento × 100; prazo = investimento / economia. Valores calculados com precisão interna e exibidos arredondados. A economia representa capacidade de trabalho liberada, não necessariamente redução efetiva de folha.

## Demonstração (até 5 minutos)

1. Explique o problema e mostre o CSV (40 s).
2. Processe em modo simulado e mostre os totais e pendências (1 min).
3. Execute novamente e mostre que o total continua igual (40 s).
4. Pergunte à IA sobre revisão e totais, se a chave estiver configurada (1 min).
5. Mostre a estimativa financeira e explique que é uma hipótese (1 min).

## Limitações e próximos passos

Sem histórico, autenticação, processamento de grandes lotes ou validação de dígitos verificadores. Próximos passos: validar custos e tempos com Compras, verificar a integração real com a API e o modelo configurado, melhorar tratamento de limites e avaliar armazenamento histórico caso necessário. O painel deve ser executado localmente antes da entrevista. Os testes usam chamadas simuladas e não consomem tokens. Antes da apresentação, configure a chave e teste uma consulta real à IA.

## Uso de IA no desenvolvimento

ChatGPT foi usado na implementação e simplificação do código, documentação e elaboração de testes. Nesta revisão, os testes foram executados e o CSV foi gerado. O candidato deve revisar as decisões e executar a demonstração antes de apresentar; não se presume que tenha realizado validações ainda não feitas.
