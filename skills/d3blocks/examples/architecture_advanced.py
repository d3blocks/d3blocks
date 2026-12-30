"""Advanced architecture: a DataFrame, diagram as code, and an enterprise map.

Requires: d3blocks with architecture support
Run: python architecture_advanced.py
"""
import pandas as pd
from d3blocks import D3Blocks

d3 = D3Blocks()
if not hasattr(d3, "architecture"):
    raise SystemExit(
        "This d3blocks build has no D3Blocks.architecture; upgrade or skip this example."
    )

# 1. From tables
df = pd.DataFrame(
    {
        "source": ["user", "api", "api"],
        "target": ["api", "db", "bus"],
        "label": ["Place order", "Store order", "OrderPlaced"],
        "protocol": ["HTTPS", "SQL", None],
        "kind": ["sync", "data", "async"],
        "step": [1, 2, 3],
    }
)
nodes = {
    "user": {"label": "Customer", "icon": "user"},
    "api": {"label": "Orders API", "tech": "FastAPI", "icon": "container", "group": "private"},
    "db": {"label": "Orders", "tech": "PostgreSQL", "icon": "database", "group": "private"},
    "bus": {"label": "Event bus", "icon": "eventbus", "group": "cloud"},
}
groups = {
    "cloud": {"label": "Production", "type": "cloud"},
    "private": {"label": "Private subnet", "type": "private_subnet", "parent": "cloud"},
}
d3.architecture(
    df, nodes=nodes, groups=groups, filepath="architecture_tables.html", title="Order service"
)

# 2. Diagram as code, with boxes and areas in columns
from d3blocks.architecture.blocks import Area, Box, Diagram

with Diagram(
    "Capability map",
    filepath="architecture_enterprise.html",
    columns=2,
    legend={"relation": "Drives"},
):
    with Area("Customer", color="#3a6ea5", columns=2) as customer:
        Box("Marketing")
        Box("Sales")
    with Area("Operations", color="#2f7d7a", columns=2) as operations:
        Box("Planning")
        Box("Delivery")
    Box("Technology", span=2)
    customer >> operations
