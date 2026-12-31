"""Chord block.

Library     : d3blocks
Author      : E.Taskesen, O.Verver
Mail        : erdogant@gmail.com, oliver@sensibly.nl
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""
from ismember import ismember
import colourmap
import numpy as np
import os
import re

try:
    from .._shared import shared_file
    from .. utils import set_path, set_labels, write_html_file, pre_processing, update_config, vec2adjmat, scale, normalize, include_save_to_svg_script, set_logo, resolve_color_background
except:
    from _shared import shared_file
    from utils import set_path, set_labels, write_html_file, pre_processing, update_config, vec2adjmat, scale, normalize, include_save_to_svg_script, set_logo, resolve_color_background


# %% Set configuration properties
def set_config(config={}, **kwargs):
    """Set the default configuration setting."""
    logger = kwargs.get('logger', None)
    config['chart'] ='Heatmap'
    config['title'] = kwargs.get('title', 'Heatmap - D3blocks')
    config['filepath'] = set_path(kwargs.get('filepath', 'heatmap.html'), logger)
    config['figsize'] = kwargs.get('figsize', [720, 720])
    config['showfig'] = kwargs.get('showfig', True)
    config['overwrite'] = kwargs.get('overwrite', True)
    config['color'] = kwargs.get('color', None)
    config['description'] = kwargs.get('description', '')
    config['stroke'] = kwargs.get('stroke', 'red')
    config['notebook'] = kwargs.get('notebook', False)
    config['reset_properties'] = kwargs.get('reset_properties', True)
    config['cmap'] = kwargs.get('cmap', 'tableau')
    config['cluster_params'] = kwargs.get('cluster_params', {})
    config['scale'] = kwargs.get('scale', False)
    config['fontsize'] = kwargs.get('fontsize', 10)
    config['fontsize_mouseover'] = kwargs.get('fontsize_mouseover', config['fontsize'] + 8)
    config['scaler'] = kwargs.get('scaler', 'zscore')
    config['save_button'] = kwargs.get('save_button', True)
    # [dark_hex, light_hex] for center / top panel / side panels per theme.
    config['color_background'] = kwargs.get('color_background', None)
    config['dark_mode'] = kwargs.get('dark_mode', True)
    config['show_side_panel'] = kwargs.get('show_side_panel', True)
    config['show_top_panel'] = kwargs.get('show_top_panel', True)

    if config['description'] is None: config['description']=''
    if config['cmap'] in ['schemeCategory10', 'schemeAccent', 'schemeDark2', 'schemePaired', 'schemePastel2', 'schemePastel1', 'schemeSet1', 'schemeSet2', 'schemeSet3', 'schemeTableau10']:
        config['cmap_type']='scaleOrdinal'
    else:
        config['cmap_type']='scaleSequential'

    # return
    return config


def show(df, **kwargs):
    """Build and show the graph."""
    df = df.copy()
    node_properties = kwargs.get('node_properties')
    logger = kwargs.get('logger', None)
    config = update_config(kwargs, logger)
    config = config.copy()

    # Rescale data
    if df.get('weight', None) is not None:
        df['weight'] = normalize(df['weight'].values, scaler=config['scaler'])

    # Set logo
    config['logo_base64'] = set_logo(filepath=config['logo'])
    # Prepare the data
    json_data = get_data_ready_for_d3(df, node_properties)
    # Create the html file
    html = write_html(json_data, config, logger)
    # Return html
    return html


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
    # node_properties = kwargs.get('node_properties')
    # logger = kwargs.get('logger', None)
    # config = kwargs.get('config')

    df = df.copy()
    df = pre_processing(df)

    return df


# %% Node properties
def set_node_properties(df, **kwargs):
    """Set the node properties.

    Parameters
    ----------
    df : pd.DataFrame()
        Input data containing the following columns:
        'source'
        'target'
    cmap : String, (default: 'tab20')
        All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
        'Set1','Set2','rainbow','bwr','binary','seismic','Blues','Reds','Pastel1','Paired','twilight','hsv','inferno'
    logger : Object, (default: None)
        Show messages on screen.

    Returns
    -------
    dict_labels : dictionary()
        Dictionary containing the label properties.

    """
    logger = kwargs.get('logger', None)
    col_labels = kwargs.get('labels', ['source', 'target'])

    # Get unique labels
    uilabels = set_labels(df, col_labels=col_labels, logger=logger)

    # Create unique label/node colors
    # cmap = kwargs.get('cmap')
    # colors = colourmap.generate(len(uilabels), cmap=cmap, scheme='hex', verbose=0)

    # Make dict
    dict_labels = {}
    for i, label in enumerate(uilabels):
        # dict_labels[label] = {'id': i, 'label': label, 'color': colors[i]}
        dict_labels[label] = {'id': i, 'label': label, 'color': '#000000'}
    # Return
    return dict_labels


_NOISE_COLOR = '#8a8f9c'
_TABLEAU10 = ['#4e79a7', '#f28e2b', '#e15759', '#76b7b2', '#59a14f',
              '#edc948', '#b07aa1', '#ff9da7', '#9c755f', '#bab0ac']
_OLD_QUALITATIVE_DEFAULTS = (None, 'tableau', 'Set1', 'Set2')


def _cluster_palette(n, cmap=None):
    """Return n visually distinct hex colors (one per cluster).

    The old approach sampled 8-9 color qualitative colormaps through a 0..1
    normalisation, which produced duplicate colors for >8 clusters and always
    ended on gray. Here every cluster gets its own entry.
    """
    import colorsys
    if cmap in _OLD_QUALITATIVE_DEFAULTS:
        if n <= len(_TABLEAU10):
            return _TABLEAU10[:n]
        # More clusters than the base palette: spread hues, alternate lightness
        cols = list(_TABLEAU10)
        extra = n - len(cols)
        for i in range(extra):
            h = (i * 0.618033988749895) % 1.0  # golden-angle hue spacing
            l = 0.55 if i % 2 == 0 else 0.42
            r, g, b = colorsys.hls_to_rgb(h, l, 0.65)
            cols.append('#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255)))
        return cols
    # User supplied a matplotlib colormap: use its discrete colors if it has enough, else sample evenly
    import matplotlib
    from matplotlib.colors import ListedColormap, to_hex
    cm = matplotlib.colormaps[cmap]
    if isinstance(cm, ListedColormap) and cm.N >= n and cm.N <= 20:
        return [to_hex(cm.colors[i]) for i in range(n)]
    return [to_hex(cm(v)) for v in np.linspace(0, 1, max(n, 2))[:n]]


def _color_from_labels(labels, cmap):
    """Map arbitrary cluster labels to (consecutive int labels, hex colors). Label -1 (noise) is gray."""
    labels = np.asarray(labels)
    uni = [u for u in np.unique(labels) if u != -1]
    palette = _cluster_palette(len(uni), cmap)
    lut = {int(u): palette[i] for i, u in enumerate(uni)}
    lut[-1] = _NOISE_COLOR
    colors = [lut[int(x)] for x in labels]
    return [int(x) for x in labels], colors


def _log(logger, level, msg):
    if logger is not None:
        getattr(logger, level)(msg)
    else:
        print('[%s] %s' % (level, msg))


def set_colors(df, **kwargs):
    """Color in clusterlabel.

    Returns
    -------
    df : array-like
        Node properties.

    """
    logger = kwargs.get('logger', None)
    config = kwargs.get('config')
    node_properties = kwargs.get('node_properties')

    # Default is all cluster labels are the same
    node_properties['classlabel'] = [0] * node_properties.shape[0]
    node_properties['color'] = '#000000'

    if isinstance(config.get('color'), str) and config.get('color') == 'cluster':
        try:
            from clusteval import clusteval
        except Exception:
            _log(logger, 'warning', 'clusteval is not installed; skipping clustering and using default colors. Tip: pip install clusteval')
            return node_properties

        # Cluster on the RAW weights. Z-scoring first turned "no link" (0) into an
        # "average link" and distorted the row profiles that are being clustered.
        weight = df['weight'].values if df.get('weight', None) is not None else np.ones(df.shape[0])
        adjmat = vec2adjmat(source=df['source'], target=df['target'], weight=weight, symmetric=True)
        adjmat = adjmat.fillna(0)

        # Do not mutate the (possibly shared/default) cluster_params dict
        cluster_params = dict(config.get('cluster_params') or {})
        plot_param = cluster_params.pop('plot', False)
        ce = clusteval(**cluster_params)
        results = ce.fit(adjmat.values)
        if plot_param: ce.plot()
        labx = np.asarray(results['labx'])
        _log(logger, 'info', '[%d] clusters detected' % (len(np.unique(labx[labx != -1]))))

        # Align cluster labels with node_properties order (adjmat order can differ!)
        Iloc, idx = ismember(node_properties['label'].values, adjmat.index.values)
        if np.any(~Iloc):
            missing = node_properties['label'].values[~np.asarray(Iloc)]
            _log(logger, 'error', 'Feature name(s): %s can not be used. Hint: Remove special characters.' % (missing,))
            return None
        labx_nodes = labx[np.asarray(idx)]
        _log(logger, 'info', 'Colors are based on clustering.')
        classlabel, colors = _color_from_labels(labx_nodes, config.get('cmap'))
        node_properties['classlabel'] = classlabel
        node_properties['color'] = colors

    elif isinstance(config['color'], (list, np.ndarray)):
        if np.all(list(map(colourmap.is_hex_color, config['color']))):
            _log(logger, 'info', 'Colors are based on the input hex colors.')
            node_properties['color'] = [str(c) for c in config['color']]
            class_labels = ismember(config['color'], np.unique(config['color']))[1]
            node_properties['classlabel'] = [int(x) for x in class_labels]
        else:
            _log(logger, 'info', 'Colors are based on the labels.')
            class_labels = ismember(config['color'], np.unique(config['color']))[1]
            classlabel, colors = _color_from_labels(class_labels, config.get('cmap'))
            node_properties['classlabel'] = classlabel
            node_properties['color'] = colors

    return node_properties


def write_html(json_data, config, logger=None):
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

    # Check path
    dirpath, filename = None, ''
    if config['filepath'] is not None:
        dirpath, filename = os.path.split(config['filepath'])

    # Get path to files
    d3_script = os.path.abspath(os.path.join(config['curpath'], 'heatmap/d3js/heatmap.html.j2'))
    # Import in the file
    with open(d3_script, 'r', encoding="utf8", errors='ignore') as file: html = file.read()

    # Logo (data URI) for top panel
    # logo_path = os.path.abspath(os.path.join(config['curpath'], 'heatmap/d3js/logo.txt'))
    # logo_data = ''
    # if os.path.isfile(logo_path):
    #     with open(logo_path, 'r', encoding='utf8', errors='ignore') as f:
    #         logo_data = f.read().strip()

    show_side_panel = config.get('show_side_panel', True)
    show_top_panel = config.get('show_top_panel', True)
    dark_mode = config.get('dark_mode', True)
    bg_dark, bg_light = resolve_color_background(config.get('color_background', None))
    body_class = []
    if not dark_mode:
        body_class.append('light')
    if show_top_panel:
        body_class.append('has-top-panel')
    body_class_str = ' '.join(body_class)

    # Named CSS colors → hex for the color input
    named = {
        'red': '#ff0000', 'black': '#000000', 'white': '#ffffff',
        'blue': '#0000ff', 'green': '#008000', 'orange': '#ffa500',
        'yellow': '#ffff00', 'purple': '#800080', 'gray': '#808080',
        'grey': '#808080', 'steelblue': '#4682b4',
    }
    stroke = str(config['stroke'])
    stroke_hex = named.get(stroke.lower(), stroke if stroke.startswith('#') else '#ff0000')

    # Read the d3 html with script file
    html = html.replace('$DESCRIPTION$', str(config['description'] or ''))
    html = html.replace('$TITLE$', str(config['title']))
    html = html.replace('$WIDTH$', str(config['figsize'][0]))
    html = html.replace('$WIDTH_DROPDOWN$', str(int(config['figsize'][0] + 200)))
    html = html.replace('$HEIGHT$', str(config['figsize'][1]))
    html = html.replace('$STROKE$', stroke)
    html = html.replace('$STROKE_HEX$', stroke_hex)
    html = html.replace('$FONTSIZE$', str(config['fontsize']))
    html = html.replace('$FONTSIZE_MOUSEOVER$', str(config['fontsize_mouseover']))
    html = html.replace('$DATA_PATH$', filename or '')
    html = html.replace('$SUPPORT$', config.get('support') or '')
    html = html.replace('$SAVE_TO_SVG_SCRIPT$', save_script)
    html = html.replace('$SAVE_BUTTON_START$', show_save_button[0])
    html = html.replace('$SAVE_BUTTON_STOP$', show_save_button[1])
    html = html.replace('$DATA_COMES_HERE$', json_data)
    html = html.replace('$BODY_CLASS$', body_class_str)
    html = html.replace('$THEME_TITLE$', 'Theme: Light' if not dark_mode else 'Theme: Dark')
    html = html.replace('$THEME_ICON$', '☀' if not dark_mode else '🌙')
    html = html.replace('$SHOW_SIDE_PANEL_JS$', 'true' if show_side_panel else 'false')
    html = html.replace('$SHOW_TOP_PANEL_JS$', 'true' if show_top_panel else 'false')
    html = html.replace('$DARK_MODE_JS$', 'true' if dark_mode else 'false')
    html = html.replace('$COLOR_BACKGROUND_DARK$', bg_dark)
    html = html.replace('$COLOR_BACKGROUND_LIGHT$', bg_light)
    html = html.replace('$LOGO_BASE64$', config['logo_base64'])

    html = html.replace('$PANEL_TOGGLE$', shared_file('panel_toggle.html'))

    # Independent top / side panel markers
    if show_top_panel:
        html = html.replace('$TOP_PANEL_START$', '')
        html = html.replace('$TOP_PANEL_STOP$', '')
    else:
        html = re.sub(r'\$TOP_PANEL_START\$.*?\$TOP_PANEL_STOP\$', '', html, flags=re.DOTALL)
    if show_side_panel:
        html = html.replace('$SIDE_PANEL_START$', '')
        html = html.replace('$SIDE_PANEL_STOP$', '')
    else:
        html = re.sub(r'\$SIDE_PANEL_START\$.*?\$SIDE_PANEL_STOP\$', '', html, flags=re.DOTALL)

    # Set logo
    config['logo_base64'] = set_logo(filepath=config['logo'])

    # Write to html
    write_html_file(config, html, logger)
    # Return html
    return html


def get_data_ready_for_d3(df, node_properties):
    """Convert the source-target data into d3 compatible data.

    Embed the Data in the HTML. Note that the embedding is an important stap te prevent security issues by the browsers.
    Most (if not all) browser do not accept to read a file using d3.csv or so. It then requires security-by-passes, but thats not the way to go.
    An alternative is use local-host and CORS but then the approach is not user-friendly coz setting up this, is not so straightforward.
    It leaves us by embedding the data in the HTML. Thats what we are going to do here.

    Parameters
    ----------
    df : pd.DataFrame()
        Input data.
    labels : dict
        Dictionary containing hex colorlabels for the classes.
        The labels are derived using the function: labels = d3blocks.set_label_properties()

    Returns
    -------
    json_data : str.
        Converted data into a string that is d3 compatible.

    """
    # Convert into adj into vector
    dfvec = df.copy()
    uinode, idx = np.unique(node_properties['label'], return_index=True)
    
    # Create a mapping dictionary to avoid FutureWarning about downcasting
    node_to_idx = {}
    for node, i in zip(uinode, idx):
        node_to_idx[node] = int(i)
    
    # Apply the mapping to avoid pandas replace warnings
    # Convert to object dtype first to avoid downcasting warnings
    dfvec['source'] = dfvec['source'].astype('object')
    dfvec['target'] = dfvec['target'].astype('object')
    
    # Now apply the mapping
    dfvec['source'] = dfvec['source'].map(node_to_idx).fillna(dfvec['source'])
    dfvec['target'] = dfvec['target'].map(node_to_idx).fillna(dfvec['target'])
    
    # Ensure proper data types
    dfvec = dfvec.infer_objects(copy=False)

    NODE_STR = '\n{\n"nodes":\n[\n'
    # for node, classlabel in zip(node_properties['label'], node_properties['classlabel']):
    for i, node in enumerate(node_properties['label']):
        # Convert NumPy integers to regular Python integers for proper JSON serialization
        cluster_val = int(node_properties['classlabel'].iloc[i])
        color_val = str(node_properties['color'].iloc[i])
        NODE_STR = NODE_STR + '{"name":' + '"' + node + '"' + ',' + '"cluster":' + str(cluster_val) + ',' + '"color":' + '"' + color_val + '"' + "},"
        # NODE_STR = NODE_STR + '{"name":' + '"' + node + '"' + ',' "},"
        NODE_STR = NODE_STR + '\n'
    NODE_STR = NODE_STR + '],\n'

    EDGE_STR = '"links":\n[\n'
    for i in range(0, dfvec.shape[0]):
        # Convert NumPy integers to regular Python integers for proper JSON serialization
        source_val = int(dfvec.iloc[i, 0])
        target_val = int(dfvec.iloc[i, 1])
        value_val = float(dfvec.iloc[i, 2]) if dfvec.iloc[i, 2] is not None else 0.0
        EDGE_STR = EDGE_STR + '{"source":' + str(source_val) + ',' + '"target":' + str(target_val) + ',' + '"value":' + str(value_val) + '},'
        EDGE_STR = EDGE_STR + '\n'
    EDGE_STR = EDGE_STR + ']\n}'

    # Final data string
    json_data = NODE_STR + EDGE_STR

    # Read the data
    # {
    #   "nodes":
    #       [
    #           {"name":"Name A","cluster":1},
    #           {"name":"Name B","cluster":2},
    #           {"name":"Name C","cluster":2},
    #           {"name":"Name D","cluster":3},
    #           ],
    #       "links":
    #       [
    #           {"source":0,"target":1,"value":1},
    #           {"source":2,"target":2,"value":1},
    #           {"source":3,"target":1,"value":1},
    #       ]
    #   }

    # Check path
    return json_data
