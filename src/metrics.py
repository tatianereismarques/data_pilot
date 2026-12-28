"""Calcula os filtros e as métricas usados pelo painel e pelo chat IAssistente."""

from decimal import Decimal
import pandas as pd

def filtrar(df:pd.DataFrame, categorias=None, canais=None, cidades=None, meses=None) -> pd.DataFrame:
    for coluna, valores in (("categoria", categorias), ("canal", canais),
                            ("cidade", cidades), ("mes", meses)):
        if valores:
            df=df[df[coluna].isin(valores)]
    return df

def pedidos_concluidos(df:pd.DataFrame) -> pd.DataFrame:
    return df[df["status"]=="concluido"].copy()

def total_receita(df: pd.DataFrame) -> Decimal:
    soma = pedidos_concluidos(df)["receita"].sum()
    return Decimal(str(soma)).quantize(Decimal("0.01"))

def total_pedidos(df:pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["pedido_id"].nunique())

def produtos_vendidos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["quantidade"].sum())

def clientes_unicos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)["cliente_id"].nunique())

def ticket_medio(df: pd.DataFrame) -> Decimal:
    pedidos = total_pedidos(df)
    return total_receita(df) / pedidos if pedidos else Decimal(0)

def ticket_cliente(df: pd.DataFrame) -> Decimal:
    clientes = clientes_unicos(df)
    return total_pedidos(df) / clientes if clientes else Decimal (0)

def cancelamentos (df: pd.DataFrame) -> float:
    total = df["pedido_id"].nunique()
    cancelados = df.loc[df["status"] == "cancelado", "pedido_id"].nunique()
    return (cancelados / total * 100) if total else 0.0

def receita_mensal(df: pd.DataFrame) -> pd.DataFrame:
    validos = pedidos_concluidos(df)
    return validos.groupby("mes", as_index=False)[["receita"]].sum().sort_values(by="mes")

def top_cidades(df: pd.DataFrame, limite: int = 5) -> pd.DataFrame:
    validos = pedidos_concluidos(df)
    por_cidade = validos.groupby("cidade", as_index=False)["receita"].sum()
    return por_cidade.sort_values("receita", ascending=False).head(limite)

def formatar_valores(valor) -> str:
    return f"R$ {valor:,.2f}".replace(",","TEMP").replace(".", ",").replace("TEMP", ".")