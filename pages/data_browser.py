import base64

import streamlit as st
import pandas as pd
import os

st.set_page_config(layout="wide")

PORTRAIT_DIR = "portraits"

@st.cache_data
def load_parquet():
    df = pd.read_parquet("data/characters_dashboard_ready.parquet")
    return df

def file_to_base64(filepath):
    if os.path.exists(filepath):
        with open(filepath, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:image/png;base64,{encoded}"
    return None


with st.spinner("Loading data..."):
    df = load_parquet()

df["portrait_file"] = df["portrait_file"].apply(
    lambda filename: file_to_base64(os.path.join(PORTRAIT_DIR, filename))
)

with st.container(border=True):
    col_a, col_b = st.columns([1, 5])

    with col_a:
        char_names = sorted(df["name"].unique().tolist())
        sel_char = st.selectbox("Choose character", char_names)

        sel_idx = df[df["name"] == sel_char].index
        row = df.iloc[sel_idx[0]]

        st.image(row["portrait_file"])

    with col_b:
        info_list = []
        for col in df.columns:
            if col == "portrait_file":
                continue
            val = row[col]
            info_list.append((col, val))

        info_df = pd.DataFrame(info_list, columns=["Feature", "Value"])
        info_df['Value'] = info_df['Value'].astype(str)
        
        st.dataframe(
            info_df,
            hide_index=True,
            column_config={
                "Feature": st.column_config.TextColumn("Feature"),
                "Value": st.column_config.TextColumn("Value"),
            },
        )

st.dataframe(
    df,
    column_config={
        "portrait_file": st.column_config.ImageColumn(),
    },
)
