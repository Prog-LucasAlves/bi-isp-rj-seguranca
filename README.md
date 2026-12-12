# 📊 Painel Analítico de Segurança Pública — ISP-RJ

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?style=flat&logo=flask&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Engineering-150458?style=flat&logo=pandas&logoColor=white)
![Parquet](https://img.shields.io/badge/Apache%20Parquet-Gold%20Layer-50ABF1?style=flat)
![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?style=flat&logo=render&logoColor=black)

Dashboard executivo e pipeline de engenharia de dados construídos sobre a **Base Municipal Mensal do Instituto de Segurança Pública do Rio de Janeiro (ISP-RJ)**, cobrindo os 92 municípios do estado.

🔗 **Demo ao vivo:** [bi-isp-rj-seguranca.onrender.com](https://bi-isp-rj-seguranca.onrender.com)

> 💡 *Dica: como o projeto está hospedado no plano gratuito do Render, o primeiro acesso após inatividade pode levar alguns segundos para inicializar.*

<!-- Descomente a linha abaixo após adicionar um print em docs/preview.png -->
<!-- ![Preview do Dashboard](docs/preview.png) -->

---

## 🏗️ Arquitetura de Dados (Medalhão)

O projeto separa completamente a engenharia de dados da camada de visualização web:

1. **Bronze (`src/bronze.py`):** Ingestão dos dados brutos oficiais do ISP-RJ (14.168 registros, 62 colunas).
2. **Silver (`src/silver.py`):** Limpeza, padronização de tipos, criação de chave temporal (`data_ref`) e exportação otimizada em `.parquet`.
3. **Gold (`src/gold.py`):** Modelagem analítica com tabelas fato e dimensão prontas para consumo de BI:
   - `dim_indicadores.parquet` — catálogo de negócio com nomes amigáveis, categorias e polaridade (se o aumento do indicador é positivo ou negativo).
   - `resumo_anual.parquet` — série histórica consolidada por ano.
   - `resumo_regiao_ano.parquet` — agregação por região do estado e ano.
   - `resumo_municipio.parquet` — agregação por município (`fmun_cod` IBGE), região e ano.
   - `resumo_mensal.parquet` — visão de sazonalidade mensal (Jan–Dez).
4. **Serving (`app.py`):** Aplicação Flask enxuta que consome exclusivamente a camada Gold, sem regras de negócio *hardcoded*.

---

## ✨ Funcionalidades do Dashboard

- **Filtros Dinâmicos:** Indicador (agrupado por categoria), Região, Município e Recorte de Período (Ano Inicial e Final).
- **KPIs Analíticos:** Total no período, participação percentual no estado, variação ano contra ano (YoY) com semântica de cor, média anual e ano de pico.
- **Visualizações Interativas:**
  - Evolução anual (Chart.js).
  - Sazonalidade mensal acumulada (Jan–Dez).
  - Comparativo horizontal por região.
  - **Mapa coroplético interativo dos 92 municípios do RJ** (Leaflet.js + Malha oficial do IBGE), com clique no mapa para filtrar o painel.
  - Ranking Top 15 municípios com barra proporcional e busca instantânea.

---

## 🛠️ Stack Tecnológica

- **Linguagem & Ambiente:** Python, `uv`
- **Engenharia de Dados:** Pandas, PyArrow (Apache Parquet)
- **Web & Deploy:** Flask, Gunicorn, Render
- **Frontend & Dataviz:** HTML5, CSS3, Chart.js, Leaflet.js, API de Malhas do IBGE

---

## 🚀 Como Executar Localmente

```bash
# 1. Clone o repositório
git clone [https://github.com/Prog-LucasAlves/bi-isp-rj-seguranca.git](https://github.com/Prog-LucasAlves/bi-isp-rj-seguranca.git)
cd bi-isp-rj-seguranca

# 2. Instale as dependências com uv
uv sync

# 3. (Opcional) Execute o pipeline completo para regerar as camadas Silver e Gold
uv run python .\src\gold.py

# 4. Inicie o servidor Flask
uv run python app.py