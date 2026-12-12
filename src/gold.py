from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
GOLD_DIR = BASE_DIR / "data" / "gold"

GOLD_ANUAL_FILE = GOLD_DIR / "resumo_anual.parquet"
GOLD_REGIAO_ANO_FILE = GOLD_DIR / "resumo_regiao_ano.parquet"
GOLD_MUNICIPIO_FILE = GOLD_DIR / "resumo_municipio.parquet"
GOLD_MENSAL_FILE = GOLD_DIR / "resumo_mensal.parquet"
GOLD_DIM_INDICADORES_FILE = GOLD_DIR / "dim_indicadores.parquet"

NON_METRIC_COLS = {"fmun_cod", "fmun", "ano", "mes", "mes_ano", "regiao", "fase", "data_ref"}

INDICADORES_CATALOGO = [
    ("letalidade_violenta", "Letalidade Violenta", "Crimes Contra a Vida", False),
    ("hom_doloso", "Homicídio Doloso", "Crimes Contra a Vida", False),
    ("cvli", "CVLI (Crimes Violentos Letais)", "Crimes Contra a Vida", False),
    ("latrocinio", "Latrocínio", "Crimes Contra a Vida", False),
    ("lesao_corp_morte", "Lesão Corporal Seguida de Morte", "Crimes Contra a Vida", False),
    ("hom_por_interv_policial", "Morte por Intervenção Policial", "Crimes Contra a Vida", False),
    ("feminicidio", "Feminicídio", "Crimes Contra a Vida", False),
    ("tentat_hom", "Tentativa de Homicídio", "Crimes Contra a Vida", False),
    ("tentativa_feminicidio", "Tentativa de Feminicídio", "Crimes Contra a Vida", False),
    ("hom_culposo", "Homicídio Culposo (Trânsito)", "Crimes Contra a Vida", False),
    ("total_roubos", "Total de Roubos", "Roubos", False),
    ("roubo_veiculo", "Roubo de Veículo", "Roubos", False),
    ("roubo_celular", "Roubo de Celular", "Roubos", False),
    ("roubo_transeunte", "Roubo a Transeunte", "Roubos", False),
    ("roubo_rua", "Roubo de Rua", "Roubos", False),
    ("roubo_em_coletivo", "Roubo em Coletivo", "Roubos", False),
    ("roubo_carga", "Roubo de Carga", "Roubos", False),
    ("roubo_comercio", "Roubo a Estabelecimento Comercial", "Roubos", False),
    ("roubo_residencia", "Roubo a Residência", "Roubos", False),
    ("roubo_banco", "Roubo a Banco", "Roubos", False),
    ("roubo_cx_eletronico", "Roubo a Caixa Eletrônico", "Roubos", False),
    ("roubo_conducao_saque", "Roubo com Condução para Saque", "Roubos", False),
    ("roubo_apos_saque", "Roubo Após Saque", "Roubos", False),
    ("roubo_bicicleta", "Roubo de Bicicleta", "Roubos", False),
    ("outros_roubos", "Outros Roubos", "Roubos", False),
    ("total_furtos", "Total de Furtos", "Furtos", False),
    ("furto_veiculos", "Furto de Veículos", "Furtos", False),
    ("furto_celular", "Furto de Celular", "Furtos", False),
    ("furto_transeunte", "Furto a Transeunte", "Furtos", False),
    ("furto_coletivo", "Furto em Coletivo", "Furtos", False),
    ("furto_bicicleta", "Furto de Bicicleta", "Furtos", False),
    ("outros_furtos", "Outros Furtos", "Furtos", False),
    ("registro_ocorrencias", "Total de Registros de Ocorrência", "Outros Crimes e Ocorrências", False),
    ("estelionato", "Estelionato", "Outros Crimes e Ocorrências", False),
    ("lesao_corp_dolosa", "Lesão Corporal Dolosa", "Outros Crimes e Ocorrências", False),
    ("lesao_corp_culposa", "Lesão Corporal Culposa", "Outros Crimes e Ocorrências", False),
    ("estupro", "Estupro", "Outros Crimes e Ocorrências", False),
    ("ameaca", "Ameaça", "Outros Crimes e Ocorrências", False),
    ("extorsao", "Extorsão", "Outros Crimes e Ocorrências", False),
    ("sequestro", "Sequestro", "Outros Crimes e Ocorrências", False),
    ("sequestro_relampago", "Sequestro Relâmpago", "Outros Crimes e Ocorrências", False),
    ("pessoas_desaparecidas", "Pessoas Desaparecidas", "Outros Crimes e Ocorrências", False),
    ("encontro_cadaver", "Encontro de Cadáver", "Outros Crimes e Ocorrências", False),
    ("encontro_ossada", "Encontro de Ossada", "Outros Crimes e Ocorrências", False),
    ("pol_militares_mortos_serv", "Policiais Militares Mortos em Serviço", "Outros Crimes e Ocorrências", False),
    ("pol_civis_mortos_serv", "Policiais Civis Mortos em Serviço", "Outros Crimes e Ocorrências", False),
    ("recuperacao_veiculos", "Recuperação de Veículos", "Produtividade Policial", True),
    ("apreensao_drogas", "Apreensão de Drogas", "Produtividade Policial", True),
    ("trafico_drogas", "Tráfico de Drogas", "Produtividade Policial", True),
    ("posse_drogas", "Posse de Drogas", "Produtividade Policial", True),
    ("apreensao_drogas_sem_autor", "Apreensão de Drogas sem Autor", "Produtividade Policial", True),
    ("apf", "Auto de Prisão em Flagrante (APF)", "Produtividade Policial", True),
    ("aaapai", "Apreensão de Adolescente (AAAPAI)", "Produtividade Policial", True),
    ("cmp", "Cumprimento de Mandado de Prisão (CMP)", "Produtividade Policial", True),
    ("cmba", "Cumprimento de Mandado de Busca (CMBA)", "Produtividade Policial", True),
]


