"""
Minimal Streamlit demo: embed a d3blocks architecture diagram built from editable tables.

Run from a machine with d3blocks + streamlit installed:

    streamlit run architecture_streamlit_demo.py

To write diagrams as code instead, use the playground:

    python -m d3blocks.architecture.playground

API notes (Streamlit 1.56+)
---------------------------
* Prefer ``st.iframe(html, height=700)`` for full HTML + JavaScript.
* Do **not** use ``st.html`` for this chart: it is not iframed, and JS is off unless
  ``unsafe_allow_javascript=True``. Fixed-position CSS would also overlay the Streamlit page.
* Always pass an explicit pixel height (or height="stretch").
"""

import pandas as pd

import streamlit as st
from d3blocks import D3Blocks
from d3blocks.architecture.icons import BOUNDARIES, ICONS, KINDS

# =============================================================================
# Import your data here
# =============================================================================
CONNECTIONS = pd.DataFrame(
    [
        ("Customer", "Web shop", "Open shop", "HTTPS", "sync", "1"),
        ("Web shop", "Orders API", "Place order", "REST", "sync", "2"),
        ("Orders API", "Orders", "Store order", "SQL", "data", "3"),
        ("Orders API", "Event bus", "OrderPlaced", None, "async", "4"),
        ("Event bus", "Shipping", "OrderPlaced", None, "async", "5"),
    ],
    columns=["source", "target", "label", "protocol", "kind", "step"],
)
NODES = pd.DataFrame(
    [
        ("Customer", "user", None, None),
        ("Web shop", "browser", "React", "Production"),
        ("Orders API", "container", "FastAPI", "Private subnet"),
        ("Orders", "database", "PostgreSQL", "Private subnet"),
        ("Event bus", "eventbus", None, "Production"),
        ("Shipping", "function", None, "Private subnet"),
    ],
    columns=["name", "icon", "tech", "group"],
)
GROUPS = pd.DataFrame(
    [("Production", "cloud", None), ("Private subnet", "private_subnet", "Production")],
    columns=["name", "type", "parent"],
)

# =============================================================================
# Streamlit configuration
# =============================================================================
st.set_page_config(page_title="D3Blocks - Architecture", layout="wide")

# =============================================================================
# Sidebar - chart controls
# =============================================================================
st.sidebar.subheader("Diagram")
title = st.sidebar.text_input("Title", "Order platform")
direction = st.sidebar.selectbox("Direction", ["LR", "TB", "RL", "BT"], index=0)
icon_size = st.sidebar.slider("Icon size", 32, 96, 56, 4)

st.sidebar.subheader("Appearance")
dark_mode = st.sidebar.selectbox(
    "Theme", ["light", "dark", "auto (follow OS)"], index=0
)
animate = st.sidebar.checkbox("Animation", value=True)
show_edge_labels = st.sidebar.checkbox("Connection labels", value=True)
show_legend = st.sidebar.checkbox("Legend", value=True)

# D3Blocks UI
st.sidebar.subheader("D3Blocks UI")
show_side_panel = st.sidebar.checkbox("Show D3Blocks controls", value=False)
show_top_panel = st.sidebar.checkbox("Show D3Blocks top panel", value=True)

# Streamlit iframe
st.sidebar.subheader("Display")
height = st.sidebar.slider(
    "Chart height", min_value=400, max_value=1200, value=700, step=50
)

# =============================================================================
# Editable tables
# =============================================================================
with st.expander("Edit the diagram"):
    options = st.column_config.SelectboxColumn
    st.caption("Connections")
    connections = st.data_editor(
        CONNECTIONS,
        num_rows="dynamic",
        column_config={"kind": options(options=list(KINDS))},
        key="connections",
    )
    st.caption("Blocks")
    nodes = st.data_editor(
        NODES,
        num_rows="dynamic",
        column_config={"icon": options(options=sorted(ICONS))},
        key="nodes",
    )
    st.caption("Boundaries")
    groups = st.data_editor(
        GROUPS,
        num_rows="dynamic",
        column_config={"type": options(options=list(BOUNDARIES))},
        key="groups",
    )


# =============================================================================
# Build D3Blocks architecture diagram
# =============================================================================
@st.cache_data(show_spinner="Building diagram...")
def build_architecture_html(connections, nodes, groups, dark_mode, **options):
    # Rows that are still being filled in are skipped.
    return D3Blocks().architecture(
        connections.dropna(subset=["source", "target"]),
        nodes=nodes.dropna(subset=["name"]),
        groups=groups.dropna(subset=["name"]),
        dark_mode={"light": False, "dark": True}.get(dark_mode, "auto"),
        color_background="streamlit",
        filepath=None,
        showfig=False,
        return_html=True,
        **options,
    )


# =============================================================================
# Main page
# =============================================================================
try:
    html = build_architecture_html(
        connections,
        nodes,
        groups,
        dark_mode,
        title=title,
        direction=direction,
        icon_size=icon_size,
        animate=animate,
        show_edge_labels=show_edge_labels,
        show_legend=show_legend,
        show_side_panel=show_side_panel,
        show_top_panel=show_top_panel,
    )
except ValueError as e:
    st.error(str(e))
    st.stop()
st.caption(
    "Interactive architecture diagram powered by D3Blocks and controlled by Streamlit."
)
if hasattr(st, "iframe"):
    st.iframe(html, height=height, width="stretch")
else:
    import streamlit.components.v1 as components

    st.warning(
        "st.iframe is missing (Streamlit < 1.56). Falling back to deprecated components.html."
    )
    components.html(html, height=height, scrolling=False)
