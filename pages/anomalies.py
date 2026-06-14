import os
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(layout="wide")

IMG_COLS = [
    "stats.Level",
    "stats.HP",
    "stats.AC",
    "stats.Movement",
    "stats.Weight",
    "stats.Ability Scores.STR",
    "stats.Ability Scores.DEX",
    "stats.Ability Scores.CON",
    "stats.Ability Scores.INT",
    "stats.Ability Scores.WIS",
    "stats.Ability Scores.CHA",
]
ABIL_COLS = IMG_COLS[5:]
ABIL_LABELS = [c.split(".")[-1] for c in ABIL_COLS]


@st.cache_data
def load_and_prep_data():
    df = pd.read_parquet("data/characters_dashboard_ready.parquet")

    existing_cols = [c for c in IMG_COLS if c in df.columns]
    df[existing_cols] = df[existing_cols].apply(pd.to_numeric, errors="coerce")

    expected_stats = df.groupby("final_image_cluster")[IMG_COLS].mean().round(1)

    tc_info = {}
    for tc, sub in df.groupby("final_tabular_cluster"):
        tc_info[tc] = {
            "top_classes": ", ".join(
                sub["characteristics.Class"].value_counts().head(2).index
            ),
            "expected_ic": sub["final_image_cluster"].mode()[0]
            if not sub.empty
            else None,
        }

    medoids = {}
    valid_img = df.dropna(subset=["final_image_cluster", "image_umap1", "image_umap2"])
    for ic, sub in valid_img.groupby("final_image_cluster"):
        cx, cy = sub["image_umap1"].mean(), sub["image_umap2"].mean()
        idx = ((sub["image_umap1"] - cx) ** 2 + (sub["image_umap2"] - cy) ** 2).idxmin()
        medoids[ic] = sub.loc[idx, ["name", "portrait_file"]].to_dict()

    return df, expected_stats, tc_info, medoids


def render_card(file, title, main, sub):
    path = os.path.join("portraits", str(file)) if pd.notna(file) else ""
    if os.path.exists(path):
        st.image(path, width=220, caption=title)
    else:
        st.info("No image found.")
    st.markdown(f"**{main}**  \n{sub}")


df, expected_stats, tc_info, medoids = load_and_prep_data()
anomalies = df[df["is_anomaly"]]

with st.sidebar:
    st.title("Anomalies Explorer")
    target = st.selectbox(
        "Select Anomaly Target", sorted(anomalies["name"].dropna().unique())
    )

row = anomalies[anomalies["name"] == target].iloc[0]
tc, ic = row["final_tabular_cluster"], row["final_image_cluster"]
exp_ic = tc_info.get(tc, {}).get("expected_ic")

col_metrics, col_portaits = st.columns([0.5, 1])
with col_metrics:
    st.subheader(f"Target: {target}")
    st.caption(
        f"Anomaly: Image cluster is {ic}, Tabular cluster is {tc}."
    )

    metrics = [
        ("Race", row.get("characteristics.Race", "N/A")),
        ("Identity", row.get("stats.Identity", "N/A")),
        (
            "A chance for table-image cluster pair to occur (less is worse)",
            f"{row.get('pair_chance', 0.0):.1f}%",
        ),
        ("Class", f"{row.get('characteristics.Class')}"),
        (
            f"Typical classes (Tabular cluster {tc})",
            tc_info.get(tc, {}).get("top_classes", "N/A"),
        ),
    ]

    metrics_tab = pd.DataFrame(metrics, columns=["Metric", "Value"])
    metrics_tab['Value'] = metrics_tab['Value'].astype(str)
    st.table(metrics_tab)


with col_portaits:
    p1, p2, p3 = st.columns(3)

    with p1:
        render_card(
            row["portrait_file"],
            f"{target} (Actual)",
            f"Current: Image cluster {ic}",
            "The character",
        )
    with p2:
        render_card(
            medoids.get(ic, {}).get("portrait_file"),
            medoids.get(ic, {}).get("name", "Unknown"),
            f"Typical: Image cluster {ic}",
            "Medoid characters from same image cluster",
        )
    with p3:
        render_card(
            medoids.get(exp_ic, {}).get("portrait_file"),
            medoids.get(exp_ic, {}).get("name", "Unknown"),
            f"Expected: Image cluster {exp_ic}",
            f"Medoid character from image cluster most popular with {target}'s tabular cluster.",
        )

st.divider()

col_radar, col_table = st.columns([1.2, 1])

act_s = df[df["name"] == target][IMG_COLS].iloc[0].fillna(0)
exp_s = (
    expected_stats.loc[exp_ic].fillna(0)
    if exp_ic in expected_stats.index
    else pd.Series(0, index=IMG_COLS)
)

with col_radar:
    st.subheader("Ability Scores Comparison")
    
    plot_df = pd.DataFrame({
        "value": pd.concat([act_s[ABIL_COLS], exp_s[ABIL_COLS]]),
        "label": ABIL_LABELS * 2,
        "group": ["Actual"] * len(ABIL_COLS) + [f"Expected (Image cluster {exp_ic})"] * len(ABIL_COLS)
    })

    fig = px.line_polar(
        plot_df, r='value', theta='label', color='group',
        line_close=True
    )

    fig.update_layout(height=350, margin=dict(t=30, b=30))

    st.plotly_chart(fig, width='stretch')

with col_table:
    st.subheader("Detailed Stat Deltas")
    diff_df = pd.DataFrame(
        {
            "Stat": [c.split(".")[-1] for c in IMG_COLS],
            "Actual": act_s.values,
            f"Expected (Image cluster {exp_ic})": exp_s.values,
            "Diff": (act_s - exp_s).round(1).values,
        }
    )
    st.dataframe(diff_df, hide_index=True, height=350, width='stretch')
st.divider()

st.subheader(f"Tabular cluster Distribution inside Image cluster {ic}")
tab_counts = (
    df[df["final_image_cluster"] == ic]["final_tabular_cluster"]
    .value_counts()
    .reset_index()
)
fig2 = go.Figure(
    go.Bar(x=tab_counts["final_tabular_cluster"].astype(str), y=tab_counts["count"])
)
fig2.update_layout(
    height=300,
    margin=dict(t=30, b=30),
    xaxis_title="Tabular Cluster",
    yaxis_title="Count",
)
fig2.add_vline(x=str(tc), line_dash="dash", line_color="red")
fig2.add_annotation(
    x=str(tc),
    y=1.0,
    yref="paper",
    text="Target Tabular cluster",
    showarrow=False,
    yshift=10,
    font=dict(color="red"),
)
st.plotly_chart(fig2, width='stretch')
