"""Gera a base de dados sintética de vendas (data_raw/sales.csv)."""

import numpy as np
import pandas as pd
from pathlib import Path

def generate_sales_csv(
    n: int = 10_000,
    start: str = "2025-01-01",
    end: str = "2025-12-31",
    seed: int = 42,
    output_file: str = "sales.csv",
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    catalogo = {
        "Utilidades": {
            "products": ["Mochila Urban", "Suporte para Notebook"],
            "prices": [125.91, 146.90, 224.91, 237.41, 262.40],
        },
        "Acessórios": {
            "products": ["Headset Cloud", "Mouse Precision", "Teclado Mecânico Pro", "Webcam Full HD"],
            "prices": [151.91, 197.91, 251.91, 265.90, 346.39],
        },
        "Casa Inteligente": {
            "products": ["Luminária Smart", "Smart Speaker Mini"],
            "prices": [170.91, 189.90, 399.90, 419.89],
        },
        "Móveis": {
            "products": ["Cadeira Ergo", "Mesa Office"],
            "prices": [849.90, 892.39, 1139.90, 1199.90, 1259.90],
        },
        "Eletrônicos": {
            "products": ["Notebook Pulse 14"],
            "prices": [3149.91, 3324.90, 3674.90],
        },
    }

    categorias = list(catalogo.keys())
    cidades = [
        "São Paulo",
        "Salvador",
        "Recife",
        "Rio de Janeiro",
        "Brasília",
        "Curitiba",
        "Fortaleza",
        "Belo Horizonte",
    ]
    canais = ["site", "marketplace", "loja física", "aplicativo"]
    status = ["CONCLUIDO", "concluido", "Concluido", "cancelado", "Cancelado"]

    datas = pd.date_range(start, end, freq="D")
    datas_sorteadas= pd.to_datetime(rng.choice(datas.values, size=n))
    data_str = datas_sorteadas.strftime("%Y-%m-%d").to_numpy()

    invalidas = rng.random(n) < 0.03
    data_str[invalidas] = "data-invalida"

    cats_escolhidas = rng.choice(categorias, size=n)
    produtos = np.empty(n, dtype=object)
    precos = np.zeros(n, dtype=float)

    for i, cat in enumerate(cats_escolhidas):
        produtos[i] = rng.choice(catalogo[cat]["products"])
        precos[i] = rng.choice(catalogo[cat]["prices"])

    cliente_ids = [f"CLI-{num:03d}" for num in rng.integers(1, 101, size=n)]
    cidades = rng.choice(cidades, size=n)
    canais = rng.choice(canais, size=n)
    quantidades = rng.integers(1, 6, size=n)
    status_vals = rng.choice(status, size=n, p=[0.25, 0.25, 0.30, 0.10, 0.10])

    df = pd.DataFrame({
        "pedido_id": [f"PED-{i:04d}" for i in range(1, n + 1)],
        "data": data_str,
        "produto": produtos,
        "categoria": cats_escolhidas,
        "cliente_id": cliente_ids,
        "cidade": cidades,
        "canal": canais,
        "quantidade": quantidades,
        "preco_unitario": precos,
        "status": status_vals,
    })

    df.to_csv(output_file, index=False)
    return df

if __name__ == "__main__":
    generate_sales_csv(output_file=Path(__file__).resolve().parent.parent / "data_raw" / "sales.csv")