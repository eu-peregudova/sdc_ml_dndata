import streamlit as st
import pandas as pd
from plotly.subplots import make_subplots
import plotly.express as px

st.set_page_config(layout="wide")

NUMERIC_COLS = [
    "stats.Level",
    "stats.HP",
    "stats.AC",
    "stats.Movement",
    "stats.Weight",
    "stats.XP reward",
    "stats.Ability Scores.STR",
    "stats.Ability Scores.DEX",
    "stats.Ability Scores.CON",
    "stats.Ability Scores.INT",
    "stats.Ability Scores.WIS",
    "stats.Ability Scores.CHA",
]
CATEGORICAL_COLS = ["characteristics.Race", "characteristics.Class", "stats.Identity"]

if "df" not in st.session_state:

    @st.cache_data
    def load_dashboard_data():
        return pd.read_parquet("data/characters_dashboard_ready.parquet")

    st.session_state.df = load_dashboard_data()

working_df = st.session_state.df.copy()

show_anomaly_only = st.sidebar.checkbox(
    "Show Anomalies Only",
    value=False,
    help="Characters whose visual style contradicts their stats (<1% occurrence pair).",
)
if show_anomaly_only:
    working_df = working_df[working_df["is_anomaly"]]

color_options = (
    ["Tabular Cluster", "Image Cluster", "Is Anomaly"]
    + CATEGORICAL_COLS
    + NUMERIC_COLS
)
color_selection = st.sidebar.selectbox("Color Graph By:", color_options, index=0)

# Format coloring columns cleanly for the legend title
if color_selection == "Tabular Cluster":
    working_df["ColorGroup"] = working_df["final_tabular_cluster"].apply(
        lambda x: f"Cluster {x}"
    )
elif color_selection == "Image Cluster":
    working_df["ColorGroup"] = working_df["final_image_cluster"].apply(
        lambda x: f"Cluster {x}"
    )
elif color_selection == "Is Anomaly":
    working_df["ColorGroup"] = working_df["is_anomaly"].map(
        {True: "Anomaly", False: "Normal Alignment"}
    )
else:
    working_df["ColorGroup"] = working_df[color_selection]

# Build hover labels
labels = []
for _, r in working_df.iterrows():
    is_anomaly = "YES" if r["is_anomaly"] else "No"
    labels.append(
        f"<b>{r['name']}</b><br>Race: {r['characteristics.Race']} | Class: {r['characteristics.Class']}<br>"
        f"HP: {r['stats.HP']} | AC: {r['stats.AC']}<br>───<br>"
        f"Tabular Group: Cluster {r['final_tabular_cluster']}<br>"
        f"Portrait Group: Cluster {r['final_image_cluster']}<br>Stat-Look Mismatch: {is_anomaly}"
    )
working_df["hover_text"] = labels

fig = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=("Image (UMAP)", "Tabular (PCA)"),
    horizontal_spacing=0.08,
)

fig1 = px.scatter(
    working_df, 
    x="image_umap1", 
    y="image_umap2", 
    color="ColorGroup", 
    custom_data=["hover_text"],
    color_continuous_scale="Viridis",
)

fig2 = px.scatter(
    working_df, 
    x="tabular_pc1", 
    y="tabular_pc2", 
    color="ColorGroup",
    custom_data=["hover_text"],
    color_continuous_scale="Viridis",
)

for trace in fig1.data:
    trace.update(
        hovertemplate="%{customdata[0]}<extra></extra>", 
        marker=dict(size=7, opacity=0.65, line=dict(width=0.4, color="white"))
    )
    fig.add_trace(trace, row=1, col=1)
    fig.update_xaxes(title_text="UMAP 1", row=1, col=1)
    fig.update_yaxes(title_text="UMAP 2", row=1, col=1)

for trace in fig2.data:
    trace.update(
        hovertemplate="%{customdata[0]}<extra></extra>",
        marker=dict(size=7, opacity=0.65, line=dict(width=0.4, color="white")),
        showlegend=False
    )
    fig.add_trace(trace, row=1, col=2)
    fig.update_xaxes(title_text="PCA 1", row=1, col=2)
    fig.update_yaxes(title_text="PCA 2", row=1, col=2)

fig.update_layout(
    height=600,
    plot_bgcolor="rgba(240,242,246,0.4)",
    margin=dict(l=20, r=20, t=40, b=20),
    hoverlabel=dict(bgcolor="white", font_size=12, font_family="monospace"),
    legend_title_text=color_selection,
)

st.plotly_chart(fig, width="stretch")
