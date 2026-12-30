"""Tests for the Architecture block."""

import json
import re
import runpy
import sys
from pathlib import Path

import pandas as pd
import pytest

from d3blocks import D3Blocks
from d3blocks.architecture import Architecture, blocks
from d3blocks.architecture.icons import BOUNDARIES, CATEGORIES, ICONS

NODES = {
    "api": {
        "label": "Orders API",
        "tech": "FastAPI",
        "icon": "container",
        "group": "private",
    },
    "db": {"label": "Orders", "icon": "database", "group": "private"},
}
GROUPS = {
    "cloud": {"label": "Production", "type": "cloud"},
    "private": {"label": "Private subnet", "type": "subnet", "parent": "cloud"},
}


def _sample_df():
    return pd.DataFrame(
        {
            "source": ["web", "api"],
            "target": ["api", "db"],
            "label": ["Place order", None],
            "protocol": ["HTTPS", "TCP/5432"],
            "step": [1, None],
            "kind": ["sync", "data"],
        }
    )


def _tag(html, name):
    return json.loads(
        re.search(
            r'<script type="application/json" id="ar-%s">(.*?)</script>' % name,
            html,
            re.S,
        ).group(1)
    )


def _render(df=None, frame=False, **kwargs):
    d3 = D3Blocks(frame=frame, support=None, verbose="error")
    html = d3.architecture(
        _sample_df() if df is None else df,
        filepath=None,
        showfig=False,
        return_html=True,
        **kwargs,
    )
    return d3, html


@pytest.mark.parametrize("frame", [True, False])
def test_architecture_payload(frame):
    _, html = _render(nodes=NODES, groups=GROUPS, frame=frame)
    data = _tag(html, "data")
    nodes = {n["name"]: n for n in data["nodes"]}
    assert set(nodes) == {"web", "api", "db"}
    assert nodes["api"]["tech"] == "FastAPI"
    assert nodes["api"]["color"] == CATEGORIES["compute"]
    assert nodes["web"] == {
        **nodes["web"],
        "label": "web",
        "icon": "generic",
        "group": None,
        "row": None,
    }
    assert [(g["name"], g["type"], g["depth"]) for g in data["groups"]] == [
        ("cloud", "cloud", 0),
        ("private", "private_subnet", 1),
    ]
    assert [(e["label"], e["step"], e["kind"]) for e in data["edges"]] == [
        ("Place order", "1", "sync"),
        ("", None, "data"),
    ]


def test_architecture_registered_as_chart():
    assert (
        D3Blocks(chart="architecture", frame=False, support=None, verbose="error").chart
        is Architecture
    )


def test_architecture_output_is_self_contained():
    _, html = _render(nodes=NODES)
    assert not re.search(r'<(script|link)[^>]+(src|href)=["\']https?:', html)
    assert 'id="ar-svg"' in html


def test_architecture_properties_editable():
    d3, _ = _render(nodes=NODES, groups=GROUPS)
    d3.node_properties["db"]["icon"] = "cache"
    d3.edge_properties.loc[0, "label"] = "Changed"
    d3.config["groups"] = {**GROUPS, "cloud": {"label": "Staging", "type": "cloud"}}
    data = _tag(d3.show(), "data")
    assert {n["name"]: n["icon"] for n in data["nodes"]}["db"] == "cache"
    assert data["edges"][0]["label"] == "Changed"
    assert data["groups"][0]["label"] == "Staging"


def test_architecture_connection_to_group():
    df = pd.DataFrame({"source": ["private"], "target": ["logs"]})
    _, html = _render(df, nodes=NODES, groups=GROUPS)
    assert {n["name"] for n in _tag(html, "data")["nodes"]} == {"api", "db", "logs"}


def test_architecture_custom_icon_is_embedded(tmp_path):
    icon = tmp_path / "own.svg"
    icon.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
    _, html = _render(nodes={"api": {"icon": str(icon)}})
    assert _tag(html, "data")["icons"][str(icon)]["image"].startswith(
        "data:image/svg+xml;base64,"
    )


@pytest.mark.parametrize("icon", ["nope", "missing.svg", "https://example.com/a.svg"])
def test_architecture_invalid_icon(icon):
    with pytest.raises(ValueError, match="icon"):
        _render(nodes={"api": {"icon": icon}})


def test_architecture_positions_from_dict_and_file(tmp_path):
    path = tmp_path / "positions.json"
    path.write_text(json.dumps({"api": [10, 20]}))
    for positions in ({"api": (10, 20)}, str(path)):
        _, html = _render(positions=positions)
        assert {n["name"]: n["pos"] for n in _tag(html, "data")["nodes"]} == {
            "web": None,
            "api": [10, 20],
            "db": None,
        }
    with pytest.raises(ValueError, match="position"):
        _render(positions={"api": [1]})


