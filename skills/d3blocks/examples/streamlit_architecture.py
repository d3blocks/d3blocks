"""Streamlit + architecture (requires D3Blocks.architecture).

Requires: d3blocks streamlit with architecture support
Run: streamlit run streamlit_architecture.py
"""
import pandas as pd
import streamlit as st
from d3blocks import D3Blocks

st.set_page_config(page_title="D3Blocks - Architecture", layout="wide")
st.title("Architecture - D3Blocks")

if not hasattr(D3Blocks(), "architecture"):
    st.error("Installed d3blocks has no D3Blocks.architecture method.")
    st.stop()

df = pd.DataFrame(
    {
        "source": ["user", "api"],
        "target": ["api", "db"],
        "label": ["Place order", "Store order"],
        "kind": ["sync", "data"],
    }
)
nodes = {
    "user": {"label": "Customer", "icon": "user"},
    "api": {"label": "Orders API", "icon": "container", "group": "cloud"},
    "db": {"label": "Orders", "icon": "database", "group": "cloud"},
}
groups = {"cloud": {"label": "Production", "type": "cloud"}}
direction = st.sidebar.selectbox("Direction", ["LR", "TB"])
height = st.sidebar.slider("Chart height", 400, 1200, 600, 50)


@st.cache_data(show_spinner="Building architecture...")
def build(df, nodes, groups, direction):
    return D3Blocks().architecture(
        df,
        nodes=nodes,
        groups=groups,
        direction=direction,
        showfig=False,
        return_html=True,
        filepath=None,
        color_background="streamlit",
        dark_mode=False,
    )


html = build(df, nodes, groups, direction)
if hasattr(st, "iframe"):
    st.iframe(html, height=height, width="stretch")
else:
    import streamlit.components.v1 as components

    components.html(html, height=height, scrolling=False)
