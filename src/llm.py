"""Conecta o chat ao OpenRouter e executa as ferramentas que o modelo solicita."""

import json
import os
from pathlib import Path
import pandas as pd
import requests
from dotenv import load_dotenv
import metrics

LOCAL = Path(__file__).resolve().parent
load_dotenv(LOCAL/".env")
load_dotenv(LOCAL.parent / ".env")

URL = "https://openrouter.ai/api/v1/chat/completions"
FILTROS = {"categorias" : "categoria", "canais" : "canal", "cidades" : "cidade", "meses" : "mes"}

FERRAMENTAS = {
    "receita_total": ("Faturamento (soma da receita) dos pedidos concluídos.", metrics.total_receita),
    "total_pedidos": ("Quantidade de pedidos concluídos.", metrics.total_pedidos),
    "ticket_medio": ("Valor médio por PEDIDO concluído.", metrics.ticket_medio),
    "receita_por_cliente": ("Receita média por CLIENTE.", metrics.ticket_cliente),
    "clientes_unicos": ("Número de clientes diferentes que compraram.", metrics.clientes_unicos),
    "produtos_vendidos": ("Quantidade de itens (unidades) vendidos.", metrics.produtos_vendidos),
    "taxa_cancelamento": ("Percentual de pedidos cancelados.", metrics.cancelamentos),
    "receita_mensal": ("Receita mês a mês. Use para evolução de melhor ou pior mês.", metrics.receita_mensal),
    "top_cidades": ("As 5 cidades com maior receita.", metrics.top_cidades)
}

def resumo_periodo(df: pd.DataFrame, mes_inicio: str, mes_fim: str) -> str:
    "Funçõa que implementa ferramenta nova, com indicadores de período"
    meses = df["mes"]. astype(str)
    periodo = df[(meses >= mes_inicio) & (meses <= mes_fim)]
    return json.dumps({
        "mes_inicio": mes_inicio,
        "mes_fim": mes_fim,
        "receita_total": float(metrics.total_receita(periodo)),
        "ticket_medio": round(float(metrics.ticket_medio(periodo)), 2),
        "pedidos": metrics.total_pedidos(periodo),
        "produtos_vendidos": metrics.produtos_vendidos(periodo),
    }, ensure_ascii=False)

def ferramenta_periodo(df: pd.DataFrame) -> dict:
    meses = sorted(df["mes"].dropna().astype(str).unique())
    mes = {"type": "string", "enum": meses}
    return {"type": "function", "function": {
        "name": "resumo_periodo",
        "description": "Receita, pedidos (vendas), ticket médio e itens vendidos em um período."
                        "Use para mês, trimestre, semestre, ano ou intervalo entre datas."
                        f"Meses disponíveis na base: { ','.join(meses)}.",
        "parameters": {"type": "object",
                       "properties": {"mes_inicio": mes, "mes_fim": mes},
                       "required": ["mes_inicio", "mes_fim"]},                                                      
    }}

def definir_ferramentas(df: pd.DataFrame) -> list:
    "Descreve as funções no formato de ferramentas, com os valores que existem na base"
    propriedades = {
        parametro: {
            "type": "array",
            "items": {"type": "string", "enum": sorted(df[coluna].dropna().astype(str).unique())},
            "description": f"Filtro opicional por {coluna}. Para um período, liste tdos os meses dele. Omita para considerar tudo.",
        }
        for parametro, coluna in FILTROS.items()
    }
    return [ferramenta_periodo(df)] + [
        {"type": "function", "function": {
            "name": nome,
            "description": descricao,
            "parameters": {"type": "object", "properties": propriedades},
        }}
        for nome, (descricao, _) in FERRAMENTAS.items()
    ]

def executar_ferramenta(nome: str, argumentos: str, df: pd.DataFrame) -> str:
    "Roda a função pedida pelo modelo. Erros voltam como texto para correção."
    try:

        if nome == "resumo_periodo":
            periodo = json.loads(argumentos or "{}")
            return resumo_periodo(df, periodo["mes_inicio"], periodo["mes_fim"])
        if nome not in FERRAMENTAS:
            raise ValueError(f"ferramenta desconhecida: {nome}")
        filtros = json.loads(argumentos or "{}")
        for parametro, valores in filtros.items():
            if parametro not  in FILTROS:
                raise ValueError(f"parametro desconecido: {parametro}")
            existentes = set(df[FILTROS[parametro]].dropna().astype(str))
            if not isinstance(valores, list) or not set(valores) <= existentes:
                raise ValueError(f"valor inválido m {parametro}: {valores}")

        resultado = FERRAMENTAS[nome][1](metrics.filtrar(df, **filtros))
        if isinstance(resultado, pd.DataFrame):
            resultado = resultado.round(2).to_dict(orient="records")
        elif not isinstance(resultado, int):
            resultado = round(float(resultado), 2)
        return json.dumps({"filtros": filtros, "resultado": resultado}, ensure_ascii=False)
    except (KeyError, ValueError, TypeError, AttributeError) as erro:
        return json.dumps({"erro": str(erro)}, ensure_ascii=False)

def chamar_api(mensagens: list, ferramentas: list) -> dict:
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("Defina OPENROUTER_API_KEY no arquivo .env")
    resposta = requests.post(
        URL, 
        headers={"Authorization": f"Bearer {chave}"},
        json={"model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
              "messages": mensagens, "tools": ferramentas},
        timeout=60,
    ) 

    if resposta.status_code == 429:
        raise RuntimeError("Limite do modelo gratuito atingido. Aguarde e tente novamente mais tarde.")
    if not resposta.ok:
        raise RuntimeError(f"Erro {resposta.status_code} do OpenRouter: {resposta.text[:300]}")
    dados = resposta.json()
    if not dados.get("choices"):
        raise RuntimeError(f"Resposta sem conteúdo: {dados.get("error", dados)}")
    return dados["choices"][0]["message"]
    
def responder_chat(historico: list, pergunta: str, df: pd.DataFrame) -> tuple[str, list]:
    "Devolve (resposta, ferramentas usadas)"
    sistema =(
        "Você é um assistente de vendas do Data Pilot. Responde em português do Brasil."
        "Para qualquer número, chame uma ferramenta; nunca calcule ou invente."
        "Se nenhuma ferramenta responder à pergunta, diga isso."
        "Valores em dinheiro são em reais."
        "Para perguntas sobre um périodo, use resumo_periodo."
        "Se o ano não for citado, use o mais recente da base."
    )

    mensagens = [{"role": "system", "content": sistema}]
    mensagens += [{"role": m["role"], "content": m["content"]} for m in historico [-6:]]
    mensagens.append({"role": "user", "content": pergunta})

    ferramentas = definir_ferramentas(df)
    usadas = []

    for _ in range(5):
        msg = chamar_api(mensagens, ferramentas)
        chamadas = msg.get("tool_calls")
        if not chamadas:
            if not msg.get("content"):
                raise RuntimeError("O modelo respondeu vazio. Tente novamente.")
            return msg["content"], usadas

        mensagens.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": chamadas})
        for chamada in chamadas:
            nome = chamada["function"]["name"]
            argumentos = chamada["function"].get("arguments")
            usadas.append(f"{nome} {argumentos or ''}".strip())
            mensagens.append({
                "role": "tool", "tool_call_id": chamada["id"],
                "content": executar_ferramenta(nome, argumentos, df)
            })
    raise RuntimeError("O modelo não concluiu a resposta. Reformule a sua pergunta.")