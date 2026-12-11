"""Tree block.

Library     : d3blocks
Author      : E.Taskesen
Mail        : erdogant@gmail.com
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""
from jinja2 import Environment, PackageLoader
import json

try:
    from .. utils import convert_dataframe_dict, set_path, pre_processing, update_config, set_labels, write_html_file, vec2flare_v2, is_circular, include_save_to_svg_script, set_logo, resolve_color_background
except:
    from utils import convert_dataframe_dict, set_path, pre_processing, update_config, set_labels, write_html_file, vec2flare_v2, is_circular, include_save_to_svg_script, set_logo, resolve_color_background


# %% Set configuration properties
def set_config(config={}, margin={}, font={}, border={}, **kwargs):
    """Set the default configuration setting."""
    logger = kwargs.get('logger', None)
    # Store configurations
    config['chart'] ='tree'
    config['title'] = kwargs.get('title', 'Tree - D3blocks')
    config['filepath'] = set_path(kwargs.get('filepath', 'tree.html'), logger)
    config['figsize'] = kwargs.get('figsize', [1000, 600])
    config['showfig'] = kwargs.get('showfig', True)
    config['overwrite'] = kwargs.get('overwrite', True)
    config['cmap'] = kwargs.get('cmap', 'Set1')
    config['reset_properties'] = kwargs.get('reset_properties', True)
    config['margin'] = {**{"top": 40, "right": 10, "bottom": 10, "left": 10}, **margin}
    config['font'] = {**{'size': 10}, **font}
    config['notebook'] = kwargs.get('notebook', False)
    config['hierarchy'] = kwargs.get('hierarchy', [1, 2, 3, 4, 5])
    config['link_length'] = kwargs.get('link_length', 180)
    # [dark_hex, light_hex] for center / top panel / side panels per theme.
    # None → defaults matching tree.css (--bg dark #222, light #fff).
    config['color_background'] = kwargs.get('color_background', None)
    config['dark_mode'] = kwargs.get('dark_mode', True)
    config['save_button'] = kwargs.get('save_button', True)
    config['show_side_panel'] = kwargs.get('show_side_panel', True)
    config['show_top_panel'] = kwargs.get('show_top_panel', True)
    # unique_nodes=True  → original global-unique labels; edge width from weight/frequency.
    # unique_nodes=False → allow same label under different parents (path-based).
    config['unique_nodes'] = kwargs.get('unique_nodes', False)
    # Optional edge-width scale when unique_nodes=True: [min_px, max_px]
    config['edge_width_range'] = kwargs.get('edge_width_range', [1.0, 8.0])
    return config


# %% Set Edge properties
def set_edge_properties(df, **kwargs):
    """Set the edge properties.

    Parameters
    ----------
    df : pd.DataFrame()
        Input data containing the following columns:
        'source'
        'target'
        'weight'
    logger : Object, (default: None)
        Logger.

    Returns
    -------
    df : pd.DataFrame()
        DataFrame.

    """
    logger = kwargs.get('logger', None)
    df = df.copy()
    df = pre_processing(df, labels=df.columns.values[:-1].astype(str))
    return df


def set_node_properties(df, **kwargs):
    """Set the node properties.

    Parameters
    ----------
    df : pd.DataFrame()
        Input data containing the following columns:
        'source'
        'target'

    Returns
    -------
    dict_labels : dictionary()
        Dictionary containing the label properties.

    """
    # Get unique label (styling is shared by name; hierarchy may still
    # contain multiple instances of the same label under different parents
    # when unique_nodes=False)
    col_labels = kwargs.get('labels', ['source', 'target'])
    logger = kwargs.get('logger', None)
    uilabels = set_labels(df, col_labels=col_labels, logger=logger)

    dict_labels = {}
    for i, label in enumerate(uilabels):
        dict_labels[label] = {'id': i,
                              'label': label,
                              'color': '#D33F6A',
                              'size': 10,
                              'tooltip': label,
                              'edge_size': 1,
                              'edge_color': '#000000',
                              'opacity': 0.95}

    return dict_labels


def _normalize_weights(df, width_range=(1.0, 8.0)):
    """Map edge weights to a stroke-width range. Returns dict (source, target) -> width."""
    if 'weight' not in df.columns:
        return {}
    w = df['weight'].astype(float)
    wmin, wmax = float(w.min()), float(w.max())
    lo, hi = float(width_range[0]), float(width_range[1])
    if wmax <= wmin:
        # Constant weight → mid-range
        mid = (lo + hi) / 2.0
        return {(str(r['source']), str(r['target'])): mid for _, r in df.iterrows()}
    scale = (hi - lo) / (wmax - wmin)
    out = {}
    for _, r in df.iterrows():
        key = (str(r['source']), str(r['target']))
        out[key] = lo + (float(r['weight']) - wmin) * scale
    return out


def _props_for(name, node_properties, edge_size=1):
    """Build the visual property dict for a hierarchy node."""
    p = node_properties.get(name) if node_properties else None
    if p is None:
        return {
            'node_color': '#D33F6A',
            'node_size': 10,
            'tooltip': name,
            'edge_size': edge_size,
            'edge_color': '#000000',
            'node_opacity': 0.95,
        }
    if p.get('tooltip') == p.get('label'):
        tooltip = p['tooltip']
    elif p.get('tooltip') == '':
        tooltip = ''
    else:
        tooltip = name + '<br>' + str(p.get('tooltip', ''))
    # Prefer explicit edge_size from weight mapping; fall back to node_properties
    es = edge_size if edge_size is not None else p.get('edge_size', 1)
    return {
        'node_color': p.get('color', '#D33F6A'),
        'node_size': p.get('size', 10),
        'tooltip': tooltip,
        'edge_size': es,
        'edge_color': p.get('edge_color', '#000000'),
        'node_opacity': p.get('opacity', 0.95),
    }


def _vec2flare_tree(df, node_properties=None, logger=None, unique_nodes=False, edge_width_range=(1.0, 8.0)):
    """Convert source-target edges into a hierarchy for the collapsible tree.

    unique_nodes=False (default)
        Path-based: same label allowed under different parents.
        Multiple roots wrapped under a synthetic "root".

    unique_nodes=True
        Global uniqueness (original semantics): a label appears once;
        later encounters are skipped. Edge stroke width is set from
        normalized weight / frequency of the connecting edge.
    """
    if node_properties is None:
        node_properties = {}

    # Pre-compute normalized edge widths from weight (used when unique_nodes=True)
    edge_widths = _normalize_weights(df, width_range=edge_width_range) if unique_nodes else {}

    def build_node(name, path, incoming_edge_size=1):
        if unique_nodes:
            # Global uniqueness: once seen anywhere, never again
            if name in path:
                return None
            # path doubles as the global visited set
            path = path | {name}
        else:
            # Path-based cycle detection only
            if name in path:
                return None
            path = path | {name}

        node = {'name': name}
        node.update(_props_for(name, node_properties, edge_size=incoming_edge_size))

        children = []
        sub = df.loc[df['source'].astype(str) == str(name)]
        for _, row in sub.iterrows():
            tgt = str(row['target'])
            # Width of the edge that leads into this child
            child_edge_size = edge_widths.get((str(name), tgt), 1) if unique_nodes else 1
            if unique_nodes and tgt in path:
                continue  # already placed elsewhere
            child = build_node(tgt, path, incoming_edge_size=child_edge_size)
            if child is not None:
                children.append(child)
                if unique_nodes:
                    # Mark child as globally visited so siblings/other branches skip it
                    path = path | {tgt}

        if children:
            node['children'] = children
        return node

    targets = set(df['target'].astype(str).unique())
    roots = [s for s in df['source'].astype(str).unique() if s not in targets]

    if not roots:
        roots = list(df['source'].astype(str).unique())
        if logger is not None:
            logger.warning('No pure roots found; using all unique sources as roots.')

    if unique_nodes:
        # Original behaviour: single hierarchy from the first root only
        hierarchy = build_node(roots[0], set(), incoming_edge_size=1)
        if hierarchy is None:
            hierarchy = {'name': roots[0], 'children': []}
    else:
        if len(roots) == 1:
            hierarchy = build_node(roots[0], set())
        else:
            children = []
            for r in roots:
                child = build_node(r, set())
                if child is not None:
                    children.append(child)
            hierarchy = {
                'name': 'root',
                'node_color': '#888888',
                'node_size': 8,
                'tooltip': 'root',
                'edge_size': 1,
                'edge_color': '#000000',
                'node_opacity': 0.9,
                'children': children,
            }

    if hierarchy is None:
        hierarchy = {'name': 'root', 'children': []}

    return json.dumps(hierarchy, indent=4)


def show(df, **kwargs):
    """Build and show the graph.

    Parameters
    ----------
    df : pd.DataFrame()
        Input data.
    config : dict
        Dictionary containing configuration keys.
    node_properties : dict
        Dictionary containing the node properties.
        The node_properties are derived using the function: node_properties = d3.set_node_properties()

    Returns
    -------
    config : dict
        Dictionary containing updated configuration keys.

    """
    df = df.copy()
    node_properties = kwargs.get('node_properties')
    logger = kwargs.get('logger', None)
    config = update_config(kwargs, logger)
    config = config.copy()

    # Convert dict/frame.
    node_properties = convert_dataframe_dict(node_properties, frame=False)
    df = convert_dataframe_dict(df.copy(), frame=True)

    # Transform dataframe into input form for d3
    df.reset_index(inplace=True, drop=True)

    # Check whether dataframe is circular
    if is_circular(df, logger):
        logger.warning("The dataframe seems to be circular which can not be handled by this chart!")

    unique_nodes = config.get('unique_nodes', False)
    edge_width_range = config.get('edge_width_range', [1.0, 8.0])

    # Unified hierarchy builder (handles both modes)
    X = _vec2flare_tree(
        df,
        node_properties,
        logger=logger,
        unique_nodes=unique_nodes,
        edge_width_range=edge_width_range,
    )

    # Make it a string because the javascript is sensitive to quote differences.
    X = str(X)
    X = X.replace("'", '"')

    # Set logo
    config['logo_base64'] = set_logo(filepath=config.get('logo'))

    # Write to HTML
    return write_html(X, config, logger)


def write_html(X, config, logger=None):
    """Write html.

    Parameters
    ----------
    X : list of str
        Input data for javascript.
    config : dict
        Dictionary containing configuration keys.

    Returns
    -------
    None.

    """
    # Save button
    save_script, show_save_button = include_save_to_svg_script(config['save_button'], title=config['title'])
    # Ensure new GUI keys have defaults (backwards compatible)
    show_side_panel = config.get('show_side_panel', True)
    show_top_panel = config.get('show_top_panel', True)
    dark_mode = config.get('dark_mode', True)
    bg_dark, bg_light = resolve_color_background(config.get('color_background', None))
    # Set width and height to screen resolution if None.
    width = 'window.screen.width' if config['figsize'][0] is None else config['figsize'][0]
    height = 'window.screen.height' if config['figsize'][1] is None else config['figsize'][1]

    content = {
        'json_data': X,
        'COLOR_BACKGROUND_DARK': bg_dark,
        'COLOR_BACKGROUND_LIGHT': bg_light,
        'TITLE': config['title'],
        'WIDTH': width,
        'HEIGHT': height,
        'fontsize': config['font']['size'],
        'marginTop': config['margin']['top'],
        'marginRight': config['margin']['right'],
        'marginBottom': config['margin']['bottom'],
        'marginLeft': config['margin']['left'],
        'hierarchy': config['hierarchy'],
        'link_length': config.get('link_length', 180),
        'darkMode': 'true' if dark_mode else 'false',
        'showSidePanel': 'true' if show_side_panel else 'false',
        'showTopPanel': 'true' if show_top_panel else 'false',
        'SUPPORT': config['support'],
        'SAVE_TO_SVG_SCRIPT': save_script,
        'SAVE_BUTTON_START': show_save_button[0],
        'SAVE_BUTTON_STOP': show_save_button[1],
        'LOGO_BASE64': config['logo_base64'],
    }

    try:
        jinja_env = Environment(loader=PackageLoader(package_name=__name__, package_path='d3js'))
    except:
        jinja_env = Environment(loader=PackageLoader(package_name='d3blocks.tree', package_path='d3js'))

    index_template = jinja_env.get_template('tree.html.j2')

    # Generate html content
    html = index_template.render(content)
    write_html_file(config, html, logger)
    # Return html
    return html
