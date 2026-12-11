from pathlib import Path
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
SILVER_FILE = SILVER_DIR / "isp_municipio_mensal.parquet"

TEXT_COLS = {"fmun", "mes_ano", "regiao", "fase"}
ID_INT_COLS = {"fmun_cod", "ano", "mes"}


def _normalize_col(name: str) -> str:
    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def build_silver(df_bronze: pd.DataFrame, save: bool = True) -> pd.DataFrame:
    """Limpa, tipifica e padroniza os dados da camada Bronze para a camada Silver"""
    df = df_bronze.copy()
    df.columns = [_normalize_col(col) for col in df.columns]
    
    df = df.dropna(how="all").drop_duplicates()
    
    for col in TEXT_COLS:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()
            
    for col in ID_INT_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
            
    metric_cols = [c for c in df.columns if c not in TEXT_COLS | ID_INT_COLS]
    for col in metric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        
    if {"ano", "mes"}.issubset(df.columns):
        ano_str = df["ano"].astype("string")
        mes_str = df["mes"].astype("string").str.zfill(2)
        df["data_ref"] = pd.to_datetime(ano_str + "-" + mes_str + "-01", errors="coerce")
        
    if save:
        SILVER_DIR.mkdir(parents=True, exist_ok=True)
        df.to_parquet(SILVER_FILE, index=False)
        
    return df


if __name__ == "__main__":
    import sys
    from pathlib import Path

    root_dir = Path(__file__).resolve().parent.parent
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    from src.bronze import load_bronze

    bronze_df = load_bronze()
    silver_df = build_silver(bronze_df)
    print(f"Silver gerada: {len(silver_df)} linhas | {len(silver_df.columns)} colunas")
    print(f"Ficheiro guardado em: {SILVER_FILE}")