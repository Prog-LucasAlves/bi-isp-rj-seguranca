from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
GOLD_DIR = BASE_DIR / "data" / "gold"

GOLD_ANUAL_FILE = GOLD_DIR / "resumo_anual.parquet"
GOLD_REGIAO_ANO_FILE = GOLD_DIR / "resumo_regiao_ano.parquet"
GOLD_MUNICIPIO_FILE = GOLD_DIR / "resumo_municipio.parquet"

NON_METRIC_COLS = {"fmun_cod", "fmun", "ano", "mes", "mes_ano", "regiao", "fase", "data_ref"}


def build_gold(df_silver: pd.DataFrame, save: bool = True) -> dict[str, pd.DataFrame]:
    """Cria tabelas agregadas na camada Gold otimizadas para o dashboard"""
    df = df_silver.copy()
    
    metric_cols = [c for c in df.select_dtypes(include="number").columns if c not in NON_METRIC_COLS]
    
    resumo_anual = pd.DataFrame()
    if "ano" in df.columns and metric_cols:
        resumo_anual = (df.groupby("ano", dropna=True, as_index=False)[metric_cols]
                        .sum(min_count=1)
                        .sort_values("ano"))
        
    resumo_regiao_ano = pd.DataFrame()
    if {"regiao", "ano"}.issubset(df.columns):
        resumo_regiao_ano = (df.groupby(["regiao", "ano"], dropna=True, as_index=False)[metric_cols]
                        .sum(numeric_only=True)
                        .sort_values(["ano", "regiao"]))
            
    resumo_municipio = pd.DataFrame()
    if "fmun" in df.columns and metric_cols:
        group_cols = [c for c in("fmun", "regiao", "ano") if c in df.columns]
        resumo_municipio = (df.groupby(group_cols, dropna=True, as_index=False)[metric_cols]
                        .sum(numeric_only=True))
        
    if save:
        GOLD_DIR.mkdir(parents=True, exist_ok=True)
        if not resumo_anual.empty:
            resumo_anual.to_parquet(GOLD_ANUAL_FILE, index=False)
        if not resumo_regiao_ano.empty:
            resumo_regiao_ano.to_parquet(GOLD_REGIAO_ANO_FILE, index=False)
        if not resumo_municipio.empty:
            resumo_municipio.to_parquet(GOLD_MUNICIPIO_FILE, index=False)
            
    return {
        "resumo_anual": resumo_anual,
        "resumo_regiao_ano": resumo_regiao_ano,
        "resumo_municipio": resumo_municipio,
    }
    
    
if __name__ == "__main__":
    import sys
    from pathlib import Path

    root_dir = Path(__file__).resolve().parent.parent
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    from src.bronze import load_bronze
    from src.silver import build_silver

    silver_df = build_silver(load_bronze())
    tables = build_gold(silver_df)
    for name, tbl in tables.items():
        print(f"Gold '{name}': {len(tbl)} linhas")
        