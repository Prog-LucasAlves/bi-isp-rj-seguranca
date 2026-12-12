import os
from pathlib import Path
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
GOLD_DIR = BASE_DIR / "data" / "gold"

MESES_PT = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def _load_gold_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    dim_path = GOLD_DIR / "dim_indicadores.parquet"
    anual_path = GOLD_DIR / "resumo_anual.parquet"
    regiao_ano_path = GOLD_DIR / "resumo_regiao_ano.parquet"
    municipio_path = GOLD_DIR / "resumo_municipio.parquet"
    mensal_path = GOLD_DIR / "resumo_mensal.parquet"

    df_dim = pd.read_parquet(dim_path) if dim_path.exists() else pd.DataFrame()
    df_anual = pd.read_parquet(anual_path) if anual_path.exists() else pd.DataFrame()
    df_regiao_ano = pd.read_parquet(regiao_ano_path) if regiao_ano_path.exists() else pd.DataFrame()
    df_municipio = pd.read_parquet(municipio_path) if municipio_path.exists() else pd.DataFrame()
    df_mensal = pd.read_parquet(mensal_path) if mensal_path.exists() else pd.DataFrame()
    return df_dim, df_anual, df_regiao_ano, df_municipio, df_mensal


@app.route("/")
def index():
    df_dim, df_anual, df_regiao_ano, df_municipio, df_mensal = _load_gold_tables()

    if df_anual.empty or df_dim.empty or df_municipio.empty:
        return render_template(
            "index.html",
            error="Camada Gold desatualizada. Execute: uv run python .\\src\\gold.py",
            data=None,
        )

    # Menu agrupado direto da tabela dim_indicadores (Gold)
    df_dim = df_dim.sort_values("ordem")
    grouped_metrics: dict[str, list[tuple[str, str]]] = {}
    for _, row in df_dim.iterrows():
        grouped_metrics.setdefault(row["categoria"], []).append((row["codigo"], row["nome"]))

    all_metrics = df_dim["codigo"].tolist()
    selected_metric = request.args.get("metrica", all_metrics[0])
    if selected_metric not in all_metrics:
        selected_metric = all_metrics[0]

    metric_meta = df_dim[df_dim["codigo"] == selected_metric].iloc[0]
    selected_metric_label = str(metric_meta["nome"])
    is_positive_metric = bool(metric_meta["positivo_se_subir"])

    # Período
    all_years = sorted(df_anual["ano"].dropna().astype(int).unique().tolist())
    ano_ini = request.args.get("ano_ini", type=int) or all_years[0]
    ano_fim = request.args.get("ano_fim", type=int) or all_years[-1]
    if ano_ini > ano_fim:
        ano_ini, ano_fim = ano_fim, ano_ini

    # Regiões
    regioes = (
        sorted(df_regiao_ano["regiao"].dropna().astype(str).unique().tolist())
        if not df_regiao_ano.empty and "regiao" in df_regiao_ano.columns
        else []
    )
    selected_regiao = request.args.get("regiao", "Todas")
    if selected_regiao != "Todas" and selected_regiao not in regioes:
        selected_regiao = "Todas"

    # Municípios disponíveis (filtrados pela região, se selecionada)
    mun_base = df_municipio.copy()
    if selected_regiao != "Todas" and "regiao" in mun_base.columns:
        mun_base = mun_base[mun_base["regiao"] == selected_regiao]
    municipios = sorted(mun_base["fmun"].dropna().astype(str).unique().tolist())

    selected_municipio = request.args.get("municipio", "Todos")
    if selected_municipio != "Todos" and selected_municipio not in municipios:
        selected_municipio = "Todos"

    # Recorte de período
    anual_period = df_anual[(df_anual["ano"] >= ano_ini) & (df_anual["ano"] <= ano_fim)]
    regiao_period = (
        df_regiao_ano[(df_regiao_ano["ano"] >= ano_ini) & (df_regiao_ano["ano"] <= ano_fim)]
        if not df_regiao_ano.empty
        else pd.DataFrame()
    )
    mun_period = df_municipio[(df_municipio["ano"] >= ano_ini) & (df_municipio["ano"] <= ano_fim)]

    # Série temporal anual (respeita Município > Região > Estado)
    if selected_municipio != "Todos":
        serie_df = (
            mun_period[mun_period["fmun"] == selected_municipio]
            .groupby("ano", as_index=False)[selected_metric]
            .sum()
            .sort_values("ano")
        )
        escopo_label = selected_municipio
    elif selected_regiao != "Todas" and not regiao_period.empty:
        serie_df = (
            regiao_period[regiao_period["regiao"] == selected_regiao]
            .groupby("ano", as_index=False)[selected_metric]
            .sum()
            .sort_values("ano")
        )
        escopo_label = selected_regiao
    else:
        serie_df = (
            anual_period.groupby("ano", as_index=False)[selected_metric]
            .sum()
            .sort_values("ano")
        )
        escopo_label = "Todo o Estado"

    # KPIs Analíticos
    total_estado = float(anual_period[selected_metric].sum()) if not anual_period.empty else 0.0
    total_valor = float(serie_df[selected_metric].sum()) if not serie_df.empty else 0.0
    participacao_estado = (total_valor / total_estado * 100) if total_estado > 0 else 0.0
    media_anual = float(serie_df[selected_metric].mean()) if not serie_df.empty else 0.0

    pico_ano, pico_valor = "-", 0.0
    if not serie_df.empty:
        pico_row = serie_df.loc[serie_df[selected_metric].idxmax()]
        pico_ano = str(int(pico_row["ano"]))
        pico_valor = float(pico_row[selected_metric])

    ultimo_ano, ultimo_valor = "-", 0.0
    variacao_yoy, variacao_positiva = None, None
    if len(serie_df) >= 1:
        ultimo_ano = str(int(serie_df.iloc[-1]["ano"]))
        ultimo_valor = float(serie_df.iloc[-1][selected_metric])
    if len(serie_df) >= 2:
        penultimo_valor = float(serie_df.iloc[-2][selected_metric])
        if penultimo_valor > 0:
            variacao_yoy = ((ultimo_valor - penultimo_valor) / penultimo_valor) * 100
            variacao_positiva = (variacao_yoy >= 0) if is_positive_metric else (variacao_yoy <= 0)

    # Sazonalidade Mensal (Jan–Dez)
    mensal_values = [0.0] * 12
    if not df_mensal.empty and {"ano", "mes", selected_metric}.issubset(df_mensal.columns):
        m_df = df_mensal[(df_mensal["ano"] >= ano_ini) & (df_mensal["ano"] <= ano_fim)]
        if selected_municipio != "Todos":
            m_df = m_df[m_df["fmun"] == selected_municipio]
        elif selected_regiao != "Todas" and "regiao" in m_df.columns:
            m_df = m_df[m_df["regiao"] == selected_regiao]

        m_agg = m_df.groupby("mes")[selected_metric].sum()
        for mes_num in range(1, 13):
            mensal_values[mes_num - 1] = float(m_agg.get(mes_num, 0.0))

    # Comparativo por Região no período
    regiao_labels, regiao_values = [], []
    if not regiao_period.empty and {"regiao", selected_metric}.issubset(regiao_period.columns):
        reg_agg = (
            regiao_period.groupby("regiao", as_index=False)[selected_metric]
            .sum()
            .sort_values(selected_metric, ascending=False)
        )
        regiao_labels = reg_agg["regiao"].astype(str).tolist()
        regiao_values = [float(v) for v in reg_agg[selected_metric].tolist()]

    # Dados do Mapa Coroplético (todos os 92 municípios no período selecionado)
    map_data = {}
    if {"fmun_cod", "fmun", selected_metric}.issubset(mun_period.columns):
        map_group_cols = ["fmun_cod", "fmun", "regiao"] if "regiao" in mun_period.columns else ["fmun_cod", "fmun"]
        map_agg = mun_period.groupby(map_group_cols, as_index=False)[selected_metric].sum()
        for _, row in map_agg.iterrows():
            cod = str(row["fmun_cod"]).strip()
            map_data[cod] = {
                "nome": str(row["fmun"]),
                "regiao": str(row.get("regiao", "-")),
                "valor": float(row[selected_metric]),
            }

    # Ranking Top 15 Municípios (no recorte de região/período)
    top_municipios_rows = []
    mun_rank_df = mun_period.copy()
    if selected_regiao != "Todas" and "regiao" in mun_rank_df.columns:
        mun_rank_df = mun_rank_df[mun_rank_df["regiao"] == selected_regiao]

    total_recorte_regiao = float(mun_rank_df[selected_metric].sum()) if not mun_rank_df.empty else 0.0
    group_cols = ["fmun", "regiao"] if "regiao" in mun_rank_df.columns else ["fmun"]
    top_df = (
        mun_rank_df.groupby(group_cols, as_index=False)[selected_metric]
        .sum()
        .sort_values(selected_metric, ascending=False)
        .head(15)
    )
    max_mun = float(top_df[selected_metric].max()) if not top_df.empty else 1.0
    for idx, row in enumerate(top_df.to_dict(orient="records"), start=1):
        val = float(row.get(selected_metric, 0))
        top_municipios_rows.append(
            {
                "rank": idx,
                "fmun": row.get("fmun", "-"),
                "regiao": row.get("regiao", "-"),
                "valor": val,
                "pct_total": (val / total_recorte_regiao * 100) if total_recorte_regiao > 0 else 0.0,
                "pct_bar": (val / max_mun * 100) if max_mun > 0 else 0.0,
            }
        )

    data = {
        "grouped_metrics": grouped_metrics,
        "selected_metric": selected_metric,
        "selected_metric_label": selected_metric_label,
        "regioes": regioes,
        "selected_regiao": selected_regiao,
        "municipios": municipios,
        "selected_municipio": selected_municipio,
        "escopo_label": escopo_label,
        "all_years": all_years,
        "ano_ini": ano_ini,
        "ano_fim": ano_fim,
        "total_valor": total_valor,
        "participacao_estado": participacao_estado,
        "media_anual": media_anual,
        "pico_ano": pico_ano,
        "pico_valor": pico_valor,
        "ultimo_ano": ultimo_ano,
        "ultimo_valor": ultimo_valor,
        "variacao_yoy": variacao_yoy,
        "variacao_positiva": variacao_positiva,
        "anos": serie_df["ano"].astype(str).tolist() if not serie_df.empty else [],
        "valores": [float(v) for v in serie_df[selected_metric].tolist()] if not serie_df.empty else [],
        "mensal_labels": MESES_PT,
        "mensal_values": mensal_values,
        "regiao_labels": regiao_labels,
        "regiao_values": regiao_values,
        "map_data": map_data,
        "top_municipios": top_municipios_rows,
    }

    return render_template("index.html", error=None, data=data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)