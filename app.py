import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Vendas de Videogames",
    page_icon="📊",
    layout="wide",
)

# --- Carregamento dos dados ---
@st.cache_data
def carregar_dados():
    return pd.read_csv("vgsales.csv")

df = carregar_dados()

# --- Filtros ---
st.sidebar.header("Filtros")

# Filtro de Console
consoles = sorted(df['Platform'].dropna().unique())
consoles_selecionados = st.sidebar.multiselect("Platform", consoles, default=consoles)

# Filtro de Gênero
generos = sorted(df['Genre'].dropna().unique())
generos_selecionados = st.sidebar.multiselect("Genre", generos, default=generos)

# DataFrame filtrado
df_filtrado = df[
    (df['Platform'].isin(consoles_selecionados)) &
    (df['Genre'].isin(generos_selecionados))
]

# --- Título ---
st.title("🎮 Dashboard de Vendas de Videogames")
st.markdown("Este dashboard apresenta as vendas de jogos por **plataforma**, **gênero** e outras métricas importantes.")

# --- Métricas Principais (KPIs) ---
st.subheader("📈 Métricas gerais (Vendas em NA)")

if not df_filtrado.empty:
    vendas_medio = df_filtrado['NA_Sales'].mean()
    vendas_maximo = df_filtrado['NA_Sales'].max()
    total_registros = df_filtrado.shape[0]
    genero_mais_frequente = df_filtrado['Genre'].dropna().mode()[0] if not df_filtrado['Genre'].dropna().empty else ""
else:
    vendas_medio, vendas_maximo, total_registros, genero_mais_frequente = 0, 0, 0, ""

col1, col2, col3, col4 = st.columns(4)
col1.metric("Vendas médias", f"{vendas_medio:,.2f}M")
col2.metric("Vendas máximas", f"{vendas_maximo:,.2f}M")
col3.metric("Total de registros", f"{total_registros:,}")
col4.metric("Gênero mais frequente", genero_mais_frequente)

# --- Gráfico 1: Vendas por Gênero ---
st.subheader("🎯 Vendas médias por gênero (NA)")
if not df_filtrado.empty:
    vendas_por_genero = df_filtrado.groupby('Genre')['NA_Sales'].mean().reset_index()
    fig_genero = px.bar(
        vendas_por_genero,
        x='Genre',
        y='NA_Sales',
        color='Genre',
        title="Vendas médias por gênero (NA)",
        labels={'NA_Sales': 'Vendas (em milhões)'},
    )
    fig_genero.update_layout(
        xaxis={'categoryorder': 'total descending'}
    )
    st.plotly_chart(fig_genero, use_container_width=True)
else:
    st.warning("Nenhum dado encontrado para os filtros selecionados.")

# --- Gráfico 2: Vendas por Ano ---
st.subheader("📅 Evolução das vendas por ano (NA)")
if not df_filtrado.empty and 'Year' in df_filtrado.columns:
    df_filtrado = df_filtrado.dropna(subset=['Year'])
    vendas_por_ano = df_filtrado.groupby('Year')['NA_Sales'].sum().reset_index()
    fig_ano = px.line(
        vendas_por_ano,
        x='Year',
        y='NA_Sales',
        markers=True,
        title="Vendas totais por ano (NA)",
        labels={'NA_Sales': 'Vendas (em milhões)', 'Year': 'Ano'},
    )
    st.plotly_chart(fig_ano, use_container_width=True)

# --- Gráfico 3: Top 10 Jogos ---
st.subheader("🏆 Top 10 jogos por vendas (NA)")
if not df_filtrado.empty:
    top10 = df_filtrado.nlargest(10, 'NA_Sales').sort_values(by='NA_Sales', ascending=False)
    fig_top10 = px.bar(
        top10,
        x='Name',
        y='NA_Sales',
        color='Platform',
        title="Top 10 Jogos - Vendas NA",
        labels={'NA_Sales': 'Vendas (em milhões)', 'Name': 'Jogo'},
    )
    fig_top10.update_layout(
        xaxis={'categoryorder': 'total descending'}
    )
    st.plotly_chart(fig_top10, use_container_width=True)

st.subheader("Tabela de Dados")
st.dataframe(df_filtrado, use_container_width=True)
