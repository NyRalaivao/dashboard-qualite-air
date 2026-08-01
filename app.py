import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuration de la page (titre de l'onglet, layout large) ---
st.set_page_config(page_title="Qualité de l'air - Madagascar", layout="wide")
st.title("Dashboard Qualité de l'Air à Madagascar")

# --- Chargement et nettoyage des données ---
# @st.cache_data évite de recharger/renettoyer le CSV à chaque interaction de l'utilisateur
# (sans ça, chaque clic sur un menu relance TOUT le script depuis le début -> très lent)
@st.cache_data
def charger_donnees():
    df = pd.read_csv("aqi_export.csv")
    df = df.dropna(subset=["value"]).copy()
    df["full_datetime"] = pd.to_datetime(df["full_datetime"])
    df["exceeds_who_threshold"] = df["exceeds_who_threshold"].astype(str).str.strip().eq("True")
    return df

df = charger_donnees()

# --- Barre latérale : les menus de filtre ---
st.sidebar.header("Filtres")
ville = st.sidebar.selectbox("Ville", sorted(df["city_name"].unique()))
polluant = st.sidebar.selectbox("Polluant", sorted(df["pollutant_name"].dropna().unique()))

subset = df[(df["city_name"] == ville) & (df["pollutant_name"] == polluant)].sort_values("full_datetime")

# --- Indicateurs clés (KPIs) en haut de la page, sur 3 colonnes ---
col1, col2, col3 = st.columns(3)
col1.metric("Moyenne", f"{subset['value'].mean():.1f}")
col2.metric("Maximum", f"{subset['value'].max():.1f}")
col3.metric("Dépassements OMS", int(subset["exceeds_who_threshold"].sum()))

# --- Graphique principal ---
fig = px.line(subset, x="full_datetime", y="value", title=f"{polluant} — {ville}")
seuil_depasse = subset[subset["exceeds_who_threshold"]]
if not seuil_depasse.empty:
    fig.add_scatter(x=seuil_depasse["full_datetime"], y=seuil_depasse["value"],
                     mode="markers", marker=dict(color="red", size=6), name="Dépassement OMS")
st.plotly_chart(fig, use_container_width=True)

# --- Carte des villes ---
st.subheader("Carte de la qualité de l'air moyenne")
carte_data = (
    df[df["pollutant_code"] == "european_aqi"]
    .groupby(["city_name", "latitude", "longitude"])["value"]
    .mean().reset_index()
)
fig_carte = px.scatter_mapbox(
    carte_data, lat="latitude", lon="longitude", color="value", size="value",
    hover_name="city_name", color_continuous_scale="RdYlGn_r", zoom=4.5,
    mapbox_style="carto-positron"
)
st.plotly_chart(fig_carte, use_container_width=True)