def _build_dim_indicadores(metric_cols: list[str]) -> pd.DataFrame:
    available = set(metric_cols)
    rows = []
    mapped = set()

    for idx, (codigo, nome, categoria, positivo_se_subir) in enumerate(INDICADORES_CATALOGO, start=1):
        if codigo in available:
            rows.append(
                {
                    "ordem": idx,
                    "codigo": codigo,
                    "nome": nome,
                    "categoria": categoria,
                    "positivo_se_subir": positivo_se_subir,
                }
            )
            mapped.add(codigo)

    next_ordem = len(rows) + 1
    for codigo in sorted(available - mapped):
        rows.append(
            {
                "ordem": next_ordem,
                "codigo": codigo,
                "nome": codigo.replace("_", " ").title(),
                "categoria": "Outros Indicadores",
                "positivo_se_subir": False,
            }
        )
        next_ordem += 1

    return pd.DataFrame(rows)


def build_gold(df_silver: pd.DataFrame, save: bool = True) -> dict[str, pd.DataFrame]:
    """Cria tabelas fato e dimensão na camada Gold otimizadas para o dashboard e mapa."""
    df = df_silver.copy()

    if "fmun_cod" in df.columns:
        df["fmun_cod"] = df["fmun_cod"].astype("Int64").astype("string")

    metric_cols = [
        c for c in df.select_dtypes(include="number").columns if c not in NON_METRIC_COLS
    ]

    dim_indicadores = _build_dim_indicadores(metric_cols)

    resumo_anual = pd.DataFrame()
    if "ano" in df.columns and metric_cols:
        resumo_anual = (
            df.groupby("ano", dropna=True, as_index=False)[metric_cols]
            .sum(numeric_only=True)
            .sort_values("ano")
        )

    resumo_regiao_ano = pd.DataFrame()
    if {"regiao", "ano"}.issubset(df.columns) and metric_cols:
        resumo_regiao_ano = (
            df.groupby(["regiao", "ano"], dropna=True, as_index=False)[metric_cols]
            .sum(numeric_only=True)
            .sort_values(["ano", "regiao"])
        )

    resumo_municipio = pd.DataFrame()
    if "fmun" in df.columns and metric_cols:
        group_cols = [c for c in ("fmun_cod", "fmun", "regiao", "ano") if c in df.columns]
        resumo_municipio = (
            df.groupby(group_cols, dropna=True, as_index=False)[metric_cols]
            .sum(numeric_only=True)
        )

    resumo_mensal = pd.DataFrame()
    if {"ano", "mes"}.issubset(df.columns) and metric_cols:
        group_cols = [c for c in ("fmun", "regiao", "ano", "mes") if c in df.columns]
        resumo_mensal = (
            df.groupby(group_cols, dropna=True, as_index=False)[metric_cols]
            .sum(numeric_only=True)
        )

    if save:
        GOLD_DIR.mkdir(parents=True, exist_ok=True)
        if not dim_indicadores.empty:
            dim_indicadores.to_parquet(GOLD_DIM_INDICADORES_FILE, index=False)
        if not resumo_anual.empty:
            resumo_anual.to_parquet(GOLD_ANUAL_FILE, index=False)
        if not resumo_regiao_ano.empty:
            resumo_regiao_ano.to_parquet(GOLD_REGIAO_ANO_FILE, index=False)
        if not resumo_municipio.empty:
            resumo_municipio.to_parquet(GOLD_MUNICIPIO_FILE, index=False)
        if not resumo_mensal.empty:
            resumo_mensal.to_parquet(GOLD_MENSAL_FILE, index=False)

    return {
        "dim_indicadores": dim_indicadores,
        "resumo_anual": resumo_anual,
        "resumo_regiao_ano": resumo_regiao_ano,
        "resumo_municipio": resumo_municipio,
        "resumo_mensal": resumo_mensal,
    }


if __name__ == "__main__":
    import sys

    root_dir = Path(__file__).resolve().parent.parent
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    from src.bronze import load_bronze
    from src.silver import build_silver

    silver_df = build_silver(load_bronze())
    tables = build_gold(silver_df)
    for name, tbl in tables.items():
        print(f"Gold '{name}': {len(tbl)} linhas")