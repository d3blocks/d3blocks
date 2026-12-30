"""Architecture block.

System and cloud architecture diagrams. Every component is a service icon with
its name and technology, placed inside typed boundaries (cloud, region, VPC,
subnet, cluster, ...) and connected with right-angled, annotated connectors.
The input is a table of connections, optionally enriched with node and boundary
attributes.

Library     : d3blocks
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""

import base64
import json
import math
import re
from html import escape as html_escape
from pathlib import Path

import pandas as pd

try:
    from .._shared import check_dark_mode, dark_mode_flag, notebook_iframe, template_env
    from ..utils import (
        resolve_color_background,
        set_logo,
        set_path,
        update_config,
        write_html_file,
    )
    from .icons import BOUNDARIES, CATEGORIES, ICONS, KINDS
    from .vendor import vendor_icon
except ImportError:
    from _shared import check_dark_mode, dark_mode_flag, notebook_iframe, template_env
    from architecture.icons import BOUNDARIES, CATEGORIES, ICONS, KINDS
    from architecture.vendor import vendor_icon
    from utils import (
        resolve_color_background,
        set_logo,
        set_path,
        update_config,
        write_html_file,
    )


DIRECTIONS = ("LR", "TB", "RL", "BT")
IMAGE_TYPES = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
NODE_KEYS = ("name", "label", "tech", "icon", "shape", "group", "color", "tooltip")
GROUP_KEYS = ("label", "type", "parent", "color", "fill", "columns")
# Place inside the surrounding boundary, for nodes and groups.
PLACE_KEYS = ("row", "col", "span", "order")
SHAPES = ("icon", "box")
BOX_COLOR = "#4a7f86"
# Shorthand for the two subnet flavours.
BOUNDARY_ALIASES = {"subnet": "private_subnet"}


# %% Set configuration properties
def set_config(config={}, font={}, **kwargs):
    """Set the default configuration setting."""
    logger = kwargs.get("logger", None)
    config["chart"] = "architecture"
    config["title"] = kwargs.get("title", "Architecture - D3blocks")
    config["subtitle"] = kwargs.get("subtitle", None)
    config["filepath"] = set_path(kwargs.get("filepath", "architecture.html"), logger)
    config["figsize"] = kwargs.get("figsize", [None, None])
    config["showfig"] = kwargs.get("showfig", True)
    config["overwrite"] = kwargs.get("overwrite", True)
    config["notebook"] = kwargs.get("notebook", False)
    config["reset_properties"] = kwargs.get("reset_properties", True)
    config["font"] = {**{"size": 13}, **font}
    config["groups"] = kwargs.get("groups", None)
    config["positions"] = kwargs.get("positions", None)
    config["columns"] = kwargs.get("columns", None)
    config["direction"] = _check_direction(kwargs.get("direction", "LR"), logger)
    config["icon_size"] = kwargs.get("icon_size", 56)
    config["snap"] = kwargs.get("snap", True)
    config["show_edge_labels"] = kwargs.get("show_edge_labels", True)
    config["show_groups"] = kwargs.get("show_groups", True)
    config["show_title"] = kwargs.get("show_title", True)
    config["legend"] = kwargs.get("legend", None)
    config["show_legend"] = kwargs.get("show_legend", True)
    config["animate"] = kwargs.get("animate", True)
    # GUI
    config["color_background"] = kwargs.get("color_background", None)
    config["dark_mode"] = check_dark_mode(kwargs.get("dark_mode", True))
    config["save_button"] = kwargs.get("save_button", True)
    config["show_side_panel"] = kwargs.get("show_side_panel", True)
    config["show_top_panel"] = kwargs.get("show_top_panel", True)
    return config


# %% Node properties
def set_node_properties(df=None, nodes=None, groups=None, logger=None, **kwargs):
    """Set the node properties.

    Parameters
    ----------
    df : pd.DataFrame
        Connections with the columns 'source' and 'target'.
    nodes : dict or pd.DataFrame, optional
        Attributes per node: label, tech, icon, shape, group, color, tooltip, row, col, span, order.
    groups : dict or pd.DataFrame, optional
        Boundaries. A connection may end on a boundary, which is then not a node.

    Returns
    -------
    dict
        {node_name: {...properties...}}; may be edited, followed by d3.show().

    """
    df = _check_edges(df)
    attributes = _to_records(nodes, "nodes")
    given_groups = _to_records(groups, "groups")
    boundaries = set(given_groups)
    clash = sorted(boundaries & set(attributes))
    if clash:
        raise ValueError("architecture: %s used as both a node and a group." % clash)

    names = list(attributes)
    # Boundaries that are only mentioned by a node or as a parent.
    boundaries |= {
        str(a["group"]) for a in attributes.values() if a.get("group") is not None
    }
    boundaries |= {
        str(g["parent"]) for g in given_groups.values() if g.get("parent") is not None
    }
    for source, target in zip(df["source"], df["target"]):
        names += [source, target]

    properties = {}
    for name in dict.fromkeys(names):
        if name in boundaries and name not in attributes:
            continue
        given = attributes.get(name, {})
        unknown = sorted(set(given) - set(NODE_KEYS + PLACE_KEYS))
        if unknown and logger is not None:
            logger.warning(
                "architecture: node [%s] has unknown attribute(s) %s; ignored."
                % (name, unknown)
            )
        properties[name] = {
            "name": name,
            "label": _text(given.get("label")) or name,
            "tech": _text(given.get("tech")),
            "icon": given.get("icon") or "generic",
            "group": None if given.get("group") is None else str(given["group"]),
            "color": given.get("color"),
            "tooltip": _text(given.get("tooltip")),
            "shape": given.get("shape") or "icon",
            **{key: given.get(key) for key in PLACE_KEYS},
        }
    return properties


# %% Edge properties
def set_edge_properties(df=None, logger=None, **kwargs):
    """Set the edge properties.

    Returns
    -------
    pd.DataFrame
        Columns source, target, label, protocol, step, kind, color and
        bidirectional; may be edited, followed by d3.show().

    """
    df = _check_edges(df)
    out = df[["source", "target"]].copy()
    for column in ("label", "protocol", "step", "color"):
        values = df[column] if column in df.columns else [None] * len(df)
        out[column] = pd.Series(
            [_clean(v) for v in values], index=df.index, dtype=object
        )
    kinds = df["kind"] if "kind" in df.columns else [None] * len(df)
    out["kind"] = pd.Series(
        [_clean(v) or None for v in kinds], index=df.index, dtype=object
    )
    both = df["bidirectional"] if "bidirectional" in df.columns else [False] * len(df)
    out["bidirectional"] = pd.Series(
        [bool(_clean(v)) for v in both], index=df.index, dtype=object
    )
    return out


# %% Show
def show(df, **kwargs):
    """Build and show the chart.

    Parameters
    ----------
    df : pd.DataFrame
        Edge properties (output of set_edge_properties).
    config : dict
        Configuration keys.
    node_properties : dict or pd.DataFrame
        Node properties (output of set_node_properties).

    Returns
    -------
    str
        The generated HTML.

    """
    logger = kwargs.get("logger", None)
    node_properties = _node_properties_to_dict(kwargs.get("node_properties"))
    config = update_config(kwargs, logger).copy()
    data = prepare_data(df, node_properties, config, logger=logger)
    X = _script_json(data)
    config["logo_base64"] = set_logo(filepath=config.get("logo"))
    config["has_steps"] = any(e["step"] for e in data["edges"])
    return write_html(X, config, logger)


def prepare_data(df, node_properties, config, logger=None):
    """Validate the current properties and build the payload of the chart."""
    df = set_edge_properties(df)
    groups = _prepare_groups(config.get("groups"), node_properties, logger)
    positions = _load_positions(config.get("positions"))

    columns = _count(config.get("columns"), "columns", "the diagram")
    grid = columns is not None or any(
        g[key] is not None for g in groups for key in ("columns", "row", "col", "span")
    )
    style = {g["name"]: g for g in groups}
    outer = {g["name"]: g["parent"] for g in groups}

    icons, nodes = {}, []
    for name, given in node_properties.items():
        key = str(given.get("icon") or "generic")
        if key not in icons:
            icons[key] = _resolve_icon(key, name)
        shape = str(given.get("shape") or "icon").lower()
        if shape not in SHAPES:
            raise ValueError(
                "architecture: shape [%s] of node [%s] is unknown. Choose from %s."
                % (shape, name, list(SHAPES))
            )
        color = given.get("color")
        if color is None and shape == "box":
            # The colour of the closest area, so one colour per area is enough.
            around = given.get("group")
            around = [] if around is None else [around, *_ancestors(around, outer)]
            areas = [style[g]["color"] for g in around if style[g]["type"] == "area"]
            color = (areas or [BOX_COLOR])[0]
        nodes.append(
            {
                "name": name,
                "label": _text(given.get("label")) or name,
                "tech": _text(given.get("tech")),
                "icon": key,
                "group": given.get("group"),
                "shape": shape,
                "color": color or icons[key].get("color"),
                "tooltip": _text(given.get("tooltip")),
                **_place(given, name),
                "pos": positions.get(name),
            }
        )

    # Order of creation; without it, nodes come before groups.
    for i, item in enumerate(nodes + groups):
        item["order"] = i if item["order"] is None else item["order"]
    if grid:
        _check_cells(nodes, groups, logger)
    placed = [n for n in nodes if n["row"] is not None and n["col"] is not None]
    if not grid and placed and len(placed) < len(nodes):
        if logger is not None:
            missing = [n["name"] for n in nodes if n not in placed]
            logger.warning(
                "architecture: row and col are only used when every node has both; missing for %s."
                % missing
            )
        for n in nodes:
            n["row"] = n["col"] = None
    cells = {}
    for n in nodes:
        if n["row"] is not None and not grid:
            other = cells.setdefault((n["row"], n["col"]), n["name"])
            if other != n["name"]:
                raise ValueError(
                    "architecture: nodes [%s] and [%s] share row %s, col %s."
                    % (other, n["name"], n["row"], n["col"])
                )

    group_names = {g["name"] for g in groups}
    clash = sorted(group_names & set(node_properties))
    if clash:
        raise ValueError("architecture: %s used as both a node and a group." % clash)
    parents = {g["name"]: g["parent"] for g in groups}
    parents.update({n["name"]: n["group"] for n in nodes})
    # A boundary can only be drawn (and connected) when it holds a node.
    filled = set()
    for n in nodes:
        filled.update(_ancestors(n["name"], parents))
    conceptual = {n["name"] for n in nodes if n["shape"] == "box"}
    conceptual |= {g["name"] for g in groups if g["type"] == "area"}
    edges = []
    for row in df.to_dict(orient="records"):
        for end in (row["source"], row["target"]):
            if end not in node_properties and end not in group_names:
                raise ValueError(
                    "architecture: connection end [%s] is not a node or group." % end
                )
            if end in group_names and end not in filled:
                raise ValueError(
                    "architecture: connection ends on group [%s], which contains no nodes."
                    % end
                )
        for inner, outer in (
            (row["source"], row["target"]),
            (row["target"], row["source"]),
        ):
            if outer in _ancestors(inner, parents):
                raise ValueError(
                    "architecture: [%s] can not connect to the group [%s] that contains it."
                    % (inner, outer)
                )
        if row["kind"] is None:
            # A line between boxes or areas is a relationship, not a request.
            plain = {row["source"], row["target"]} & conceptual
            row["kind"] = "relation" if plain else "sync"
        if row["kind"] not in KINDS:
            if logger is not None:
                logger.warning(
                    "architecture: kind [%s] is unknown, 'sync' is used. Choose from %s."
                    % (row["kind"], list(KINDS))
                )
            row["kind"] = "sync"
        step = row["step"]
        if isinstance(step, float) and step.is_integer():
            step = int(step)
        row["step"] = None if step is None else str(step)
        row["label"] = _text(row["label"])
        row["protocol"] = _text(row["protocol"])
        edges.append(row)

    return {
        "nodes": nodes,
        "edges": edges,
        "groups": [g for g in groups if g["name"] in filled],
        "icons": icons,
        "kinds": _legend(config.get("legend")),
        "grid": grid,
        "columns": columns,
    }


def _script_json(value):
    """JSON for a script element; an escaped '<' can not open or close a tag or comment."""
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


def write_html(X, config, logger=None):
    """Write the html.

    Parameters
    ----------
    X : str
        JSON string with the chart data.
    config : dict
        Configuration keys.

    Returns
    -------
    str
        The generated HTML.

    """
    bg_dark, bg_light = resolve_color_background(config.get("color_background", None))
    save_button = config.get("save_button", True)
    options = {
        "fontsize": config["font"]["size"],
        "width": config["figsize"][0],
        "height": config["figsize"][1],
        "title": config["title"],
        "subtitle": config.get("subtitle"),
        "direction": _check_direction(config.get("direction", "LR"), logger),
        "iconSize": config.get("icon_size", 56),
        "snap": bool(config.get("snap", True)),
        "showEdgeLabels": bool(config.get("show_edge_labels", True)),
        "showGroups": bool(config.get("show_groups", True)),
        "showTitle": bool(config.get("show_title", True)),
        "showLegend": bool(config.get("show_legend", True)),
        "animate": bool(config.get("animate", True)),
    }
    content = {
        "json_data": X,
        "options": _script_json(options),
        "direction": options["direction"],
        "hasSteps": config.get("has_steps", False),
        "TITLE": html_escape(str(config["title"])),
        "COLOR_BACKGROUND_DARK": bg_dark,
        "COLOR_BACKGROUND_LIGHT": bg_light,
        "darkMode": dark_mode_flag(config.get("dark_mode", True)),
        "showSidePanel": "true" if config.get("show_side_panel", True) else "false",
        "showTopPanel": "true" if config.get("show_top_panel", True) else "false",
        "SUPPORT": config.get("support") or "",
        "SAVE_BUTTON_START": "" if save_button else "<!--",
        "SAVE_BUTTON_STOP": "" if save_button else "-->",
        "LOGO_BASE64": config["logo_base64"],
    }
    html = (
        template_env(__name__, __file__)
        .get_template("architecture.html.j2")
        .render(content)
    )
    write_html_file(config, html, logger)
    if config.get("notebook"):
        return notebook_iframe(html, config, "architecture")
    return html


# %% Helpers
def _clean(value):
    """Missing values (None, NaN, NaT) become None, NumPy scalars plain Python values."""
    if value is None or (pd.api.types.is_scalar(value) and pd.isna(value)):
        return None
    return value.item() if hasattr(value, "item") else value


def _text(value):
    value = _clean(value)
    return "" if value is None else str(value)


def _number(value, key, name):
    value = _clean(value)
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = math.nan
    if not math.isfinite(number):
        raise ValueError(
            "architecture: %s of node [%s] must be a number; got %r."
            % (key, name, value)
        )
    return number


def _legend(texts):
    """Connection kinds, with the legend texts of the user."""
    texts = texts or {}
    unknown = sorted(set(texts) - set(KINDS))
    if unknown:
        raise ValueError(
            "architecture: legend has unknown kind(s) %s. Choose from %s."
            % (unknown, list(KINDS))
        )
    return {
        kind: {**style, "label": str(texts[kind]), "named": True}
        if kind in texts
        else style
        for kind, style in KINDS.items()
    }


def _count(value, key, name):
    """Whole number of at least 1, or None."""
    number = _number(value, key, name)
    if number is None:
        return None
    if number < 1 or number != int(number):
        raise ValueError(
            "architecture: %s of [%s] must be a whole number of 1 or more; got %r."
            % (key, name, value)
        )
    return int(number)


def _fill(value, default, name):
    number = _number(value, "fill", name)
    if number is None:
        return default
    if not 0 <= number <= 1:
        raise ValueError(
            "architecture: fill of [%s] must be between 0 and 1; got %r."
            % (name, value)
        )
    return number


def _place(given, name):
    return {
        "row": _number(given.get("row"), "row", name),
        "col": _number(given.get("col"), "col", name),
        "span": _count(given.get("span"), "span", name),
        "order": _number(given.get("order"), "order", name),
    }


def _check_cells(nodes, groups, logger=None):
    """In a grid, row and col count within one boundary: all of its members need both."""
    members = {}
    for item in nodes:
        members.setdefault(item["group"], []).append(item)
    for item in groups:
        members.setdefault(item["parent"], []).append(item)
    for container, items in members.items():
        where = "the diagram" if container is None else "group [%s]" % container
        missing = [i["name"] for i in items if i["row"] is None or i["col"] is None]
        if missing:
            if len(missing) < len(items) and logger is not None:
                logger.warning(
                    "architecture: row and col are only used when everything in %s has both; missing for %s."
                    % (where, missing)
                )
            for item in items:
                item["row"] = item["col"] = None
            continue
        cells = {}
        for item in items:
            other = cells.setdefault((item["row"], item["col"]), item["name"])
            if other != item["name"]:
                raise ValueError(
                    "architecture: [%s] and [%s] share row %s, col %s in %s."
                    % (other, item["name"], item["row"], item["col"], where)
                )


def _check_direction(direction, logger=None):
    if str(direction).upper() in DIRECTIONS:
        return str(direction).upper()
    if logger is not None:
        logger.warning(
            "architecture: direction [%s] is unknown, 'LR' is used. Choose from %s."
            % (direction, list(DIRECTIONS))
        )
    return "LR"


def _check_edges(df):
    """Return the connections with text ends; ValueError when columns or ends are missing."""
    if df is None:
        raise ValueError("architecture: input data is required.")
    missing = [c for c in ("source", "target") if c not in getattr(df, "columns", [])]
    if missing:
        raise ValueError("architecture: missing required column(s) %s." % missing)
    df = df.reset_index(drop=True)
    for column in ("source", "target"):
        empty = df.index[df[column].isna()].tolist()
        if empty:
            raise ValueError(
                "architecture: column [%s] is empty in row(s) %s." % (column, empty)
            )
        df[column] = df[column].astype(str)
    return df


def _to_records(X, what):
    """Normalise a dict of dicts or a DataFrame (column or index 'name') to {name: {key: value}}."""
    if X is None:
        return {}
    if isinstance(X, pd.DataFrame):
        X = X.set_index("name") if "name" in X.columns else X
        X = X.to_dict(orient="index")
    if not isinstance(X, dict) or not all(isinstance(v, dict) for v in X.values()):
        raise ValueError(
            "architecture: %s must be a dict of dicts or a DataFrame." % what
        )
    return {
        str(name): {k: _clean(v) for k, v in attributes.items()}
        for name, attributes in X.items()
    }


def _node_properties_to_dict(node_properties):
    """Node properties by name; D3Blocks(frame=True) stores them as a DataFrame."""
    if node_properties is None:
        return {}
    if isinstance(node_properties, pd.DataFrame):
        node_properties = {
            row["name"]: row for row in node_properties.to_dict(orient="records")
        }
    return {
        str(name): {k: _clean(v) for k, v in attributes.items()}
        for name, attributes in node_properties.items()
    }


def _prepare_groups(groups, node_properties, logger=None):
    """Boundaries with resolved style, parents first; ValueError on unknown types or cycles."""
    given = _to_records(groups, "groups")
    for name, attributes in given.items():
        unknown = sorted(set(attributes) - set(GROUP_KEYS + PLACE_KEYS))
        if unknown and logger is not None:
            logger.warning(
                "architecture: group [%s] has unknown attribute(s) %s; ignored."
                % (name, unknown)
            )
    # Boundaries that are only referred to get the default style.
    for name in [g.get("parent") for g in given.values()] + [
        n.get("group") for n in node_properties.values()
    ]:
        if name is not None:
            given.setdefault(str(name), {})
    parents = {
        name: None if g.get("parent") is None else str(g["parent"])
        for name, g in given.items()
    }

    out = []
    for name, attributes in given.items():
        kind = str(attributes.get("type") or "system").lower()
        kind = BOUNDARY_ALIASES.get(kind, kind)
        if kind not in BOUNDARIES:
            raise ValueError(
                "architecture: group [%s] has unknown type [%s]. Choose from %s."
                % (name, kind, list(BOUNDARIES))
            )
        style = BOUNDARIES[kind]
        out.append(
            {
                **style,
                "name": name,
                "type": kind,
                "label": _text(attributes.get("label")) or name,
                "parent": parents[name],
                "color": attributes.get("color") or style["color"],
                "fill": _fill(attributes.get("fill"), style["fill"], name),
                "columns": _count(attributes.get("columns"), "columns", name),
                **_place(attributes, name),
                "depth": len(_ancestors(name, parents)),
            }
        )
    return sorted(out, key=lambda g: g["depth"])


def _ancestors(name, parents):
    """Names of all boundaries around a node or group, innermost first."""
    chain, current = [], parents.get(name)
    while current is not None:
        if current in chain or current == name:
            raise ValueError(
                "architecture: groups [%s] contain each other."
                % ", ".join(chain + [name])
            )
        chain.append(current)
        current = parents.get(current)
    return chain


def _resolve_icon(icon, name):
    """Bundled glyph, or an image file embedded as a data URI."""
    if icon.lower() in ICONS:
        category, glyph = ICONS[icon.lower()]
        return {"glyph": glyph, "color": CATEGORIES[category]}
    if icon.startswith("data:image/"):
        return {"image": icon}
    path = Path(icon).expanduser()
    mime = IMAGE_TYPES.get(path.suffix.lower())
    if mime is not None and "://" not in icon:
        if not path.is_file():
            raise ValueError(
                "architecture: icon file [%s] of node [%s] does not exist."
                % (icon, name)
            )
        return {"image": _data_uri(path, mime)}
    if re.fullmatch(r"\w+\.\w+\.\w+", icon):
        path = vendor_icon(icon)
        return {
            "image": _data_uri(path, IMAGE_TYPES[path.suffix.lower()]),
            "plate": True,
        }
    raise ValueError(
        "architecture: icon [%s] of node [%s] is unknown. Use a local image file (%s), a vendor block such as aws.compute.EC2, or one of %s."
        % (icon, name, ", ".join(IMAGE_TYPES), sorted(ICONS))
    )


def _data_uri(path, mime):
    return "data:%s;base64,%s" % (
        mime,
        base64.b64encode(path.read_bytes()).decode("ascii"),
    )


def _load_positions(positions):
    """Positions as {name: [x, y]}, from a dict or a JSON file saved in the chart."""
    if positions is None:
        return {}
    if isinstance(positions, (str, Path)):
        positions = json.loads(Path(positions).read_text(encoding="utf-8"))
    if not isinstance(positions, dict):
        raise ValueError(
            "architecture: positions must be a dict {node: [x, y]} or a JSON file with that content."
        )
    out = {}
    for name, xy in positions.items():
        if not isinstance(xy, (list, tuple)) or len(xy) != 2:
            raise ValueError(
                "architecture: position of [%s] must be [x, y]; got %r." % (name, xy)
            )
        out[str(name)] = [_number(xy[0], "x", name), _number(xy[1], "y", name)]
        if None in out[str(name)]:
            raise ValueError(
                "architecture: position of [%s] must be [x, y]; got %r." % (name, xy)
            )
    return out
