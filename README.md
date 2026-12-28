# Data Pilot
Painel de vendas em  Python com assistente em linguagem natural: você pergunta em português e o modelo escolhe qual função acionar no código antes de redigir a resposta. 

**Regra do projeto:** o Pyhton calcula e a IA apenas explica, com base no resultado das funções. 

# Funcionalidades:
* **Painel ('Consulte os seus dados'):** exibe 'Receita total', 'Pedidos' e 'Ticket médio', além de dois gráficos que reunem 'Receita por mês' e 'Top 5 cidades por receita'. Filtros de 'Categorias', 'Canal de compra', 'Cidades' e 'Ano | Mês', alteram os campos e gráficos do painel de vendas. 

* **Chat ('Converse com o IAssistente'):** perguntas em português sobre o conjunto de dados, com exibição da ferramenta utilizada para compor a resposta, quando aplicável. 

**Painel:** indicadores e gráficos (imagens/painel_01.png, imagens/painel_02.png) 

![alt text](imagens/painel_01.png)
![alt text](imagens/painel_02.png)

**Painel:** filtros (imagens/painel_03.png).

![alt text](imagens/painel_03.png)

**Chat:** conversa com chat IAssistente (imagens/chat_01.png, imagens/chat_02.png).

![alt text](imagens/chat_01.png)
![alt text](imagens/chat_02.png)

**Conferência:** painel confirmando a resposta do IAssistente (imagens/check_painel.png).

![alt text](imagens/check_painel.png)

# Origem dos dados:
Considerando que o desafio não fornece uma base de dados, o projeto cria uma base de dados sintéticos própria, contendo 10.000 pedidos dentro do período de 2025.

1. 'src/data_generate.py' gera 'data_raw/sales.csv', incluindo inconsistências como datas inválidas e variações de status. 
2. 'src/pre_process.py' converte datas, padroniza status, remove daods duplicados, cria 'mes' e 'receita' e salva em 'data/processed/sales.csv', com separador ';' e ',' como decimal. 

As métricas consideram pedidos concluídos. Registros com datas inválidas entram nos totais gerais, mas são desconsiderados nos recortes mensais. 

# Como executar o projeto: 
**1.** Requer o Python 3.12 ou superior. COmandos para PowerShell:
    git clone https://github.com/tatianereismarques/data-pilot.git
    cd data-pilot
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env

2. Abra o .env e informe a sua chave do OpenRouter:
    OPENROUTER_API_KEY=sua_chave
    OPENROUTER_MODEL=openrouter/free
O modelo gratuito tem limite de uso e varia de velocidade, então é possível que sua execução falhe. Nesse caso, envie a pergunta novamente.

3. Inicie o app (a base já está tratada no repositório)
    python -m streamlit run src/ap.py

# Ferramentas que o modelo pode chamar:
* receita_total: Soma da receita;
* total_pedidos: Quantidade de pedidos;
* ticket_medio: Valor médio por pedido;
* clientes_unicos: Número de clientes diferentes;
* taxa_cancelamento: Percentual de pedidos cancelados;
* receita_por_cliente: Receita média por cliente;
* produtos_vendidos: Unidades vendidas;
* receita_mensal: Receita mês a mês;
* top_cidades: As 5 cidades com maior receita;
* resumo_periodo: Receita, pedidos, ticket médio e itens vendidos entre dois meses.

Exemplos de perguntas ao IAssistente:
- Qual a taxa de cancelamento?
- Quais cidades mais vendem?
- Quantos pedidos foram realizados no primeiro trimestre de 2025?

# Melhorias implementadas:
* Métrica nova: receita média por cliente.
* Gráfico novo: as cinco cidades que mais vendem.
* Filtros no painel: categoria, perído (ano e mês), cidades e canal de compra. 
* Intenção nova: o chat filtra por período com a ferramenta resumo_periodo, que recebe o mês inicial e o final. 
* Portfólio: o presente README e prints do projeto funcional.
* Geração de base de dados sintética.

# Estrutura do projeto:

    data-pilot/ 
    ├── .streamlit/config.toml 
    ├── data_raw/sales.csv 
    ├── data_processed/sales_clean.csv 
    ├── imagens/ 
    ├── src/ 
    │ ├── data_generate.py 
    │ ├── pre_process.py 
    │ ├── metrics.py 
    │ ├── llm.py 
    │ └── app.py 
    ├── .env.example 
    ├── .gitignore 
    ├── pyproject.toml 
    ├── README.md 
    └── requirements.txt

# Tecnologias:
* Python
* Pandas
* Streamlit
* Plotly
* Requests
* OpenRouter

# Autoria:
Desenvolvido por Tatiane Reis Marques. 
https://github.com/tatianereismarques#data_pilot
