# Architecture

**System, cloud and enterprise architecture** diagrams: icons (or text boxes) inside nested boundaries, right-angled connectors with protocols, kinds and numbered steps. Input is **tables** (DataFrame + dicts) or **diagram as code**.

Use `flowgraph` for processes and Mermaid flowcharts. Prefer `python -m pydoc d3blocks.D3Blocks.architecture` when the method is present.

## Input: tables

**Connections** DataFrame:

| Column | Required | Role |
|--------|----------|------|
| `source` / `target` | yes | Name of a node or a group |
| `label` / `protocol` | no | What is exchanged, and how |
| `step` | no | Number in the flow; enables "Play flow" |
| `kind` | no | `sync`, `async`, `data`, `security`, `operations`, `relation`; sets line style and legend |
| `color` / `bidirectional` | no | Override the colour; arrow on both ends |

**`nodes`** (`{name: {...}}` or DataFrame with `name`): `label`, `tech`, `icon`, `shape` (`icon` or `box`), `group`, `color`, `tooltip`, `row`, `col`, `span`, `order`.

**`groups`**: `label`, `type`, `parent`, `color`, `fill`, `columns`, `row`, `col`, `span`, `order`. Types: `cloud`, `region`, `zone`, `vpc`, `public_subnet`, `private_subnet`, `cluster`, `security`, `onprem`, `dmz`, `vlan`, `rack`, `system`, `area`.

**Icons**: bundled names (`d3blocks.architecture.icons.ICONS`), an image file, or with `pip install diagrams` a vendor path such as `aws.compute.EC2`.

## Input: diagram as code

```python
from d3blocks.architecture.blocks import Cloud, Database, Diagram, Edge, Service, User

with Diagram("Web shop", filepath="webshop.html"):
    user = User("Customer")
    with Cloud("Production"):
        api = Service("API", tech="Python")
        db = Database("Orders")
    user >> Edge("Place order", protocol="HTTPS", step=1) >> api
    api >> Edge("Store", kind="data", step=2) >> db
```

Enterprise and capability maps: `Box`, `Area` and `columns=N` on the `Diagram` and on each `Area`.

## Useful config keys

| Key | Notes |
|-----|--------|
| `direction` | `'LR'`, `'TB'`, `'RL'`, `'BT'` |
| `columns` | Arrange the diagram in a grid of nested areas |
| `positions` | Dict or JSON file saved with the Positions button |
| `legend` | Own legend texts, such as `{'relation': 'Drives'}` |
| `icon_size` / `animate` / `show_edge_labels` / `show_legend` | Appearance |
| `dark_mode` / `color_background` / panels | standard UI |

For confidential diagrams pass `support=None` to `D3Blocks` or `Diagram`: the default page loads a script from an ad service.

`python -m d3blocks.architecture.playground` opens a local editor with a live diagram.

## Full runnable examples

`examples/architecture_advanced.py`, `examples/streamlit_architecture.py` when present.
