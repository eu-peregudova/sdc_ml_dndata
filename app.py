import streamlit as st

pg = st.navigation(
    [
        st.Page("pages/data_browser.py"),
        st.Page("pages/cluster_profile.py"),
        st.Page("pages/clusters.py"),
        st.Page("pages/anomalies.py"),
    ]
)
pg.run()