def test_architecture_cells():
    cells = {
        "web": {"row": 0, "col": 0},
        "api": {"row": 0, "col": 1},
        "db": {"row": 1, "col": 1},
    }
    _, html = _render(nodes=cells)
    assert [(n["row"], n["col"]) for n in _tag(html, "data")["nodes"]] == [
        (0, 0),
        (0, 1),
        (1, 1),
    ]
    # Incomplete cells fall back to the automatic layout.
    _, html = _render(nodes={"web": {"row": 0, "col": 0}})
    assert all(n["row"] is None for n in _tag(html, "data")["nodes"])
    with pytest.raises(ValueError, match="share row"):
        _render(nodes={**cells, "db": {"row": 0, "col": 1}})


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"df": pd.DataFrame({"nope": [1]})}, "missing required column"),
        ({"df": pd.DataFrame({"source": ["a"], "target": [None]})}, "empty in row"),
        ({"groups": {"x": {"type": "nope"}}}, "unknown type"),
        (
            {"groups": {"x": {"parent": "y"}, "y": {"parent": "x"}}},
            "contain each other",
        ),
        ({"nodes": {"api": {}}, "groups": {"api": {}}}, "both a node and a group"),
        (
            {
                "df": pd.DataFrame({"source": ["api"], "target": ["private"]}),
                "nodes": NODES,
                "groups": GROUPS,
            },
            "contains it",
        ),
    ],
)
def test_architecture_invalid_input(kwargs, message):
    with pytest.raises(ValueError, match=message):
        _render(**kwargs)


def test_architecture_unknown_kind_and_direction_fall_back():
    _, html = _render(
        pd.DataFrame({"source": ["a"], "target": ["b"], "kind": ["nope"]}),
        direction="nope",
    )
    assert _tag(html, "data")["edges"][0]["kind"] == "sync"
    assert _tag(html, "options")["direction"] == "LR"


def test_architecture_escapes_html():
    df = pd.DataFrame({"source": ["</script><b>"], "target": ["b"]})
    _, html = _render(df, title="</title><i>")
    assert _tag(html, "data")["nodes"][0]["name"] == "</script><b>"
    assert "</title><i>" not in html


@pytest.mark.parametrize(
    "side, top", [(True, True), (True, False), (False, True), (False, False)]
)
def test_architecture_panel_flags_are_independent(side, top):
    _, html = _render(show_side_panel=side, show_top_panel=top)
    assert ('id="exportPanel"' in html) is side
    assert ('id="layoutPanel"' in html) is side
    assert ('class="top-panel"' in html) is top


@pytest.mark.parametrize(
    "dark_mode, flag", [(True, "true"), (False, "false"), ("auto", "auto")]
)
def test_architecture_dark_mode(dark_mode, flag):
    _, html = _render(dark_mode=dark_mode)
    assert 'data-dark-mode="%s"' % flag in html


def test_architecture_dark_mode_invalid():
    with pytest.raises(ValueError):
        _render(dark_mode="light")


def test_architecture_notebook():
    _, html = _render(notebook=True)
    assert "d3blocks-architecture" in getattr(html, "data", html)


@pytest.mark.parametrize("animate", [True, False])
def test_architecture_animate(animate):
    _, html = _render(animate=animate)
    assert _tag(html, "options")["animate"] is animate


def test_architecture_play_button_needs_steps():
    assert 'id="walkButton"' in _render()[1]
    assert 'id="walkButton"' not in _render(_sample_df().drop(columns="step"))[1]


def _diagram(**kwargs):
    return blocks.Diagram("Test", filepath=None, show=False, support=None, **kwargs)


def test_architecture_blocks_connections():
    with _diagram(direction="TB") as d:
        a, b, c = blocks.User("a"), blocks.Service("b"), blocks.Database("c")
        note = blocks.Edge("x", step=1, kind="data")
        a >> b >> c
        a << c
        a >> [b, c]
        [a, b] >> c
        a >> note >> b
        [a, b] >> note >> c
        a << note << b
    edges = _tag(d.html, "data")["edges"]
    pairs = [e["source"] + e["target"] for e in edges]
    assert pairs == ["ab", "bc", "ca", "ab", "ac", "ac", "bc", "ab", "ac", "bc", "ba"]
    assert [e["label"] for e in edges] == [""] * 7 + ["x"] * 4
    assert {(e["step"], e["kind"]) for e in edges[7:]} == {("1", "data")}
    assert _tag(d.html, "options")["direction"] == "TB"


