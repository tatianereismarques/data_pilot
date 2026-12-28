"""Limpa o sales.csv e salva em data_processed/sales_clean.csv."""

import pandas as pd
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data_raw" / "sales.csv")

print(df.head())
print(df.shape)
print(df.dtypes)
print(df.info())
print(df.columns.tolist())

df["data"] = pd.to_datetime(df["data"], errors="coerce")
df["mes"] = df["data"].dt.strftime("%Y-%m")
df["status"] = df["status"].str.strip().str.lower()
df = df.drop_duplicates()
df["receita"] = df["quantidade"] * df["preco_unitario"]

for col in ["categoria", "canal"]:
    df[col] = df[col].str.strip().str.title()

saida = BASE_DIR / "data_processed"
saida.mkdir(exist_ok=True)
df.to_csv(saida / "sales_clean.csv", index=False, sep=";", decimal=",")
print("Base de dados limpa com sucesso!")
