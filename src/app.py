"""Interface Streamlit, com o painel de vendas e chat com dados."""

from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from llm import responder_chat
from metrics import (filtrar, formatar_valores, receita_mensal,
                      ticket_medio, top_cidades, total_pedidos, total_receita)

PAINEL = "Consulte os seus dados"
CHAT = "Converse com o IAssistente"

st.set_page_config(page_title="Data Pilot", layout="wide", page_icon=":material/dashboard:")

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data_processed" / "sales_clean.csv", sep=";", decimal =",")

st.session_state.setdefault("pagina", PAINEL)
st.session_state.setdefault("mensagens", [])

with st.sidebar:
    st.subheader("Explore o Data pilot:", icon=":material/menu:")
    if st.button("Consulte os seus dados", icon=":material/bar_chart:", width="stretch"):
        st.session_state.pagina = PAINEL
    if st.button("Converse com o IAssistente", icon=":material/smart_toy:", width="stretch"):
        st.session_state.pagina = CHAT

pagina = st.session_state.pagina

def escapar(texto: str) -> str:
    return texto.replace("$", "\\$")

if pagina == PAINEL:
    st.header("Data Pilot", icon=":material/dashboard:")
    st.caption("Visão consolidada de vendas por categoria e período.")


    with st.expander("Filtros", icon=":material/filter_alt:"):
        colunas = st.columns(4)
        campos = [("Categorias", "categoria", "Todas as categorias"),
                  ("Canal de compra", "canal", "Todos os canais"),
                  ("Cidades", "cidade", "Todas as cidades"),
                  ("Ano | Mês", "mes", "Todo o período")]
        selecao = [col.multiselect(titulo, sorted(df[campo].dropna().unique()), placeholder=vazio)
                   for col, (titulo, campo, vazio) in zip (colunas, campos)
                ]
    df_filtrado=filtrar(df, *selecao)
  
    col1, col2, col3 = st.columns([1.5, 1, 1.5])
    col1.metric("Receita total", formatar_valores(total_receita(df_filtrado)), border=True, icon=":material/paid:")
    col2.metric("Pedidos", total_pedidos(df_filtrado), border=True, icon=":material/local_mall:")
    col3.metric("Ticket médio", formatar_valores(ticket_medio(df_filtrado)), border=True, icon=":material/sell:")

    st.divider()
    st.subheader("Receita por mês", icon=":material/calendar_month:")
    dados_mes = receita_mensal(df_filtrado)
    if dados_mes.empty:
        st.info("Não há dados de receita concluída para os filtros selecionados.")
    else:
        fig_mes = px.line(dados_mes, x="mes", y="receita", markers=True,
                          labels ={"mes" : "Mês", "receita" : "Receita (R$)"})
        fig_mes.update_layout(xaxis_type="category")
        st.plotly_chart(fig_mes, width="stretch")
        st.divider()

    st.subheader("Top 5 cidades por receita", icon=":material/share_location:") 
    fig_cidades = px.bar(top_cidades(df_filtrado).sort_values("receita"),
                         x="receita", y="cidade", orientation="h", text_auto=",.2f",
                         labels={"receita" : "Receita (R$)", "cidade" : "Cidade"})
    fig_cidades.update_layout(separators=",.")
    fig_cidades.update_traces(textposition="outside", cliponaxis=False)
    st.plotly_chart(fig_cidades, width="stretch")

else:
    st.header("Converse com o IAssistente", icon=":material/smart_toy:")
    st.caption("Pergunte sobre a base completa de vendas")

    def mostrar(msg: dict):
        with st.chat_message(msg["role"]):
            st.markdown(escapar(msg["content"]))
            if msg.get("ferramentas"):
                st.caption("Cálculo usado:")
                st.code("\n".join(msg["ferramentas"]), language=None)

    for msg in st.session_state.mensagens:
        mostrar(msg)

    pergunta = st.chat_input("Pergunte sobre as suas vendas.")
    if pergunta:
        usuario = {"role": "user", "content": pergunta}
        mostrar(usuario)
        try:
            with st.spinner("Consultando o IAssistente..."):
                historico = [m for m in st.session_state.mensagens if not m.get("erro")]
                resposta, usadas = responder_chat(historico, pergunta, df)
            nova = {"role": "assistant", "content": resposta, "ferramentas": usadas}
        except (RuntimeError, requests.RequestException) as erro:
            usuario["erro"]=True
            nova = {"role": "assistant", "content": f"Não foi possível responder. {erro}", "erro": True}
        mostrar(nova)
        st.session_state.mensagens += [usuario, nova]

with st.sidebar:
    st.html("""
    <style>
    .st-key-rodape {
        position: fixed;
        bottom: 1rem;
        width: 15rem;
    }
    </style>
    """)
    with st.container(key="rodape"):
        st.divider()
        st.caption("Desenvolvido por Tatiane Reis Marques \n"
                   "https://github.com/tatianereismarques")