def test_architecture_blocks_nesting_and_names():
    with _diagram() as d:
        with blocks.Cloud("Prod"), blocks.VPC("Net") as net:
            first, second = blocks.Worker("Worker"), blocks.Worker("Worker", tech="Go")
        outside = blocks.Logs("Logs")
        net >> outside
    data = _tag(d.html, "data")
    assert (first.name, second.name) == ("Worker", "Worker 2")
    assert [(n["label"], n["tech"], n["group"]) for n in data["nodes"]] == [
        ("Worker", "", "Net"),
        ("Worker", "Go", "Net"),
        ("Logs", "", None),
    ]
    assert [(g["name"], g["type"], g["parent"]) for g in data["groups"]] == [
        ("Prod", "cloud", None),
        ("Net", "vpc", "Prod"),
    ]
    assert data["edges"][0]["source"] == "Net"


def test_architecture_blocks_misuse():
    with pytest.raises(RuntimeError, match="inside"):
        blocks.User("a")
    with pytest.raises(TypeError, match="connected"):
        with _diagram() as d:
            blocks.User("a") >> "b"
    assert d.html is None
    with pytest.raises(TypeError, match="Write a connection"), _diagram():
        blocks.Edge("x") >> blocks.User("a")


def test_architecture_blocks_cover_all_icons_and_boundaries():
    classes = [c for c in vars(blocks).values() if isinstance(c, type)]
    assert {c.icon for c in classes if issubclass(c, blocks.Block)} == set(ICONS)
    assert {c.type for c in classes if issubclass(c, blocks.Boundary)} == set(
        BOUNDARIES
    )


def test_architecture_vendor_blocks():
    pytest.importorskip("diagrams")
    with _diagram() as d:
        blocks.aws.compute.EC2("Web") >> blocks.onprem.database.PostgreSQL(
            "DB", tech=""
        )
    data = _tag(d.html, "data")
    assert [(n["icon"], n["tech"]) for n in data["nodes"]] == [
        ("aws.compute.EC2", "EC2"),
        ("onprem.database.PostgreSQL", ""),
    ]
    assert all(
        i["image"].startswith("data:image/png;base64,") for i in data["icons"].values()
    )
    assert "EC2" in dir(blocks.aws.compute) and "compute" in dir(blocks.aws)
    for path in ("nope", "compute.Nope"):
        with pytest.raises(AttributeError):
            eval("blocks.aws." + path)
    for icon in ("aws.nope.EC2", "aws.compute.Nope"):
        with pytest.raises(ValueError, match="vendor module"):
            _render(nodes={"api": {"icon": icon}})


def test_architecture_vendor_blocks_without_diagrams(monkeypatch):
    monkeypatch.setitem(sys.modules, "diagrams", None)
    with pytest.raises(ValueError, match="pip install diagrams"):
        _render(nodes={"api": {"icon": "aws.compute.EC2"}})


@pytest.mark.parametrize(
    "path",
    sorted((Path(__file__).parents[2] / "examples").glob("architecture_*.py")),
    ids=lambda p: p.stem,
)
def test_architecture_examples_run(path, tmp_path, monkeypatch):
    if "pip install diagrams" in path.read_text(encoding="utf-8"):
        pytest.importorskip("diagrams")
    output = tmp_path / "example.html"
    monkeypatch.setattr(sys, "argv", [str(path), str(output)])
    runpy.run_path(str(path), run_name="__main__")
    assert len(_tag(output.read_text(encoding="utf-8"), "data")["nodes"]) > 10


def test_architecture_icons_are_complete():
    assert all(
        category in CATEGORIES and glyph.startswith("<")
        for category, glyph in ICONS.values()
    )
    assert all(
        {"color", "dash", "fill", "glyph"} <= set(style)
        for style in BOUNDARIES.values()
    )


# %% Boxes, areas and columns
def _grid(**options):
    with _diagram(columns=2, **options) as d:
        with blocks.Area("Drivers", color="#aa5500", columns=2, span=2) as drivers:
            one = blocks.Box("One", span=2)
            with blocks.Cloud("Nested"):
                blocks.Box("Two", color="#123456")
        with blocks.Area("Model") as model:
            blocks.Server("Three")
        four = blocks.Box("Four")
        drivers >> model
        one >> four
    return d


def _payload(html):
    text = re.search(r'id="ar-data"[^>]*>(.*?)</script>', html, re.S).group(1)
    return json.loads(text.replace("<\\/", "</"))


