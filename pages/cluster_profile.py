from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

st.set_page_config(layout="wide")

if "df" not in st.session_state:
    @st.cache_data
    def load_dashboard_data():
        df = pd.read_parquet("data/characters_dashboard_ready.parquet")
        return df

    st.session_state.df = load_dashboard_data()

df = st.session_state.df

tab_cluster_choice = st.sidebar.number_input(
    "Tabular Cluster",
    min_value=0,
    max_value=df["final_tabular_cluster"].max()
)

cluster_df = df[df["final_tabular_cluster"] == tab_cluster_choice]

st.subheader(f"Cluster {tab_cluster_choice}: {len(cluster_df)} characters")

col_stats, col_pie = st.columns([1, 1])

with col_stats:
    ability_cols = [
        "stats.Ability Scores.STR",
        "stats.Ability Scores.DEX",
        "stats.Ability Scores.CON",
        "stats.Ability Scores.INT",
        "stats.Ability Scores.WIS",
        "stats.Ability Scores.CHA",
    ]
    base_combat_cols = ["stats.HP", "stats.AC", "stats.Movement", "stats.Weight"]

    cluster_means_ability = cluster_df[ability_cols].mean()
    global_means_ability = df[ability_cols].mean()
    cluster_means_base = cluster_df[base_combat_cols].mean()
    global_means_base = df[base_combat_cols].mean()

    plot_df = pd.DataFrame({
        "value": pd.concat([cluster_means_ability, global_means_ability]),
        "label": list(cluster_means_ability.index) * 2,
        "group": ["Cluster"] * len(cluster_means_ability) + ["Global"] * len(global_means_ability)
    })

    fig = px.line_polar(
        plot_df, r='value', theta='label', color='group', 
        line_close=True
    )

    st.plotly_chart(fig)

    profile_compare_df = pd.DataFrame(
        {
            "Cluster Average": cluster_means_base.round(1),
            "Global Dataset Average": global_means_base.round(1),
        }
    )
    st.dataframe(profile_compare_df)

with col_pie:
    class_counts = cluster_df["characteristics.Class"].value_counts()
    fig_pie = go.Figure(
        data=[
            go.Pie(
                labels=class_counts.index,
                values=class_counts.values,
                automargin=False,
                textinfo="none"
            )
        ]
    )
    st.plotly_chart(fig_pie)

st.subheader("The Blended Images")

match_frequencies = cluster_df["final_image_cluster"].value_counts(normalize=True) * 100
top_3_clusters = set(match_frequencies.head(3).index)
img_cluster = 0

if os.path.exists(os.path.join("var", "image_cluster_-1_blend.png")):
    img_cluster = -1

for p in Path("var").iterdir():
    for col in st.columns(5):
        with col:
            path = os.path.join("var", f"image_cluster_{img_cluster}_blend.png")
            if os.path.exists(path):
                percentage = match_frequencies.get(img_cluster, 0)
                badge_color = "green" if img_cluster in top_3_clusters else "blue"

                st.badge(
                    f"Image Cluster {img_cluster}: {percentage:.1f}%", color=badge_color
                )
                st.image(path, width="stretch")

                img_cluster += 1
            else:
                break