def test_architecture_boxes_and_areas():
    data = _payload(_grid().html)
    nodes = {n["name"]: n for n in data["nodes"]}
    groups = {g["name"]: g for g in data["groups"]}
    assert (data["grid"], data["columns"]) == (True, 2)
    # A box takes the colour of the closest area, also through another boundary.
    assert (nodes["One"]["shape"], nodes["One"]["color"]) == ("box", "#aa5500")
    assert nodes["Two"]["color"] == "#123456"
    assert nodes["Three"]["shape"] == "icon"
    assert nodes["Four"]["color"] == Architecture.BOX_COLOR
    assert (groups["Drivers"]["columns"], groups["Drivers"]["span"]) == (2, 2)
    assert nodes["One"]["span"] == 2
    # Blocks and boundaries keep the order in which they were written.
    order = sorted([*nodes.values(), *groups.values()], key=lambda x: x["order"])
    assert [x["name"] for x in order] == [
        "Drivers",
        "One",
        "Nested",
        "Two",
        "Model",
        "Three",
        "Four",
    ]


def test_architecture_without_columns_is_not_a_grid():
    with _diagram() as d:
        blocks.Box("One") >> blocks.Box("Two")
    assert _payload(d.html)["grid"] is False


def test_architecture_columns_from_dataframes():
    df = pd.DataFrame({"source": ["a"], "target": ["g"]})
    html = D3Blocks(frame=False, support=None).architecture(
        df,
        nodes={"a": {"shape": "box"}, "b": {"group": "g", "row": 1, "col": 2}},
        groups={"g": {"type": "area", "fill": 0.4, "order": -1}},
        columns=1,
        filepath=None,
        showfig=False,
        return_html=True,
    )
    data = _payload(html)
    assert data["groups"][0]["fill"] == 0.4
    assert data["groups"][0]["order"] == -1
    assert [(n["row"], n["col"]) for n in data["nodes"]] == [(None, None), (1, 2)]


@pytest.mark.parametrize(
    "node, group, message",
    [
        ({"shape": "star"}, {}, "shape"),
        ({"span": 0}, {}, "span"),
        ({}, {"columns": 1.5}, "columns"),
        ({}, {"fill": 2}, "fill"),
    ],
)
def test_architecture_grid_errors(node, group, message):
    df = pd.DataFrame({"source": ["a"], "target": ["b"]})
    with pytest.raises(ValueError, match=message):
        D3Blocks(frame=False, support=None).architecture(
            df,
            nodes={"a": {"group": "g", **node}},
            groups={"g": group},
            filepath=None,
            showfig=False,
        )


def test_architecture_grid_cells_are_per_boundary():
    def draw(second):
        with _diagram(columns=1):
            with blocks.Area("A"):
                blocks.Box("One", row=0, col=0)
            with blocks.Area("B"):
                blocks.Box("Two", row=0, col=0)
                blocks.Box("Three", row=0, col=second)

    draw(1)
    with pytest.raises(ValueError, match="share row"):
        draw(0)


def test_architecture_kind_follows_what_is_connected():
    with _diagram() as d:
        with blocks.Area("Area") as area:
            box = blocks.Box("Box")
        a, b = blocks.Server("a"), blocks.Server("b")
        a >> b >> box
        a >> area
        a >> blocks.Edge(kind="data") >> box
    kinds = [e["kind"] for e in _payload(d.html)["edges"]]
    assert kinds == ["sync", "relation", "relation", "data"]


def test_architecture_legend_texts():
    with _diagram(legend={"relation": "Drives"}) as d:
        blocks.Box("One") >> blocks.Box("Two")
    kinds = _payload(d.html)["kinds"]
    assert (kinds["relation"]["label"], kinds["relation"]["named"]) == ("Drives", True)
    assert kinds["data"]["label"] == "Data access"
    with pytest.raises(ValueError, match="unknown kind"):
        with _diagram(legend={"nope": "x"}):
            blocks.Box("One") >> blocks.Box("Two")


def test_architecture_text_can_not_break_out_of_script_elements():
    text = "<!--<script></script>"
    _, html = _render(nodes={"api": {"label": text}}, title=text, subtitle=text)
    for name in ("data", "options"):
        start = html.index('id="ar-%s">' % name) + len('id="ar-%s">' % name)
        assert "<" not in html[start : html.index("</script>", start)]
    labels = {n["name"]: n["label"] for n in _tag(html, "data")["nodes"]}
    assert labels["api"] == text
    assert _tag(html, "options")["title"] == text


def test_architecture_connection_to_implicit_parent():
    _, html = _render(
        pd.DataFrame({"source": ["cloud"], "target": ["ext"]}),
        nodes={"api": {"group": "private"}},
        groups={"private": {"parent": "cloud"}},
    )
    data = _tag(html, "data")
    assert {n["name"] for n in data["nodes"]} == {"api", "ext"}
    assert {g["name"] for g in data["groups"]} == {"cloud", "private"}
