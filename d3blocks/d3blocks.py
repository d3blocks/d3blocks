"""d3blocks library."""
import os
from sys import platform
import pandas as pd
import requests
from urllib.parse import urlparse
from pathlib import Path
import numpy as np
import zipfile
import webbrowser
import random
import time
import datazets as dz
import d3graph as d3network
import logging

try:
    from d3blocks.elasticgraph.elasticgraph import Elasticgraph
    import d3blocks.movingbubbles.Movingbubbles as Movingbubbles
    import d3blocks.timeseries.Timeseries as Timeseries
    import d3blocks.sankey.Sankey as Sankey
    import d3blocks.imageslider.Imageslider as Imageslider
    import d3blocks.chord.Chord as Chord
    import d3blocks.scatter.Scatter as Scatter
    import d3blocks.violin.Violin as Violin
    import d3blocks.particles.Particles as Particles
    import d3blocks.heatmap.Heatmap as Heatmap
    import d3blocks.matrix.Matrix as Matrix
    import d3blocks.treemap.Treemap as Treemap
    import d3blocks.circlepacking.Circlepacking as Circlepacking
    import d3blocks.tree.Tree as Tree
    import d3blocks.radialgraph.Radialgraph as Radialgraph
    import d3blocks.flowgraph.Flowgraph as Flowgraph
    import d3blocks.sequence.Sequence as Sequence
    import d3blocks.erd.Erd as Erd
    import d3blocks.architecture.Architecture as Architecture
    import d3blocks.maps.Maps as Maps
    import d3blocks.utils as utils
    from d3blocks._shared import add_panel_toggle
except:
    # ###################### DEBUG ONLY ###################
    from elasticgraph.elasticgraph import Elasticgraph
    import movingbubbles.Movingbubbles as Movingbubbles
    import timeseries.Timeseries as Timeseries
    import sankey.Sankey as Sankey
    import imageslider.Imageslider as Imageslider
    import chord.Chord as Chord
    import scatter.Scatter as Scatter
    import violin.Violin as Violin
    import particles.Particles as Particles
    import heatmap.Heatmap as Heatmap
    import matrix.Matrix as Matrix
    import treemap.Treemap as Treemap
    import circlepacking.Circlepacking as Circlepacking
    import tree.Tree as Tree
    import radialgraph.Radialgraph as Radialgraph
    import flowgraph.Flowgraph as Flowgraph
    import sequence.Sequence as Sequence
    import erd.Erd as Erd
    import architecture.Architecture as Architecture
    import maps.Maps as Maps
    import utils
    from _shared import add_panel_toggle
    # #####################################################

logger = logging.getLogger(__name__)
if not logger.hasHandlers():
    logging.basicConfig(level=logging.INFO, format='[{asctime}] [{name}] [{levelname}] {msg}', style='{', datefmt='%d-%m-%Y %H:%M:%S')


#%%
class _D3graph(d3network.d3graph):
    """d3graph with the show/hide tab of the side panels, also after a later D3graph.show()."""

    def write_html(self, json_data, overwrite: bool = True):
        html = super().write_html(json_data, overwrite=overwrite)
        with_toggle = add_panel_toggle(html)
        if with_toggle != html and overwrite and self.config['filepath']:
            Path(self.config['filepath']).write_text(with_toggle, encoding='utf-8')
        return with_toggle


#%%
class D3Blocks():
    """D3Blocks.

    Parameters
    ----------
    frame : Bool, (default: True)
        True: Return in DataFrame.
        False: Return in dictionary.
    verbose : int, optional
        Verbose message. The default is 20.
    support : String, (default: True)
            This library is free of use and lets keep it this way! Support the project and set it to True.
            * True: I support this project! It is even better when you occasionally click on the ethical add.
            * 'text': I support this project with a text add.
            * 'image': I support this project with an image add.
            * False: I want to support in a different manner: https://d3blocks.github.io/d3blocks/pages/html/Documentation.html

    Returns
    -------
    None.

    References
    ----------
    * Github : https://github.com/d3blocks/d3blocks
    * Docs: https://d3blocks.github.io/d3blocks/
    * Blogs: https://erdogant.medium.com

    """

    def __init__(self, chart: str = None, frame: bool = True, support: str = 'text', logo: str = None, verbose: (int, str) = 'info') -> None:
        """Initialize d3blocks with user-defined parameters."""
        # Set the logger
        if chart is not None: chart = str.capitalize(chart)
        verbose = set_logger(verbose=verbose, return_status=True)
        # Clean
        self._clean(clean_config=True, logger=logger)
        # Get chart function
        self.chart = set_chart_func(chart=chart, logger=logger)
        # Set configurations for specific charts
        self.config = {}
        self.set_config()
        # Initialize empty config
        self.config['chart'] = chart
        self.config['frame'] = frame
        self.config['support'] = utils.get_support(support)
        self.config['curpath'] = os.path.dirname(os.path.abspath(__file__))
        self.logger = logger
        # Optional instance-level title → particles logo in charts
        self.logo = logo

    def particles(self,
                  text: str,
                  radius: int = 3,
                  collision: float = 0.05,
                  fontsize: int = 180,
                  spacing: int = 8,
                  cmap: str = 'Turbo',
                  color_background: str = '#000000',
                  shape: str = 'circle',
                  mouse_radius: float = 50,
                  square_scale: float = 1.5,
                  title: str = 'Particles - D3blocks',
                  filepath: str = 'particles.html',
                  figsize = [900, 200],
                  showfig: bool = True,
                  notebook: bool = False,
                  save_button: bool = False,
                  return_html: bool = False,
                  overwrite: bool = True):
        """Particles block.

        The particles plot is to turn any word into an interactive visualization. With a mouse-move or touch, the particle
        bounce and then return to their original place. Various properties can be changed such as the bouncing,
        particle size, and colors. The original javascript is forked from Ian Johnson's Block.

        Parameters
        ----------
        text : str
            String to be visualized
        radius : float, optional (default: 3)
            Size of the particles.
        collision : float, optional (default: 0.1)
            Response of the interaction. Higher means that more collisions are prevented.
        fontsize : int, optional (default: 250)
            Text fontsize.
            When increasing: also increase width and slighly the spacing.
        spacing : int, optional (default: 10)
            The number of particles that fit in the text.
            A larger spacing reults in less particles.
            A smaller spacing reults in more particles.
        cmap : str, optional (default: 'Set2')
            Color schemes can be found at the references.
                * 'Turbo', 'Rainbow', 'Blues', 'Reds', 'Inferno', 'Magma'
        color_background : str, optional (default: '#000000')
            Background color.
        shape : str, optional (default: 'circle')
            Particle shape.
                * 'circle': round particles
                * 'square' (or 'rect'): square particles
        mouse_radius : float, optional (default: 50)
            Radius of the invisible mouse disturbance that pushes particles
            aside on hover. Larger = wider disturbance; smaller = tighter.
        square_scale : float, optional (default: 1.5)
            Size multiplier for square particles (width/height = radius * square_scale).
            Only used when ``shape='square'``. The original look uses 1.5.
        title : str, optional (default: None)
            Title of the figure.
        filepath : str, optional (default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML content.
        figsize : tuple, optional (default: (800, 600))
            Size of the figure in the browser, [width, height].
            Use ``[None, None]`` (or either dim ``None``) to fill the full browser window.
        showfig : bool, optional (default: True)
            Open the window to show the particles.
        notebook : bool, optional
                * True: Use IPython to show chart in notebooks.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        overwrite : bool, optional (default: True)
                * True: Overwrite the output html in the destination directory.
                * False: Do not overwrite

        Returns
        -------
        None.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Create chart with defaults
        >>> d3.particles('D3blocks')
        >>> #
        >>> # Create customized chart
        >>> d3.particles('D3Blocks',
                         filepath='D3Blocks.html',
                         collision=0.05,
                         spacing=7,
                         figsize=[750, 150],
                         fontsize=130,
                         cmap='Turbo',
                         color_background='#ffffff')

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Particles.html
        * https://observablehq.com/@d3/color-schemes

        """
        # Cleaning
        self._clean(clean_config=False)

        # Set config
        self.config['chart'] ='Particles'
        self.config['filepath'] = utils.set_path(filepath, logger)
        self.config['title'] = title
        self.config['showfig'] = showfig
        self.config['overwrite'] = overwrite
        self.config['figsize'] = figsize
        self.config['cmap'] = cmap
        self.config['color_background'] = color_background
        self.config['radius'] = radius
        self.config['collision'] = collision
        self.config['fontsize'] = '"' + str(fontsize) + 'px"'
        self.config['spacing'] = spacing
        self.config['notebook'] = notebook
        self.config['save_button'] = save_button
        # Normalize shape: circle (default) | square
        _shape = (shape or 'circle').strip().lower()
        if _shape in ('square', 'rect', 'rectangle', 'box'):
            _shape = 'square'
        else:
            _shape = 'circle'
        self.config['shape'] = _shape
        self.config['mouse_radius'] = float(mouse_radius) if mouse_radius is not None else 50.0
        self.config['square_scale'] = float(square_scale) if square_scale is not None else 1.5
        self.chart = eval('Particles')

        # Create the plot
        html = Particles.show(text, self.config, logger)
        # Display the chart
        self.display(html)
        if return_html:
            return html


    def violin(self,
               x,
               y,
               size = 5,
               color = None,
               x_order = None,
               opacity = 0.6,
               stroke = '#000000',
               tooltip = None,
               fontsize = 12,
               fontsize_axis: int = 12,
               cmap: str = 'inferno',
               bins: int = 50,
               ylim = [None, None],
               jitter: int = 40,
               show_side_panel: bool = True,
               show_top_panel: bool = True,
               color_background = None,
               dark_mode: bool = True,
               node_text_inside: bool = True,
               title: str = 'Violin - D3blocks',
               filepath = 'violin.html',
               figsize = [None, None],
               showfig: bool = True,
               overwrite: bool = True,
               notebook: bool = False,
               save_button: bool = True,
               return_html: bool = False,
               reset_properties: bool = True,
               df = None):
        """Violin block.

        The Violin plot allows to visualize the distribution of a numeric variable for one or several groups.
        It is an alternative to the boxplot and brings insights into large datasets where the boxplot could hide a part
        of the information. The original javascript code is forked from D3.js graph gallery but brought alive by
        Pythonizing the chart. Now it is possible to configure your charts for one or several groups, change colors,
        add tooltips, customize the bin size, change figure size and store on a specified location. There are many
        input parameters for the Violin plot that can help to create the most insightful figures.

        Parameters
        ----------
        x : list of String or numpy array.
            This 1d-vector contains the class labels for each datapoint in y.
        y : list of float or numpy array.
            This 1d-vector contains the values for the samples.
        size : list/array of with same size as (x,y). Can be of type str or int.
            Size of the samples.
        color: list/array of hex colors with same size as y
                * '#002147' : All dots/nodes are get the same hex color.
                * None: The colors are generated on value using the colormap specified in cmap.
                * ['#000000', '#ffffff',...]: list/array of hex colors with same size as y.
        x_order : list of String (default: None)
            The order of the class labels on the x-axis.
                * ["setosa", "versicolor", "virginica"]
        opacity: float or list/array [0-1] (default: 0.6)
            Opacity of the dot. Shoud be same size as (x,y)
        stroke: list/array of hex colors with same size as (x,y)
            Edgecolor of dot in hex colors.
                * '#000000' : Edge colors are all black.
        tooltip: list of labels with same size as (x,y)
            labels of the samples.
        fontsize : int or list of labels with the same size as (x, y), optional (default: 12)
            Text fontsize for the tooltip.
        fontsize_axis : int, optional (default: 12)
            Text fontsize for the x-axis and y-axis.
        cmap : String, (default: 'inferno')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv'
        bins : Int (default: 50)
            The bin size is the 'resolution' of the violin plot.
        ylim : tuple, (default: [None, None])
            Limit the width of the y-axis [min, max].
                *  [None, None] : The width is determined based on the min-max value range.
        jitter : int, (default: 40)
            Horizontal jitter width applied to the individual points.
        show_side_panel : bool, (default: True)
            * True: Show the left side panels (Export / Save, Layout, Physics).
            * False: Hide left side panels.
        show_top_panel : bool, (default: True)
            * True: Show the top bar (logo, theme).
            * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults (#222222 dark, #ffffff light)
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
            * True: Start in dark theme.
            * False: Start in light theme.
        node_text_inside : bool, (default: True)
            * True: Draw point labels centered inside the markers.
            * False: Draw point labels to the right of the markers.
        df : pd.DataFrame, (default: None)
            Optional property table with one row per sample (same length as x/y).
            Columns become interactive Layout controls (size, color, shape, label),
            same workflow as scatter.
        title : String, (default: None)
            Title of the figure.
                * 'Violin Chart'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'Violin.html'
                * Relative path: './Violin.html'
                * Absolute path: 'c://temp//Violin.html'
                * None: Return HTML content.
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [None, None]: The width is auto-determined based on the #labels.
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
         d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Import example dataset
        >>> df = d3.import_example('cancer')
        >>> #
        >>> # Set some input variables.
        >>> tooltip = df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values
        >>> fontsize = df['age'].values
        >>> # fontsize = 16  # Set one fontsize for all nodes
        >>> #
        >>> # Create the chart
        >>> d3.violin(x=df['labx'].values, y=df['age'].values, fontsize=fontsize, tooltip=tooltip, bins=50, size=df['survival_months'].values/10, x_order=['acc','kich', 'brca','lgg','blca','coad','ov'], filepath='violine.html', figsize=[900, None])
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize for the Violin chart and set output to Frame.
        >>> d3 = D3Blocks(chart='Violin', frame=True)
        >>> #
        >>> # Import example dataset
        >>> df = d3.import_example('cancer')
        >>> #
        >>> # Set the properties by providing the labels
        >>> d3.set_edge_properties(x=df['labx'].values, y=df['age'].values, size=df['survival_months'].values/10, x_order=['acc','kich', 'brca','lgg','blca','coad','ov'])
        >>> #
        >>> # Set specific node properties.
        >>> d3.edge_properties.loc[0,'size']=50
        >>> d3.edge_properties.loc[0,'color']='#000000'
        >>> d3.edge_properties.loc[0,'tooltip']='I am adjusted!'
        >>> d3.edge_properties.loc[0,'fontsize']=30
        >>> #
        >>> # Configuration can be changed too.
        >>> print(d3.config)
        >>> #
        >>> # Show the chart
        >>> d3.show()

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Violin.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Violin', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, cmap=cmap, bins=bins, ylim=ylim, x_order=x_order, reset_properties=reset_properties, notebook=notebook, fontsize=fontsize, fontsize_axis=fontsize_axis, jitter=jitter, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, node_text_inside=node_text_inside, save_button=save_button, logger=logger)
        # Optional df → per-point properties for Layout panel (same as scatter)
        props = None
        if df is not None:
            self.node_properties = self.chart.set_node_properties(df, logger=logger)
            props = self.node_properties
        # Edge properties (attach properties so filters keep rows aligned)
        self.edge_properties = self.chart.set_edge_properties(x, y, config=self.config, color=color, size=size, stroke=stroke, opacity=opacity, tooltip=tooltip, cmap=self.config['cmap'], x_order=self.config['x_order'], fontsize=self.config['fontsize'], properties=props, logger=logger)
        # Set default label properties (category colors) when no df was given
        if props is None and (self.config['reset_properties'] or (not hasattr(self, 'node_properties'))):
            self.set_node_properties(np.unique(self.edge_properties['x'].values), cmap=self.config['cmap'])
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def scatter(self,
                x,
                y,
                x1=None,
                y1=None,
                x2=None,
                y2=None,
                x3=None,
                y3=None,
                jitter=None,
                size=3,
                color='#002147',
                c_gradient='opaque',
                opacity=0.6,
                stroke='#000000',
                tooltip=None,
                cmap='tab20',
                scale=False,
                color_background=None,
                dark_mode: bool = True,
                label_radio=['(x, y)', '(x1, y1)', '(x2, y2)', '(x3, y3)'],
                xlim=[None, None],
                ylim=[None, None],
                title='Scatter - D3blocks',
                filepath='scatter.html',
                figsize = [None, None],
                showfig = True,
                overwrite=True,
                notebook=False,
                save_button: bool = True,
                show_side_panel: bool = True,
                show_top_panel: bool = True,
                return_html: bool = False,
                reset_properties=True,
                df = None,
                ):
        """Scatterplot block.

        The scatter plot is perhaps the most well-known chart to plot x, and y coordinates. Basic charts are very
        useful from time to time, especially with the brushing and zooming capabilities. The scatter plots can be
        sample-wise colored and used to detect relationships between (groups of) variables.
        The input data frame should contain 2 columns (x and y) with the coordinates, and the index represents the
        class label.

        Parameters
        ----------
        x : numpy array
            1d coordinates x-axis.
        y : numpy array
            1d coordinates y-axis.
        x1 : numpy array
            Second set of 1d coordinates x-axis.
        y1 : numpy array
            Second set of 1d coordinates y-axis.
        x2 : numpy array
            Third set of 1d coordinates x-axis.
        y2 : numpy array
            Third set of 1d coordinates y-axis.
        x3 : numpy array
            Fourth set of 1d coordinates x-axis.
        y3 : numpy array
            Fourth set of 1d coordinates y-axis.
        jitter : float, default: None
            Add jitter to data points as random normal data. Values of 0.01 is usually good for one-hot data seperation.
        size: list/array of with same size as (x,y).
            Size of the samples.
        color : list/array of hex colors with same size as (x,y)

                * '#ffffff' : All dots are get the same hex color.
                * None: The same color as for c is applied.
                * ['#000000', '#ffffff',...]: list/array of hex colors with same size as (x,y)
        stroke: list/array of hex colors with same size as (x,y)
            Edgecolor of dotsize in hex colors.

                * '#000000' : All dots are get the same hex color.
                * ['#000000', '#ffffff',...]: list/array of hex colors with same size as (x,y)
        c_gradient : String, (default: 'opaque')
            Hex color to make a lineair gradient using the density.
                * None: Do not use gradient.
                * opaque: Towards the edges the points become more transparant. This will stress the dense areas and make scatter plot tidy.
                * '#FFFFFF': Towards the edges it smooths into this color
        opacity: float or list/array [0-1]
            Opacity of the dot. Shoud be same size as (x,y)
        tooltip: list of labels with same size as (x,y)
            labels of the samples.
        cmap : String, (default: 'inferno')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv'
        scale: Bool, optional
            Scale datapoints. The default is False.
        color_background : list of str or None, (default: None)
            Background colors for the plot center, top bar, and side panels,
            one per theme: ``[dark_hex, light_hex]``.

                * None: Defaults ``["#0E1117", "#FFFFFF"]`` (dark / light theme).
                * 'streamlit': ``["#0E1117", "#FFFFFF"]`` (dark / light theme).
                * ``['#1a1a2e', '#e8f0fe']``: Custom dark and light backgrounds.

            Switching theme (``dark_mode`` or the UI toggle) picks the matching
            color automatically. Text, axis, and chrome still follow the theme.
        dark_mode : bool, (default: True)
                * True: Start in dark theme (text, axis, chrome + dark background color).
                * False: Start in light theme (text, axis, chrome + light background color).
        label_radio: List ['(x, y)', '(x1, y1)', '(x2, y2)', '(x3, y3)']
            The labels used for the radiobuttons.
        set_xlim : tuple, (default: [None, None])
            Width of the x-axis: The default is extracted from the data with 10% spacing.
        set_ylim : tuple, (default: [None, None])
            Height of the y-axis: The default is extracted from the data with 10% spacing.
        title : String, (default: None)
            Title of the figure.
                * 'Scatterplot'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [900, 600]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        show_side_panel : bool, (default: True)
                * True: Show the left control panels (Export, Density, Layout, Filtering, Physics, Enrichments).
                * False: Hide the left control panels.
        show_top_panel : bool, (default: True)
                * True: Show the top panel (logo, coordinate radios, search, theme, select, density toggle).
                * False: Hide the top panel.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()
        df : pd.DataFrame, (default: None)
                * Dataframe with properties. This should match index as for x,y

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>>
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Scatter')
        >>>
        >>> # Import example
        >>> df = d3.import_example('cancer')
        >>>
        >>> # Set properties
        >>> d3.scatter(df['tsneX'].values,
        >>>            df['tsneY'].values,
        >>>            x1=df['PC1'].values,
        >>>            y1=df['PC2'].values,
        >>>            size=df['survival_months'].fillna(1).values / 10,
        >>>            color=df['labx'].values,
        >>>            opacity=0.5,
        >>>            tooltip=df['labx'].values + ' <br> Survival: ' + df['survival_months'].astype(str).str[0:4].values,
        >>>            scale=True,
        >>>            label_radio=['tSNE','PCA'],
        >>>            df=df,
        >>>            )
        >>>

        Examples
        --------
        >>> import pandas as pd
        >>> import numpy as np
        >>>
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>>
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Scatter')
        >>>
        >>> # Import example
        >>> df = d3.import_example('cancer')
        >>>
        >>> size=(df['survival_months'].fillna(1)/10)
        >>> color=df['labx']
        >>>
        >>> tooltip = df['labx'].values + ' <br> Survival: ' + df['survival_months'].astype(str).str[0:4].values
        >>> tooltip[0] = r'URL image and Image: <br><br> https://www.topdesk.com/en/wp-content/media/sites/30/SD-memes-Paper-jam-2.jpg <br> <br> With great audio too: <br><br> https://samplelib.com/mp3/sample-12s.mp3'
        >>> tooltip[1] = r'Local image: <br><br><PATH TO YOUR IMAGE>'
        >>> tooltip[2] = r'URL audio file: <br><br> https://samplelib.com/mp3/sample-3s.mp3'
        >>> tooltip[3] = r'local audio file: <br><br> /data/50_speakers_audio/Speaker_0000/Speaker_0000_00030.wav'
        >>> size[0]=30
        >>> size[1]=30
        >>> size[2]=30
        >>> size[3]=30
        >>> color[0] = 'special'
        >>> color[1] = 'special'
        >>> color[2] = 'special'
        >>> color[3] = 'special'
        >>>
        >>> # Set properties
        >>> d3.scatter(df['tsneX'].values,
        >>>                        df['tsneY'].values,
        >>>                        x1=df['PC1'].values,
        >>>                        y1=df['PC2'].values,
        >>>                        size=size,
        >>>                        color=color,
        >>>                        stroke='#000000',
        >>>                        opacity=0.5,
        >>>                        tooltip=tooltip,
        >>>                        scale=True,
        >>>                        label_radio=['tSNE','PCA'],
        >>>                        df=df,
        >>>                        )
        >>>

        Examples
        --------
        >>> from d3blocks import D3Blocks
        >>> import numpy as np
        >>>
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Scatter')
        >>>
        >>> # Load example data
        >>> df = d3.import_example('mnist')
        >>>
        >>> d3.set_node_properties(df)
        >>>
        >>> size = np.random.randint(0, 8, df.shape[0])
        >>> opacity = np.random.randint(0, 8, df.shape[0])/10
        >>> tooltip = df['y'].values.astype(str)
        >>>
        >>> # Set all propreties
        >>> d3.set_edge_properties(df['PC1'].values,                   # PC1 x-coordinates
        >>>            df['PC2'].values,                   # PC2 y-coordinates
        >>>            x1=df['tsne_1'].values,             # tSNE x-coordinates
        >>>            y1=df['tsne_2'].values,             # tSNE y-coordinates
        >>>            color=df['y'].values.astype(str),   # Hex-colors or classlabels
        >>>            tooltip=tooltip,                    # Tooltip
        >>>            size=size,                          # Node size
        >>>            opacity=opacity,                    # Opacity
        >>>            stroke='#000000',
        >>>            cmap='tab20',                       # Colormap
        >>>            scale=True,                         # Scale the datapoints
        >>>            label_radio=['PCA', 'tSNE'],
        >>>            showfig=False,
        >>>            )
        >>>
        >>> d3.show(filepath='scatter_demo.html', label_radio=['PCA', 'tSNE'], showfig=True)

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Scatter')
        >>> #
        >>> # Import example
        >>> df = d3.import_example('cancer')
        >>> #
        >>> # Set properties
        >>> d3.set_node_properties(df)
        >>> #
        >>> # Set properties
        >>> d3.set_edge_properties(df['tsneX'].values,
                                   df['tsneY'].values,
                                   x1=df['PC1'].values,
                                   y1=df['PC2'].values,
                                   label_radio=['tSNE','PCA'],
                                   size=df['survival_months'].fillna(1).values / 10,
                                   color=df['labx'].values,
                                   tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values,
                                   scale=True)
        >>> #
        >>> # Show the chart
        >>> d3.show()
        >>> #
        >>> # Set specific node properties.
        >>> print(d3.edge_properties)
        >>> d3.edge_properties[0]['size']=50
        >>> d3.edge_properties[0]['color']='#000000'
        >>> d3.edge_properties[0]['tooltip']='I am adjusted!'
        >>> #
        >>> # Configuration can be changed too.
        >>> print(d3.config)
        >>> #
        >>> # Show the chart again with adjustments
        >>> d3.show()

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Scatter.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Scatter', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, cmap=cmap, scale=scale, ylim=ylim, xlim=xlim, label_radio=label_radio, color_background=color_background, dark_mode=dark_mode, reset_properties=reset_properties, notebook=notebook, jitter=jitter, save_button=save_button, show_side_panel=show_side_panel, show_top_panel=show_top_panel, logger=logger)
        # Check exceptions
        Scatter.check_exceptions(x, y, x1, y1, x2, y2, x3, y3, size, color, tooltip, logger)
        # Set node properties
        if df is not None:
            self.set_node_properties(df)
        else:
            self.set_node_properties()
        # Set edge properties
        self.set_edge_properties(x, y, x1=x1, y1=y1, x2=x2, y2=y2, x3=x3, y3=y3, color=color, size=size, tooltip=tooltip, opacity=opacity, c_gradient=c_gradient, stroke=stroke, cmap=self.config['cmap'], scale=self.config['scale'], jitter=self.config['jitter'], logger=logger)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def chord(self,
              df,
              color='source',
              opacity='source',
              ordering='ascending',
              fontsize=10,
              arrowhead=10,
              cmap='tab20',
              title='Chord - D3blocks',
              filepath='chord.html',
              figsize=[900, 900],
              showfig=True,
              overwrite=True,
              notebook=False,
              save_button=True,
              margin=150,
              text_offset=5,
              show_side_panel: bool = True,
              show_top_panel: bool = True,
              color_background=None,
              dark_mode: bool = True,
              return_html: bool = False,
              reset_properties=True,
              ):
        """Chord block.

        A chord represents flows or connections between several entities or nodes.
        Each entity is represented by a fragment on the outer part of the circular layout.
        Then, arcs are drawn between each entity. The size of the arc is proportional to the importance of the flow.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * "source"
                * "target"
                * "weight"
                * "color" (optional)
                * "opacity" (optional)
        color: (default: 'source')
            Link colors in Hex notation. Should be the same size as input DataFrame.
                * "source" : Color edges/links similar to that of source-color node.
                * "target" : Color edges/links similar to that of target-color node.
                * "source-target" : Color edges/link based on unique source-target edges using the colormap.
                * "#ffffff" : All links have the same hex color.
                * ["#000000", "#ffffff",...] : Define per link.
        opacity: (default: 'source')
            Link Opacity. Should be the same size as input DataFrame.
                * 'source': Opacity of edges/links similar to that of source-opacity node.
                * 'target': Opacity of edges/links similar to that of target-opacity node.
                * 0.8: All links have the same opacity.
                * [0.1, 0.75,...]: Set opacity per edge/link.
        ordering: (default: 'ascending')
            Sort the labels.
                * 'ascending'
                * 'descending'
                * '': Do not sort
                * ['label1', 'label2', 'label3']: Custom sort. Note that all labels shoul be included only once for the best result.
        fontsize : int, (default: 8)
            The Fontsize.
        arrowhead : int, (default: 10)
            The head of the arrow.
                * -1: No arrow
                * 10: default
                * 50: The larger the more pointy the arrow becomes
        cmap : String, (default: 'tab20')
            colormap is only used in case color=None. All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv'
        title : String, (default: None)
            Title of the figure.
                * 'Chord'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [900, 900]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()
        margin : int, (default: 150)
                * Margin around the chord diagram in pixels.
                * Larger values create more space around the diagram.
        text_offset : int, (default: 5)
                * Additional offset for text labels in pixels.
                * Larger values move labels further from the chord arcs.
        show_side_panel : bool, (default: True)
                * True: Show the left side panels (Export / Save, Appearance, Physics).
                * False: Hide left side panels.
        show_top_panel : bool, (default: True)
                * True: Show the top bar (logo, ordering radios, theme).
                * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults (#222222 dark, #ffffff light)
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
                * True: Start in dark theme.
                * False: Start in light theme.

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
            Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Plot
        >>> d3.chord(df)
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Plot with very large margins for long labels
        >>> d3.chord(df,
        >>>          filepath='chord_large_margins.html',
        >>>          figsize=[1200, 1200],  # Even larger figure size
        >>>          margin=300,  # Large margin for long labels
        >>>          text_offset=50)  # Large text offset

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Chord', frame=False)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df, opacity=0.2, cmap='tab20')
        >>> d3.set_edge_properties(df, color='source', opacity='source')
        >>> #
        >>> # Show the chart
        >>> d3.show()
        >>> #
        >>> # Make some edits to highlight the Nuclear node
        >>> # d3.node_properties
        >>> d3.node_properties.get('Nuclear')['color']='#ff0000'
        >>> d3.node_properties.get('Nuclear')['opacity']=1
        >>> # Show the chart
        >>> #
        >>> d3.show()
        >>> # Make edits to highlight the Nuclear Edge
        >>> d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'color'] = '#ff0000'
        >>> d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'opacity'] = 0.8
        >>> d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'weight'] = 1000
        >>> #
        >>> # Show the chart
        >>> d3.show()

        Examples
        --------
        >>> # Change the order of the labels.
        >>> #
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Custom order of the labels
        >>> d3.chord(df, ordering=np.sort(np.unique(df['source'].values)))
        >>> #
        >>> # Sort Ascending
        >>> d3.chord(df, ordering='ascending')
        >>> #
        >>> # Sort Descending
        >>> d3.chord(df, ordering='descending')
        >>> #
        >>> # Do not sort
        >>> d3.chord(df, ordering='')

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Chord.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Chord', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, fontsize=fontsize, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, cmap=cmap, notebook=notebook, ordering=ordering, arrowhead=arrowhead, save_button=save_button, margin=margin, text_offset=text_offset, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, logger=logger)
        # Set node properties
        if reset_properties or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=cmap)
        # Set edge properties
        self.set_edge_properties(df, color=color, opacity=opacity, cmap=cmap, logger=logger)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def imageslider(self,
                    img_before,
                    img_after,
                    scale=True,
                    colorscale=-1,
                    background='#000000',
                    color_background='black',
                    dark_mode: bool = True,
                    title='Imageslider - D3blocks',
                    filepath='imageslider.html',
                    figsize = [None, None],
                    showfig=True,
                    notebook=False,
                    return_html: bool = False,
                    overwrite=True):
        """Imageslider Block.

        The imageslider allows comparison of two images. This is useful in case there is a before and after state.
        For demonstration purposes, the example can be loaded from the Southern Nebula image that is taken with the
        Hubble telescope, and can be easily compared to that of the newest telescope. The javascript code is forked
        from JohnEdChristensen and then Pythonized to easily make comparisons between images.

        Parameters
        ----------
        img_before : String
            absolute path to before image.
        img_after : String
            absolute path to after image.
        scale : bool, default: True
            Scale image in range [0, 255], by img*(255/max(img))
                * True: Scaling image
                * False: Leave image untouched
        colorscale : int, default: -1 (untouched)
            colour-scaling from opencv.
                * 0: cv2.IMREAD_GRAYSCALE
                * 1: cv2.IMREAD_COLOR
                * 2: cv2.IMREAD_ANYDEPTH
                * 8: cv2.COLOR_GRAY2RGB
                * -1: cv2.IMREAD_UNCHANGED
        color_background : list or str or None, (default: None)
            Page background as ``[dark_hex, light_hex]``. Also accepts a single
            hex string (same color for both themes), ``'streamlit'``, or
            ``'darkblue'``. None uses theme defaults (``#222222`` / ``#ffffff``).
        dark_mode : bool, (default: True)
            True: dark theme (default body). False: light theme (``body.light``).
        title : String, (default: None)
            Title of the figure.
                * 'Imageslider'
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [900, 900]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.

        Returns
        -------
        None.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Local images
        >>> img_before, img_after = d3.import_example('southern_nebula')
        >>> #
        >>> # Internet location
        >>> img_before, img_after = d3.import_example('southern_nebula_internet')
        >>> #
        >>> # Read the image in array
        >>> img_before = cv2.imread(img_before, -1)
        >>> img_after = cv2.imread(img_after, -1)
        >>> #
        >>> # Plot
        >>> d3.imageslider(img_before, img_after)
        >>> #
        >>> # Plot
        >>> d3.imageslider(img_before, img_after, showfig=True, scale=True, colorscale=2, figsize=[400, 400])

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Imageslider.html

        """
        # Cleaning
        self._clean(clean_config=False)

        self.config['chart'] ='imageslider'
        self.config['img_before'] = img_before
        self.config['img_after'] = img_after
        self.config['scale'] = scale
        self.config['colorscale'] = colorscale
        self.config['color_background'] = color_background
        self.config['dark_mode'] = dark_mode
        self.config['filepath'] = utils.set_path(filepath, logger)
        self.config['title'] = title
        self.config['showfig'] = showfig
        self.config['overwrite'] = overwrite
        self.config['notebook'] = notebook
        self.config['figsize'] = figsize
        self.config['save_button'] = False
        self.config['logo'] = self.logo
        self.chart = eval('Imageslider')
        # if self.config['filepath'] is None: raise Exception('filepath can not be None.')
        # Preprocessing
        self.config = Imageslider.preprocessing(self.config, logger=logger)
        # Create the plot
        html = Imageslider.show(self.config, logger)
        # Open the webbrowser
        # self.open_browser(logger=logger)
        # Display the chart
        self.display(html)
        if return_html:
            return html

    def sankey(self,
               df,
               color=None,
               node={"align": "justify", "width": 15, "padding": 15, "color": "currentColor"},
               link={"color": "source-target", "stroke_opacity": 0.5, 'color_static': '#d3d3d3'},
               margin={"top": 5, "right": 1, "bottom": 5, "left": 1},
               fontsize: int = 10,
               title='Sankey - D3blocks',
               filepath='sankey.html',
               figsize=[1024, 768],
               showfig=True,
               overwrite=True,
               notebook=False,
               save_button: bool = True,
               show_side_panel: bool = True,
               show_top_panel: bool = True,
               dark_mode: bool = True,
               color_background=None,
               return_html: bool = False,
               reset_properties=True,
               ):
        """Sankey block.

        A Sankey chart is a visualization to depict a flow from one set of values to another.
        The nodes in this case are represented as the rectangle boxes, and the flow or arrows are the links.
        The width of the arrow is proportional to the flow rate. Sankeys are best used when you want to show
        many-to-many relationships or to discover multiple paths through a set of stages. For example, the traffic
        flows from pages to other pages on your website. For demonstration purposes, the "energy" and "stormofswords"
        dataset can be used. The javascript code is forked from Mike Bostock and then Pythonized.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source'
                * 'target'
                * 'weight'
        color : dict or None.
            Dictionary containing node with color information.
                color={'Nuclear': '#FF0000', 'Wind':'#FF0000'}
        link : dict.
            Dictionary containing edge or link information.
                * "linkColor" : "source", "target", "source-target"
                * "linkStrokeOpacity" : 0.5
                * "color_static": '#0f0f0f' or "grey", "blue", "red" etc
        fontsize: int or dict.
                * 10 : All nodes get this fontsize
                * {'Nuclear': 10, 'Wind': 20}
        margin : dict.
            margin, in pixels.
                * "top" : 5
                * "right" : 1
                * "bottom" : 5
                * "left" : 1
        node : dict.
                * "align" : "left", "right", "justify", "center"
                * "width" : 15 (width of the node rectangles)
                * "padding" : 15 (vertical seperation between the nodes)
                * "color" : "currentColor", "grey", "black", "red", etc
        title : String, (default: None)
            Title of the figure.
                * 'Sankey'
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [800, 600]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        show_side_panel : bool, (default: True)
                * True: Show the left side panels (Display, Export / Save).
                * False: Hide the left side panels.
        show_top_panel : bool, (default: True)
                * True: Show the top panel (logo, search, theme).
                * False: Hide the top panel.
        dark_mode : bool, (default: True)
                * True: Start in dark theme.
                * False: Start in light theme.
        color_background : list of str or None, (default: None)
            Background colors for plot center, top bar, and side panels:
            ``[dark_hex, light_hex]``. None → ``['#222222', '#ffffff']``.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Plot
        >>> d3.sankey(df)
        >>> #

        Examples
        --------
        >>> # Adjust node and edge properties
        >>> #
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Sankey', frame=True)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df)
        >>> print(d3.node_properties)
        >>> #
        >>> d3.set_edge_properties(df, color='target', opacity='target')
        >>> print(d3.edge_properties)
        >>> #
        >>> # Show the chart
        >>> d3.show()

        Examples
        --------
        >>> # Create Custom colors
        >>> #
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Sankey', frame=True)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Custom color the nodes
        >>> html = d3.sankey(df.copy(), filepath=r'c://temp//sankey.html', color={'Nuclear': '#FF0000', 'Wind':'#000000', 'Electricity grid':'#FF0000'})
        >>> #
        >>> # Alternatively:
        >>> d3 = D3Blocks(chart='Sankey', frame=True)
        >>> df = d3.import_example(data='energy')
        >>> d3.set_node_properties(df, color={'Nuclear': '#FF0000', 'Wind':'#FF0000', 'Electricity grid':'#7FFFD4', 'Bio-conversion':'#000000', 'Industry': '#000000'})
        >>> d3.set_edge_properties(df, color='target', opacity='target')
        >>> d3.show(filepath=r'c://temp//sankey.html')
        >>> #

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Sankey.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Sankey', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, link=link, node=node, margin=margin, reset_properties=reset_properties, notebook=notebook, save_button=save_button, fontsize=fontsize, show_side_panel=show_side_panel, show_top_panel=show_top_panel, dark_mode=dark_mode, color_background=color_background, logger=logger)
        # Cleaning of data
        # df = utils.pre_processing(df, clean_source_target=True)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'], color=color, fontsize=self.config['fontsize'], node=self.config['node'])
        # Set edge properties
        self.set_edge_properties(df)
        # Create the plot and return html
        html = self.show()
        if return_html:
            return html

    def movingbubbles(self,
                      df,
                      datetime: str = 'datetime',
                      sample_id: str = 'sample_id',
                      state: str = 'state',
                      center: str = None,
                      size=5,
                      color=None,
                      opacity = 0.6,
                      stroke = '#000000',
                      shape: str = None,
                      tooltip: str = None,
                      label: str = None,
                      cmap: str = 'Set1',
                      color_method: str = 'auto',
                      dt_format: str = '%d-%m-%Y %H:%M:%S',
                      damper: float = 1,
                      collision: float = 0.15,
                      fontsize: int = 14,
                      timedelta: str = 'minutes',
                      standardize: str = 'samplewise',
                      timelines: str = None,
                      speed: dict = {"slow": 750, "medium": 250, "fast": 25, "superfast": 5},
                      figsize = [1024, 768],
                      note: str = None,
                      time_notes: str = None,
                      show_side_panel: bool = True,
                      show_top_panel: bool = True,
                      dark_mode: bool = True,
                      color_background=None,
                      node_text_inside: bool = True,
                      title: str = 'Movingbubbles - D3Blocks',
                      filepath: str = 'movingbubbles.html',
                      showfig: bool = True,
                      overwrite: bool = True,
                      notebook: bool = False,
                      save_button: bool = True,
                      return_html: bool = False,
                      reset_properties: bool = True,
                      ):
        """Movingbubbles block.

        The MovingBubbles provides insights into when one action follows the other across time. It can help to
        understand the movements of entities, and whether clusters occur at specific time points and state(s).
        It may not be the most visually efficient method, but it is one of the more visually satisfying ones with
        force-directed and colliding nodes. The function d3.import_example('random_time') is created to generate
        a randomized dataset with various states. The input dataset should contain 3 columns;

            * DateTime column: Describes the data-time when an event occurs.
            * State column: Describes what the particular state was at that point of time of the specific sample_id.
            * Sample_id column: A sample can have multiple states at various time points but can not have two states at exactly the same point in time.

        Parameters
        ----------
        df : Input data, pd.DataFrame()
            Input data.
        datetime : str, (default: 'datetime')
            Name of the column with the datetime.
        sample_id : str, (default: 'sample_id')
            Name of the column with the sample ids.
        state : str, (default: 'state')
            Name of the column with the states.
        center : String, (default: None)
            Center this category.
        size : int, list/array/Series, or dictionary. (default: 5)
            Size the nodes.
                * 5: set all nodes to this size.
                * 'weight': name of a column in ``df`` with the (numeric) sizes. Same as passing ``df['weight']``.
                * [4, 10, 5, ...]: array-like of the same length as ``df``, aligned positionally with its rows (same convention as ``d3.scatter``'s ``size``).
                * {'0': 4, '1': 10, '2': 5, ..}: dict keyed by sample_id value.

        color : str, list/array/Series, or dictionary. (default: None)
            Color the nodes.
                * '#000FFF': set all nodes to this color.
                * 'age': name of a column in ``df``. Same as passing ``df['age']``: hex colors are used as is, other values are mapped to colors using ``cmap``.
                * ['#808080', '#FFF000', ...]: array-like hex colors of the same length as ``df``, aligned positionally with its rows.
                * ['Netherlands', 'Germany', ...]: array-like category labels of the same length as ``df``; labels are mapped to colors using ``cmap``.
                * {'0': '#808080', '1': '#FFF000', '3': '#000000', ..}: dict keyed by sample_id value with hex colors.
                * {'0': 'NL', '1': 'DE', ..}: dict keyed by sample_id value with category labels; labels are mapped to colors using ``cmap``.
                * None: Colors are based on sample_id using ``cmap``.
        opacity : float, list/array/Series, or dictionary, (default: 0.6)
            Opacity of the bubbles [0-1].
                * 0.6: set all nodes to this opacity.
                * 'opacity': name of a column in ``df`` with the (numeric) opacities. Same as passing ``df['opacity']``.
                * [0.4, 0.9, ...]: array-like of the same length as ``df``, aligned positionally with its rows.
                * {'0': 0.4, '1': 0.9, ..}: dict keyed by sample_id value.
        stroke : str, list/array/Series, or dictionary, (default: '#000000')
            Stroke color of the bubbles.
                * '#000000': set all nodes to this stroke color.
                * 'country': name of a column in ``df``. Hex colors are used as is, other values (labels) are mapped to colors using ``cmap``.
                * ['#000000', '#ffffff', ...]: array-like of the same length as ``df``, aligned positionally with its rows.
                * {'0': '#000000', '1': '#ffffff', ..}: dict keyed by sample_id value.

        color_method : str
            Coloring mode of the nodes.
                * 'auto' (default): if ``color`` is provided, use node colors ('node'); otherwise use state colors ('state').
                * 'state': Use the colors defined per state (``d3.node_properties``), so bubble colors change with activity/state.
                * 'node': Use the colors defined on nodes (from ``color`` / ``d3.edge_properties``), so each sample keeps its assigned color.
        dt_format : str
            Date time format.
                * '%d-%m-%Y %H:%M:%S'.
        damper : float, (default: 1)
            Movement of samples. A smaller number is slower/smoother movement.
                * 0.1: min
                * 10: max

            Sets the initial value of the "Damper" slider in the Physics panel.
        collision : float, (default: 0.15)
            Strength of the push-apart between overlapping bubbles [0-1].
                * 0: no collision (bubbles may overlap freely; cheapest for large datasets).
                * 0.15: default. Calm, settles quickly also with hundreds of bubbles.
                * 0.5 and higher: bubbles are pushed apart strongly; dense clusters can start to pulse.

            Sets the initial value of the "Collision strength" slider in the Physics panel.

        fontsize : int, (default: 14)
            Fontsize of the states.
        timedelta : String, (default: 'minutes')
            The time delta between states. Change accordingly.
                * 'seconds'
                * 'minutes'
                * 'days'

        standardize : str. (default: None)
            Method to standardize the data.
                * None: standardize over the entire timeframe. Sample_ids are dependent to each other.
                * 'samplewise': Standardize per sample_id by substracting the minimum time per sample_id.
                * 'relative': Standardize across the entire dataframe after sorting on time. Each action is relative to the previous one in time without considering sample_id.
                * 'minimum': Movements are relative to the minimum time in the dataset.
        timelines : str, (default: None)
            Optional column name (e.g. 'age', 'country') that defines separate
            timelines. None (default) = one shared timeline over the full
            dataframe. When set, the chosen ``standardize`` method is applied
            independently inside each group of that column, so a joint
            multi-group dataframe behaves like running the same method on each
            group subset separately. The column must exist in ``df``; otherwise
            an error is raised. Use this to avoid the "averaging out" effect of
            a shared global timeline across groups.

        speed : dict, (default: {"slow": 1000, "medium": 200, "fast": 50, "superfast": 20})
            Reference delays (ms) for the playback speed continuum. Lower values move time faster.
            Keys map to slider regions; ``slow`` is the slowest non-stopped delay and
            ``superfast`` is the fastest (right end of the slider).

        note : str, (default: None)
            A specific note, such as project description can be put on the html page.
                * None: Default text will be provided about the simulation, and states.
        time_notes : dict, (default: None)
            The time notes will be shown between specific time points.

            Example::

                time_notes = [{"start_minute": 1,
                               "stop_minute": 5,
                               "note": "Enter your note here and it is shown between 1 min and 5 min."}]
                time_notes.append({"start_minute": 6, "stop_minute": 10, "note": "Enter your second note here and it is shown between 6 min and 10 min."})

        show_side_panel : bool, (default: True)
            True: Show left side panels (Export / Save, Layout, Physics, Variables, Filtering).
            False: Hide left side panels.
        show_top_panel : bool, (default: True)
            True: Show the top bar (logo, time scrubber, play/pause, theme).
            False: Hide the top bar.
        dark_mode : bool, (default: True)
            True: Start in dark theme.
            False: Start in light theme.
        color_background : list of str, str, or None, (default: None)
            Backgrounds for center / top / side panels as ``[dark_hex, light_hex]``.
            Named themes: ``'streamlit'``, ``'darkblue'``. None → ``['#222222', '#ffffff']``.
        node_text_inside : bool, (default: True)
            True: Per-bubble labels (Layout -> Label) are centered inside the node, with the text color automatically switched between black/white for contrast against the node's fill color.
            False: Labels are placed above the node, matching the theme's text color (this was the only behavior previously).
        shape : str, (default: None)
            Name of a categorical column in ``df`` that is mapped to bubble shapes (circle, square, triangle, diamond).
            Sets the initial value of Layout -> Shape in the left side panel.
            Default (None): all bubbles are circles. Use e.g. ``'country'`` for one shape
            per unique value in the ``country`` column.
        tooltip : str, (default: None)
            Name of a column in ``df`` (or the ``state`` column) of which the value is shown when hovering a bubble.
            Sets the initial value of Layout -> Tooltip in the left side panel.
            Default (None): no tooltip.
        label : str, (default: None)
            Name of a column in ``df`` (or the ``state`` column) that is written on each bubble.
            Sets the initial value of Layout -> Label in the left side panel.
            Default (None): no label.

        cmap : String, (default: 'Set1')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2'
                * 'rainbow', 'bwr', 'binary', 'seismic'
                * 'Blues', 'Reds', 'Pastel1', 'Paired'
                * 'twilight', 'hsv', 'inferno'
        title : String, (default: None)
            Title of the figure.
                * 'Movingbubbles'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [780, 800]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('random_time', n=10000, c=300, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
        >>> #
        >>> # Plot
        >>> d3.movingbubbles(df, speed={"slow": 1000, "medium": 200, "fast": 50, "superfast": 20}, filepath='movingbubbles.html')
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='movingbubbles', frame=False)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
        >>> #
        >>> # Coloring the states.
        >>> d3.set_node_properties(df['state'])
        >>> print(d3.node_properties)
        >>> # Color the sleeping state black
        >>> d3.node_properties.get('Sleeping')['color']='#000000'
        >>> #
        >>> d3.set_edge_properties(df)
        >>> print(d3.edge_properties)
        >>> #
        >>> # Show
        >>> d3.show(title='Movingbubbles with adjusted configurations')

        Examples
        --------
        >>> # Load d3blocks
        >>> import random
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='movingbubbles')
        >>> #
        >>> # Import example
        >>> df = d3.import_example('random_time', n=10000, c=300, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
        >>> #
        >>> # Specify the colors and node sizes for the specific sample_id or for demonstration, generated randomly
        >>> # size = {1: 15, 3: 30, 5: 25}
        >>> size = {i: random.randint(2, 15) for i in range(1, 100)}
        >>> color = {1: '#FF0000', 3: '#000FFF'}
        >>> #
        >>> # Show
        >>> d3.movingbubbles(df, color=color, size=size)

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/MovingBubbles.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Movingbubbles', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, timedelta=timedelta, speed=speed, damper=damper, collision=collision, shape=shape, tooltip=tooltip, label=label, note=note, time_notes=time_notes, fontsize=fontsize, standardize=standardize, timelines=timelines, center=center, datetime=datetime, sample_id=sample_id, state=state, reset_properties=reset_properties, cmap=cmap, dt_format=dt_format, notebook=notebook, color_method=color_method, color=color, save_button=save_button, show_side_panel=show_side_panel, show_top_panel=show_top_panel, dark_mode=dark_mode, color_background=color_background, node_text_inside=node_text_inside, opacity=opacity, stroke=stroke, logger=logger)
        # Set node properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df[self.config['state']].values, center=self.config['center'], cmap=self.config['cmap'], logger=logger)
        # Set edge properties
        self.set_edge_properties(df, timedelta=self.config['timedelta'], state=self.config['state'], datetime=self.config['datetime'], sample_id=self.config['sample_id'], size=size, color=color, opacity=self.config['opacity'], stroke=self.config['stroke'], standardize=self.config['standardize'], timelines=self.config.get('timelines'), dt_format=self.config['dt_format'], logger=logger)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def timeseries(self,
                   df,
                   datetime='datetime',
                   dt_format: str = '%d-%m-%Y %H:%M:%S',
                   sort_on_date=True,
                   whitelist=None,
                   fontsize=10,
                   cmap='Set1',
                   title='D3Blocks',
                   filepath='timeseries.html',
                   figsize=[None, None],
                   showfig=True,
                   overwrite=True,
                   notebook=False,
                   save_button: bool = True,
                   show_side_panel: bool = True,
                   show_top_panel: bool = True,
                   color_background=None,
                   dark_mode: bool = True,
                   return_html: bool = False,
                   reset_properties=True,
                   ):
        """Timeseries block.

        The TimeSeries can be used in case a date-time element is available, and where the time-wise values
        directly follow up with each other. The TimeSeries block supports enabling/disabling columns of interest,
        brushing and zooming to quickly focus on regions of interest or plot specific features, such as stocks together
        in a single chart.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the columns "datetime" together with the names of the timeseries to plot.
        datetime : str, (default: None)
            Column name that contains the datetime.
        dt_format : str
            Date time format.
                * '%d-%m-%Y %H:%M:%S'.
        sort_on_date : Bool (default: True)
            Sort on date.
                * True: Sort on datetime.
                * False: Do not change the input order.
        whitelist : str, optional
            Keep only columns containing this (sub)string (case insensitive)
        fontsize : int, (default: 14)
            Fontsize of the fonts in the circle.
        cmap : String, (default: 'Set1')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv', 'inferno'
        title : String, (default: None)
            Title of the figure.
                * 'Timeseries'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [None, None]: Auto-size to fill available screen width/height (recommended).
                * [1200, 500]: Fixed size.
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        show_side_panel : bool, (default: True)
                * True: Show the left side panels (Export / Save, Filtering, Appearance).
                * False: Hide left side panels.
        show_top_panel : bool, (default: True)
                * True: Show the top bar (logo, theme).
                * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
                * True: Start in dark theme.
                * False: Start in light theme.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> #
        >>> # Import
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Import example
        >>> df = d3.import_example('climate')
        >>> #
        >>> # Show
        >>> d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', fontsize=10, figsize=[850, 500])
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Timeseries', frame=False)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('climate')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df.columns.values)
        >>> d3.node_properties.get('wind_speed')['color']='#000000'
        >>> print(d3.node_properties)
        >>> #
        >>> d3.set_edge_properties(df, datetime='date', dt_format='%Y-%m-%d')
        >>> d3.edge_properties
        >>> #
        >>> # Show
        >>> d3.show(title='Timeseries with adjusted configurations')
        >>> #

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Timeseries.html

        """
        # Cleaning
        self._clean(clean_config=False)
        # Store chart
        self.chart = set_chart_func('Timeseries', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, fontsize=fontsize, sort_on_date=sort_on_date, datetime=datetime, cmap=cmap, whitelist=whitelist, reset_properties=reset_properties, dt_format=dt_format, notebook=notebook, save_button=save_button, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, logger=logger)
        # Set node properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df.columns.values, cmap=self.config['cmap'], whitelist=self.config['whitelist'], datetime=self.config['datetime'])
        # Set edge properties
        self.set_edge_properties(df, dt_format=self.config['dt_format'], datetime=self.config['datetime'], logger=logger)
        # Create the plot
        html = self.show()
        # Return
        if return_html:
            return html


    def heatmap(self,
                df,
                scaler='zscore',
                color='cluster',
                cmap='Set2',
                filepath='heatmap.html',
                title='Heatmap - D3blocks',
                stroke='red',
                fontsize=10,
                fontsize_mouseover=18,
                description=None,
                cluster_params = {'cluster': 'agglomerative',
                                  'evaluate': 'silhouette',
                                  'metric': 'euclidean',
                                  'linkage': 'complete',
                                  'min_clust': 3,
                                  'max_clust': 25,
                                  'normalize': False},
                figsize=[720, 720],
                showfig=True,
                overwrite=True,
                notebook=False,
                save_button: bool = True,
                show_side_panel: bool = True,
                show_top_panel: bool = True,
                color_background=None,
                dark_mode: bool = True,
                return_html: bool = False,
                reset_properties=True,
                ):
        """Heatmap block.

        heatmap is a Python package to create interactive heatmaps based on d3js.
        The heatmap allows interactive clustering where the cluster coloring can be customized.
        Clusters are colored and within each cluster the color is incremental based on the value.
        Adjacency matrix must be symetric.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data. The index and column names are used for the row/column naming.
        scaler : str, (default: 'zscore')
            Scale the edge-width using the following scaler:
            'zscore' : Scale values to Z-scores.
            'minmax' : The sklearn scaler will shrink the distribution between minmax.
            None : No scaler is used.
        color : str or list
            Class label to color the clustering.
                * 'cluster': colors are based on clustering
                * 'label': colors are based on the presence of unique labels
        stroke : String, (default: 'red').
            Color of the recangle when hovering over a cell.
                * 'red'
                * 'black'
        fontsize : int, (default: 10)
            The fontsize of the columns and rows
        fontsize_mouseover : int, (default: 10)
            The fontsize of the columns and rows with mouse-over
        description : String, (default: 'Heatmap description')
            Description text of the heatmap.
        cluster_params : dict (defaults)
            Parameters for clustering the data and using the cluster labels to color the heatmap. See references for more information.
        cmap : String, (default: 'Set1')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv', 'inferno'
        title : String, (default: None)
            Title of the figure.
                * 'Heatmap'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [800, 800]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        show_side_panel : bool, (default: True)
                * True: Show the left side panels (Export / Save, Display).
                * False: Hide left side panels.
        show_top_panel : bool, (default: True)
                * True: Show the top bar (logo, search, reset, theme).
                * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
                * True: Dark theme by default.
                * False: Light theme by default.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('stormofswords')  # 'energy'
        >>> #
        >>> # Plot
        >>> d3.heatmap(df)
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Change cluster parameters
        >>> d3.heatmap(df, cluster_params={'evaluate':'dbindex',
        >>>                                'metric':'hamming',
        >>>                                'linkage':'complete',
        >>>                                'normalize': False,
        >>>                                'min_clust': 3,
        >>>                                'max_clust': 15})
        >>> #

        Examples
        --------
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('bigbang')
        >>> #
        >>> # Plot and color on label
        >>> d3.heatmap(df, color=[1,1,1,2,2,2,3])
        >>> d3.node_properties
        >>> #
        >>> # Plot and specify the hex color
        >>> d3.heatmap(df, color=['#FFF000', '#FFF000', '#FFF000', '#000FFF' , '#000FFF', '#000FFF', '#000FFF'])
        >>> d3.node_properties

        Examples
        --------
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Network graph
        >>> d3.d3graph(df, charge=800, collision=2, showfig=True)
        >>> #
        >>> # Extract the node colors from the network graph.
        >>> node_colors = d3.D3graph.node_properties
        >>> #
        >>> # Heatmap
        >>> d3 = D3Blocks()
        >>> # Create the heatmap but do not show it yet because we first need to adjust the colors
        >>> d3.heatmap(df, showfig=False)
        >>> # Update the colors of the network graph to be consistent with the colors
        >>> d3.node_properties
        >>> #
        >>> for i, label in enumerate(d3.node_properties['label']):
        >>>     if node_colors.get(label) is not None:
        >>>         d3.node_properties.loc[i, 'color'] = node_colors.get(label)['color']
        >>> #
        >>> d3.show(showfig=True, figsize=[600, 600], fontsize=8, scaler='zscore')

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Heatmap.html
        * https://erdogant.github.io/clusteval/

        """
        if len(df.columns.unique())!=len(df.columns):
            logger.warning('[Input data should contain unique column names otherwise d3js randomly removes the non-unique ones.')
        if len(df.index.unique())!=len(df.index):
            logger.warning('Input data should contain unique index names otherwise d3js randomly removes the non-unique ones.')

        # Cleaning
        df = utils.remove_quotes(df)
        # Convert to source-target
        if not np.all(np.isin(['source', 'target'], df.columns.values)):
            df = self.adjmat2vec(df)
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Heatmap', logger)
        # Store properties
        self.config = self.chart.set_config(scaler=scaler, fontsize=fontsize, fontsize_mouseover=fontsize_mouseover, config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, reset_properties=reset_properties, notebook=notebook, color=color, description=description, stroke=stroke, cmap=cmap, cluster_params=cluster_params, save_button=save_button, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, logger=logger)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'])
        # Color on cluster labels
        self.chart.set_colors(df, node_properties=self.node_properties, config=self.config, logger=logger)
        # Set edge properties
        self.edge_properties = self.chart.set_edge_properties(df, config=self.config, logger=logger)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def matrix(self,
               df,
               scale=False,
               stroke='red',
               description=None,
               vmin=None,
               vmax=None,
               cmap='interpolateInferno',
               fontsize=10,
               title='Matrix - D3blocks',
               figsize=[700, 500],
               showfig=True,
               filepath='matrix.html',
               overwrite=True,
               notebook=False,
               save_button: bool = True,
               return_html: bool = False,
               reset_properties=True,
               ):
        """Matrix block.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data. The index and column names are used for the row/column naming.
        scale : Bool, (default: True).
            Scale data in range Scaling in range by X*(100/max(X)).
                * True: Scale the values.
                * False: Do not scale.

        stroke : String, (default: 'red').
            Color of the recangle when hovering over a cell.
                * 'red'
                * 'black'

        description : String.
            Description text of the heatmap.
        vmax : Bool, (default: 100).
            Range of colors starting with maximum value. Increasing this value will color the cells more discrete.
                * 1 : cells above value >1 are capped.

            If None: cells are colored based on the maximum value in the input data.

        cmap : String, (default: 'interpolateInferno').
            The colormap scheme. See references for more schmes.
                * 'interpolateInferno'
                * 'interpolatePRGn'
                * 'interpolateBlues'
                * 'interpolateGreens'
                * 'interpolateTurbo'
                * 'interpolateViridis'
                * 'interpolateInferno'
                * 'interpolateRainbow'
                * 'interpolateSinebow'
        fontsize : int, (default: 10).
            Font size for the X and Y labels.
        title : String, (default: None)
            Title of the figure.
                * 'Heatmap'
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [800, 800]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Examples
        --------
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = pd.DataFrame(np.random.randint(0, 10, size=(6, 20)))
        >>> #
        >>> # Plot
        >>> d3.matrix(df)
        >>> #
        >>> d3.matrix(df,
                      vmin=1,
                      fontsize=10,
                      title='D3blocks Matrix',
                      figsize=[600, 300],
                      cmap='interpolateGreens',
                      filepath='matrix.html',
                      )

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Heatmap.html
        * https://github.com/d3/d3-scale-chromatic

        """
        if len(df.columns.unique())!=len(df.columns):
            logger.warning('Input data should contain unique column names otherwise d3js randomly removes the non-unique ones.')
        if len(df.index.unique())!=len(df.index):
            logger.warning('Input data should contain unique index names otherwise d3js randomly removes the non-unique ones.')

        adjmat = df.copy()
        # Cleaning
        adjmat = utils.remove_quotes(df)
        # Rescale data
        if scale: adjmat = utils.scale(adjmat, vmax=vmax, make_round=True, logger=logger)
        df = self.adjmat2vec(adjmat)
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Matrix', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, reset_properties=reset_properties, notebook=notebook, description=description, vmax=vmax, vmin=vmin, stroke=stroke, cmap=cmap, scale=scale, fontsize=fontsize, save_button=save_button, logger=logger)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap='Set2')
        # Set edge properties
        html = self.chart.set_properties(df, self.config, self.node_properties, logger)
        # Display the chart
        self.display(html)
        if return_html:
            return html

    def d3graph(self,
                df,
                color='cluster',
                size='degree',
                opacity='degree',
                scaler='zscore',
                directed=False,
                marker_start=None,
                marker_end='arrow',
                marker_color='#808080',
                title='D3graph - D3blocks',
                filepath='d3graph.html',
                cmap='Set2',
                figsize=[None, None],
                # Network physics
                collision=0.5,
                charge=600,
                link_tension: float = 1,
                # Slider properties
                slider=[None, None],
                set_slider=0,
                show_slider=True,
                click={'fill': None, 'stroke': 'black', 'size': 1.3, 'stroke-width': 3},
                # GUI properties
                color_background = None,
                show_top_panel: bool = True,
                show_side_panel: bool = True,
                dark_mode = True,
                sticky: bool = None,
                node_text_inside: bool = False,
                max_ticks: int = 300,
                label_zoom_threshold: float = 0.4,
                canvas_edge_threshold: int = 2000,
                # Density
                show_density: bool = False,
                density_grid_size: int = 60,
                density_blur: int = 15,
                density_opacity: float = 0.8,
                highlight_full_network: bool = True,
                # Various
                support='text',
                notebook=False,
                showfig=True,
                overwrite=True,
                return_html: bool = False,
                ):
        """d3graph block.

        d3graph is integrated in d3blocks and is to create interactive and stand-alone D3 force-directed graphs.
        The input data is a dataframe containing source, target, and weight. In underneath example, we load the energy
        dataset which contains 68 relationships that are stored in a DataFrame with the columns source, target, and weight.
        The nodes are colored based on the Louvain heuristics which is the partition of highest modularity, i.e.
        the highest partition of the dendrogram generated by the Louvain algorithm. The strength of the edges is based
        on the weights. To explore the network, and the strength of the edges more extensively, the slider
        (located at the top) can break the network based on the edge weights. The ouput is a html file that is
        interactive and stand alone. For demonstration purposes, the "energy" and "stormofswords" dataset can be used.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source'
                * 'target'
                * 'weight'
        color : list of strings (default: '#000080')
            Color of the node.
                * 'cluster' : Colours are based on the community distance clusters.
                * None: All nodes will have the same color (auto generated).
                * ['#000000']: All nodes will have the same hex color.
                * ['#377eb8','#ffffff','#000000',...]: Hex colors are directly used.
                * ['A']: All nodes will have hte same color. Color is generated on CMAP and the unique labels.
                * ['A','A','B',...]:  Colors are generated using cmap and the unique labels accordingly colored.
        size : array of integers (default: 5)
            Size of the nodes.
                * 'degree' opacity is based on the centrality measure.
                * 10: all nodes sizes are set to 10
                * [10, 5, 3, 1, ...]: Specify node sizes
        opacity : list of floats (default: 'degree')
            Set the opacity of the node [0-1] where 0=transparant and 1=no transparancy.
                * None: Colors are inhereted from the initialization
                * 'degree' opacity is based on the centrality measure.
                * 0.99: All nodes will get this transparancy
                * ['0.4, 0.1, 0.3,...]
                * ['A','A','B',...]:  Opacity is generated using cmap and according to the unique labels.
        scaler : str, (default: 'zscore')
            Scale the edge-width using the following scaler:
            'zscore' : Scale values to Z-scores.
            'minmax' : The sklearn scaler will shrink the distribution between minmax.
            None : No scaler is used.
        directed : Bool, (default: False)
            * True: Edges are shown with an marker (e.g. arrow)
            * False: Edges do not show markers.
        marker_start : (list of) str, (default: 'arrow')
            * The start of the edge can be one of the following markers:
            * 'arrow','square','circle','stub',None or ''
        marker_end : (list of) str, (default: 'arrow')
            * The end of the edge can be one of the following markers:
            * 'arrow','square','circle','stub',None or ''
        marker_color : str, (default: '#808080')
            * The label color in hex.
        collision : float, (default: 0.5)
            Response of the network. Higher means that more collisions are prevented.
        charge : int, (default: 400)
            Edge length of the network. Towards zero becomes a dense network. Higher make edges longer.
        cmap : String, (default: 'Set1')
            All colors can be reversed with '_r', e.g. 'binary' to 'binary_r'
                * 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv', 'inferno'
        slider : typle [min: int, max: int]:, (default: [None, None])
            Slider is automatically set to the range of the edge weights.
        set_slider : int, (default: 0)
            0: Set the the slider with all edges connected
            1,2,3, etc: Set slider at a threshold with that particular network state.
        show_slider : bool, (default: True)
            True: Slider is shown in the HTML.
            False: Slider is not shown in the HTML.
        click : dict,
            On node click event. The size depicts the multiplication factor.
                * {'fill': 'red', 'stroke': 'black', 'size': 1.3, 'stroke-width': 3}
                * {'fill': None, 'stroke': '#FFF000', 'size': 2, 'stroke-width': 1}
                * None : No action on click.
        color_background : list or str, optional
                Background for page, top panel, and side panels.
                ``[dark_hex, light_hex]``, or a named preset (e.g. ``'streamlit'``).
                None uses theme defaults.
        dark_mode : bool, optional
            If True, enables dark mode for the visualization. Default is False.
        title : String, (default: None)
            Title of the figure.
                * 'd3graph'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [1500, 800]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        sticky : bool, (default: None)
            When True, nodes stay fixed in place after being dragged (overrides the value set in __init__).
            When False, nodes are released after dragging (default simulation behaviour).
            When None, the value set in __init__ is used.
            Right-click a fixed node to release it back into the simulation.
        max_ticks : int, (default: 300)
            Caps how many simulation ticks run before the force layout auto-stops, instead
            of letting it cool down naturally (which can take thousands of ticks on large
            graphs, each re-running collision detection over every node).
            0 or None: disable the cap and run to natural cooldown.
        label_zoom_threshold : float, (default: 0.6)
            Node and edge labels are hidden below this zoom scale (unreadable anyway, and
            costly to keep rendering for large graphs) and reappear once zoomed back in
            past it. Uses a single CSS class toggle, not per-label work. 0: never hide.
        canvas_edge_threshold : int, (default: 2000)
            Above this many visible edges, edges are drawn on a <canvas> layer instead of
            as individual SVG <line> elements. SVG's per-element DOM overhead is what makes
            tens of thousands of edges freeze the page; canvas draw calls stay cheap
            regardless of edge count.
        show_density : bool, (default: False)
            Adds a node-clustering heatmap layer (grid-binned density of node positions).
        density_grid_size : int, (default: 40)
            Grid resolution for the density heatmap (cells along the longer axis of the
            node bounding box). Higher = finer detail on tight clusters, more cells to draw.
        density_blur : int, (default: 8)
            Blur radius (px) applied to the heatmap for a smooth look instead of a
            blocky grid.
        density_opacity : float, (default: 0.6)
            Maximum heatmap opacity, reached at the highest-density grid cell.
        highlight_full_network : bool, (default: True)
            Controls how much of the graph lights up when a node is clicked.
            True: The entire connected network reachable from the clicked node is highlighted; everything outside that component is dimmed.
            False: Only the clicked node's directly-connected neighbors/edges (one hop) are highlighted, matching the old default behavior.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        show_side_panel : bool, (default: True)
            Render the side panels (Export, Network Statistic, Physics, Statistical Enrichments, Variables, etc.).
            This also enables node selection (Select button in the top panel) and the bottom results panel:
            select nodes, then test which properties (Louvain group, node shape, network statistics) are enriched in the selection.
            Set to False when embedding the generated HTML into an existing page/app that provides its own UI chrome (streamlit).
        show_top_panel : bool, (default: True)
            Render the top chrome (logo, search field, and the Select / Hide Edges / Show Density / light-dark mode buttons).
            The Select button is only shown when show_side_panel=True.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        return_html : bool, (default: False)
                * True: Return the generated HTML string (useful for Streamlit, notebooks, embedding).
                * False: Do not return HTML.

        Returns
        -------
        None.

        Examples
        --------
        >>> # Load library
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy') # 'bigbang', 'stormofswords'
        >>> #
        >>> # Create network using default
        >>> d3.d3graph(df, filepath='d3graph.html')
        >>> #
        >>> # Change scaler
        >>> d3.d3graph(df, scaler='minmax')
        >>> #
        >>> # Change node properties
        >>> d3.D3graph.set_node_properties(color=None)
        >>> d3.D3graph.node_properties['Solar']['size']=30
        >>> d3.D3graph.node_properties['Solar']['color']='#FF0000'
        >>> d3.D3graph.node_properties['Solar']['edge_color']='#000000'
        >>> d3.D3graph.node_properties['Solar']['edge_size']=5
        >>> d3.D3graph.show()
        >>> #
        >>> # Change edge properties
        >>> d3.D3graph.set_edge_properties(directed=True, marker_end='arrow')
        >>> d3.D3graph.show()
        >>> #
        >>> # Node properties
        >>> d3.D3graph.node_properties
        >>> #
        >>> # Node properties
        >>> d3.D3graph.edge_properties
        >>> #
        >>> # After making changes, show the graph again using show()
        >>> d3.D3graph.show()

        References
        ----------
        * Github : https://github.com/erdogant/d3graph
        * Documentation: https://erdogant.github.io/d3graph/
        * Blog

        """
        save_button = True,
        # Cleaning
        self._clean(clean_config=False)

        # Set configs
        self.config['chart'] ='network'
        self.config['title'] = title
        self.config['filepath'] = utils.set_path(filepath)
        self.config['figsize'] = figsize
        self.config['showfig'] = showfig
        self.config['overwrite'] = overwrite
        self.config['collision'] = collision
        self.config['charge'] = -abs(charge)
        self.config['slider'] = slider
        self.config['show_slider'] = show_slider
        self.config['set_slider'] = set_slider
        self.config['click'] = click
        self.config['color_background'] = color_background
        self.config['dark_mode'] = dark_mode
        self.config['notebook'] = notebook

        # Copy of data
        df = df.copy()
        # Remvove quotes from source-target labels
        df = utils.remove_quotes(df)
        # Initialize network graph
        self.D3graph = _D3graph(collision=collision, charge=charge, link_tension=link_tension, slider=slider, support=support)
        # Convert vector to adjmat
        adjmat = d3network.vec2adjmat(df['source'], df['target'], weight=df['weight'])
        # Create default graph
        self.D3graph.graph(adjmat, color=color, size=size, opacity=opacity, scaler=scaler, cmap=cmap)
        # Set some of the edge properties
        self.D3graph.set_edge_properties(directed=directed, marker_start=marker_start, marker_end=marker_end, marker_color=marker_color)
        # Open the webbrowser
        html = self.D3graph.show(figsize=figsize,
                          title=title,
                          filepath=filepath,
                          showfig=showfig,
                          set_slider=set_slider,
                          notebook=notebook,
                          color_background=color_background,
                          dark_mode=dark_mode,
                          click=click,
                          sticky=sticky,
                          node_text_inside=node_text_inside,
                          max_ticks=max_ticks,
                          label_zoom_threshold=label_zoom_threshold,
                          canvas_edge_threshold=canvas_edge_threshold,
                          show_density=show_density,
                          density_grid_size=density_grid_size,
                          density_blur=density_blur,
                          density_opacity=density_opacity,
                          save_button=save_button,
                          show_top_panel=show_top_panel,
                          show_side_panel=show_side_panel,
                          highlight_full_network=highlight_full_network,
                          show_slider=show_slider,
                          overwrite=overwrite,
                          return_html=return_html,
                          )

        if return_html:
            return html

    def elasticgraph(self,
                     df,
                     scaler='zscore',
                     group='cluster',
                     title='Elasticgraph - D3blocks',
                     filepath='Elasticgraph.html',
                     figsize=[None, None],
                     collision=0.5,
                     charge=500,
                     size=4,
                     hull_offset=15,
                     single_click_expand=False,
                     sticky=True,
                     label_zoom_threshold=0.4,
                     notebook=False,
                     showfig=True,
                     show_side_panel: bool = True,
                     show_top_panel: bool = True,
                     dark_mode: bool = True,
                     color_background=None,
                     save_button: bool = True,
                     return_html: bool = False,
                     overwrite=True):
        """D3 Elasticgraph block.

        Elasticgraph is integrated in d3blocks to create interactive and stand-alone D3 force-directed graphs for which
        the groups are clustered. The original d3js is forked from Ger Hobbelts (see references). The input data is a
        dataframe containing source, target, and weight. This graph relies on the properties of d3graph and is also utilized
        in the d3blocks library.
        In underneath example, we load an example dataset which contains K relationships that are stored in a DataFrame
        with the columns source, target, and weight. The nodes are clustered (and colored) based on the Louvain
        heuristics which is the partition of highest modularity, i.e. the highest partition of the dendrogram generated
        by the Louvain algorithm. The strength of the edges is based on the weights. The ouput is a html file that is
        interactive and stand alone. For demonstration purposes, the "bigbang", "energy" and "stormofswords" dataset can
        be used.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source'
                * 'target'
                * 'weight'
        group : list of strings (default: 'cluster')
            Grouping (and coloring) of the nodes.
                * 'cluster' : Colours are based on the community distance clusters.
                * None: All nodes will have the same color (auto generated).
        collision : float, (default: 0.5)
            Response of the network. Higher means that more collisions are prevented (looser spacing between linked nodes). Lower makes the network tighter.
        charge : int, (default: 1000)
            Node repulsion strength. Higher makes nodes push apart more strongly (looser network); towards zero becomes a denser/tighter network.
        size : float, (default: 4)
            Size of the nodes.
        hull_offset : float, (default: 15)
            The higher the number the more the clusters will overlap after expanding.
        single_click_expand: bool, (default: False)
            Nodes are not expanded with a single click.
        sticky : bool, (default: True)
            Pin a node in place after dragging it. Right-click a pinned node to release it back into the simulation.
        label_zoom_threshold : float, (default: 0.4)
            Zoom scale below which node/edge labels are hidden (they reappear when zooming back in).
        title : String, (default: None)
            Title of the figure.
                * 'elasticgraph'
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [None, None] # Full screen
                * [1500, 800]
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        show_side_panel : bool, (default: True)
                * True: Show left side panels (Export / Save, Physics, Display).
                * False: Hide side panels.
        show_top_panel : bool, (default: True)
                * True: Show top bar (logo + theme toggle).
                * False: Hide top bar.
        dark_mode : bool, (default: True)
                * True: Dark theme.
                * False: Light theme (body.light).
        color_background : list or str, optional
                Background for page, top panel, and side panels.
                ``[dark_hex, light_hex]``, or a named preset (e.g. ``'streamlit'``).
                None uses theme defaults.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return the generated HTML string (useful for Streamlit, notebooks, embedding).
                * False: Do not return HTML.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.

        Returns
        -------
        str or None
            HTML string when ``return_html=True``, otherwise ``None``.

        Examples
        --------
        >>> # Load library
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> df = d3.import_example('stormofswords')
        >>> #
        >>> # Create force-directed-network (without cluster labels)
        >>> d3.elasticgraph(df, filepath='Elasticgraph.html')
        >>> #
        >>> # Return HTML without opening a browser (e.g. Streamlit)
        >>> html = d3.elasticgraph(df, showfig=False, return_html=True)
        >>> #
        >>> # Show elasticgraph
        >>> html = d3.Elasticgraph.show()
        >>> #
        >>> # Node properties
        >>> d3.Elasticgraph.D3graph.node_properties
        >>> # d3.Elasticgraph.set_node_properties(color=None)
        >>> d3.Elasticgraph.D3graph.node_properties['Wind']['size']=20
        >>> #
        >>> # Edge properties
        >>> d3.Elasticgraph.D3graph.edge_properties
        >>> d3.Elasticgraph.D3graph.edge_properties[('Wind', 'Electricity_grid')]['label']='TEST'
        >>> #
        >>> # After making changes, show the graph again using show()
        >>> d3.Elasticgraph.show()
        >>> # Show original graph
        >>> d3.Elasticgraph.D3graph.show()
        >>> #
        """
        # Cleaning
        self._clean(clean_config=False)

        # Set configs
        self.config['chart'] ='elasticgraphh'
        self.config['title'] = title
        self.config['filepath'] = utils.set_path(filepath)
        self.config['figsize'] = figsize
        self.config['showfig'] = showfig
        self.config['overwrite'] = overwrite
        self.config['collision'] = collision
        self.config['charge'] = -abs(charge)
        self.config['size'] = size
        self.config['hull_offset'] = hull_offset
        self.config['single_click_expand'] = single_click_expand
        self.config['sticky'] = sticky
        self.config['label_zoom_threshold'] = label_zoom_threshold
        self.config['notebook'] = notebook

        # Copy of data
        df = df.copy()
        # Remvove quotes from source-target labels
        df = utils.remove_quotes(df)
        # Initialize network d3-elasticgraph-network
        self.Elasticgraph = Elasticgraph(collision=collision, charge=charge, radius=size, hull_offset=hull_offset, single_click_expand=single_click_expand, sticky=sticky, label_zoom_threshold=label_zoom_threshold, show_side_panel=show_side_panel, show_top_panel=show_top_panel, dark_mode=dark_mode, color_background=color_background, save_button=save_button)
        # Convert vector to adjmat
        adjmat = d3network.vec2adjmat(df['source'], df['target'], weight=df['weight'])
        # Create default graph
        self.Elasticgraph.graph(adjmat, group=group, scaler=scaler)
        # Open the webbrowser
        html = self.Elasticgraph.show(figsize=figsize, title=title, filepath=filepath, showfig=showfig, notebook=notebook, overwrite=overwrite, show_side_panel=show_side_panel, show_top_panel=show_top_panel, dark_mode=dark_mode, color_background=color_background, save_button=save_button, logo=self.logo)
        # Create the plot
        if return_html:
            return html

    def tree(self,
             df: pd.DataFrame,
             hierarchy = [1, 2, 3, 4, 5, 6, 7, 8],
             margin = {"top": 20, "right": 80, "bottom": 20, "left": 60},
             font = {'size': 10},
             link_length: int = 180,
             unique_nodes: bool = False,
             edge_width_range = [1.0, 8.0],
             show_side_panel: bool = True,
             show_top_panel: bool = True,
             color_background=None,
             dark_mode: bool = True,
             title: str = 'Tree - D3blocks',
             filepath: str = 'tree.html',
             figsize = [960, 700],
             showfig: bool = True,
             overwrite: bool = True,
             notebook: bool = False,
             save_button: bool = True,
             return_html: bool = False,
             reset_properties: bool = True):
        """Tree block.

        A Tree chart is a visualization to hierarchically show the data.
        For demonstration purposes, the "energy" dataset can be used.
        The javascript code is forked from Mike Bostock, inspired by R-Shiny and then Pythonized.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:

                * 'source', 'target', 'weight'
        hierarchy : list
            Expand or substract the hierarchical structure. No information is lossed. The eight branches are shown by default.
            * [1, 2, 3, 4, 5, 6, 7, 8]
        margin : dict.
            margin, in pixels.
                * {"top": 40, "right": 10, "bottom": 10, "left": 10}
        font : dict.
            font properties.
                * {'size': 10}
        link_length : int, (default: 180)
            Horizontal distance between hierarchy levels, in pixels.
                * 180
        unique_nodes : bool, (default: False)
            How node labels are treated when the same name appears under different parents.
                * False: Allow the same label under different parents (path-based hierarchy).
                * True: Globally unique labels; link width from normalized edge weight.
        edge_width_range : list of float, (default: [1.0, 8.0])
            [min, max] stroke-width in pixels used when unique_nodes=True.
        show_side_panel : bool, (default: True)
            * True: Show the left control panels (Export / Save, Physics).
            * False: Hide the left control panels.
        show_top_panel : bool, (default: True)
            * True: Show the top panel (logo, search, theme).
            * False: Hide the top panel.
        color_background : list of str or None, (default: None)
            Background colors for the plot center, top bar, and side panels,
            one per theme: ``[dark_hex, light_hex]``.

                * None: Defaults ``["#222222", "#ffffff"]`` (dark / light theme).
                * ``['#1a1a2e', '#e8f0fe']``: Custom dark and light backgrounds.

            Switching theme (``dark_mode`` or the UI toggle) picks the matching
            color automatically. Text and chrome still follow the theme.
        dark_mode : bool, (default: True)
            * True: Start in dark theme.
            * False: Start in light theme.
        title : String, (default: None)
            Title of the figure.
                * 'Treemap'
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [1000, 600]
                * [None, None]: Use the screen resolution.
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Plot
        >>> d3.tree(df)
        >>> #

        Examples
        --------
        >>> # Load library
        >>> from d3blocks import D3Blocks
        >>>
        >>> # Initialize
        >>> d3 = D3Blocks(verbose='info', chart='tree', frame=False)
        >>>
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>>
        >>> # Set node properties
        >>> d3.set_node_properties(df)
        >>>
        >>> # Set specific properties
        >>> d3.node_properties.get('Bio-conversion')['size'] = 30
        >>> d3.node_properties.get('Bio-conversion')['color'] = '#000000'
        >>> d3.node_properties.get('Bio-conversion')['tooltip'] = 'Title: P Operations<br><img src="https://source.unsplash.com/collection/385548/150x100">'
        >>> d3.node_properties.get('Bio-conversion')['edge_color'] = '#00FFFF'
        >>> d3.node_properties.get('Bio-conversion')['edge_size'] = 5
        >>> d3.node_properties.get('Bio-conversion')['opacity'] = 0.4
        >>>
        >>> # Set properties for Losses
        >>> d3.node_properties.get('Losses')['color'] = '#FF0000'
        >>> d3.node_properties.get('Losses')['size'] = 15
        >>> d3.node_properties.get('Losses')['tooltip'] = ''
        >>>
        >>> # Set properties for Agriculture
        >>> d3.node_properties.get('Agriculture')['color'] = '#00FFFF'
        >>> d3.node_properties.get('Agriculture')['size'] = 5
        >>> d3.node_properties.get('Agriculture')['edge_color'] = '#89CFF0'
        >>> d3.node_properties.get('Agriculture')['edge_size'] = 3
        >>> d3.node_properties.get('Agriculture')['opacity'] = 0.7
        >>>
        >>> # Set edge properties
        >>> d3.set_edge_properties(df)
        >>>
        >>> # Show chart
        >>> d3.show(hierarchy=[1, 2, 3, 4, 5, 6, 7, 8], filepath=r'c://temp//tree.html')

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='tree', frame=True)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df)
        >>> print(d3.node_properties)
        >>> #
        >>> d3.set_edge_properties(df)
        >>> print(d3.edge_properties)
        >>> #
        >>> # Show the chart
        >>> d3.show()

        References
        ----------
        * https://d3js.org/d3-hierarchy/tree
        * https://d3blocks.github.io/d3blocks/pages/html/Tree.html

        """
        # Create unique dataframe, udpate weights
        df = utils.create_unique_dataframe(df, logger=logger)
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Tree', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, font=font, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, margin=margin, reset_properties=reset_properties, notebook=notebook, hierarchy=hierarchy, link_length=link_length, unique_nodes=unique_nodes, edge_width_range=edge_width_range, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, save_button=save_button, logger=logger)
        # Cleaning of data
        # Convert NumPy types to regular Python types for proper JSON serialization
        df = utils.pre_processing(df, labels=[str(x) for x in df.columns.values[:-1]], logger=logger)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'], labels=[str(x) for x in df.columns.values[:-1]])
        # Set edge properties
        self.set_edge_properties(df)
        # Create the plot
        html = self.show()
        if return_html:
            return html


    def radialgraph(self,
                     df: pd.DataFrame,
                     center: str = None,
                     ring_spacing: int = 70,
                     auto_ring_spacing: bool = True,
                     radial_strength: float = 0.8,
                     ripple_delay_ms: int = 900,
                     charge: int = -120,
                     expand_all_on_load: bool = False,
                     collision: float = 1.0,
                     link_distance: int = 40,
                     link_strength: float = None,
                     sticky: bool = True,
                     shape='circle',
                     color: str = 'cluster',
                     opacity: str = 'degree',
                     size='degree',
                     cmap: str = 'Set2',
                     scaler: str = 'zscore',
                     minmax=[6, 13],
                     edge_color: str = '#808080',
                     edge_opacity='weight',
                     edge_scaler: str = 'zscore',
                     edge_minmax=[0.5, 15],
                     min_weight: float = 1.0,
                     significance_test: str = None,
                     significance_alpha: float = 0.05,
                     significance_n_top: int = 100,
                     significance_n_random: int = 1000,
                     significance_seed: int = None,
                     show_side_panel: bool = True,
                     show_top_panel: bool = True,
                     show_bottom_panel: bool = True,
                     dark_mode: bool = True,
                     color_background=None,
                     font={'size': 10},
                     title: str = 'RadialGraph - D3blocks',
                     filepath: str = 'radialgraph.html',
                     figsize=[800, 800],
                     showfig: bool = True,
                     overwrite: bool = True,
                     notebook: bool = False,
                     save_button: bool = True,
                     return_html: bool = False,
                     reset_properties: bool = True):
        """RadialGraph block.

        Force-directed network arranged radially by hop-distance from a
        focal node (Obsidian-style local graph). Node and edge appearance
        are computed by delegating to d3graph so the same data+settings
        produce matching values; the two blocks only differ in layout.

        Client-side, a single Network Statistic selector (matching
        d3graph's vocabulary) drives node color and size together over the
        *currently filtered* edge set. Optional significance testing uses
        d3graph.network_significance() on the Python side.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source', 'target', 'weight'
        center : str, (default: None)
            Focal node name. None: highest-degree node is chosen automatically.
            A node name: concentric rings by hop-distance from that node.
        ring_spacing : int, (default: 70)
            Pixels between consecutive depth rings.
        auto_ring_spacing : bool, (default: True)
            Derive per-ring spacing from node counts on each ring.
        radial_strength : float, (default: 0.8)
            How rigidly nodes snap to their ring (0..1).
        ripple_delay_ms : int, (default: 900)
            Delay between hop-layers during ripple expand.
        charge : int, (default: -120)
            Node repulsion strength (matches d3graph's own `charge` param).
        collision : float, (default: 1.0)
            Node collision radius multiplier (matches d3graph's `collision`).
        link_distance : int, (default: 40)
            Target rest length for links.
        link_strength : float, (default: None)
            Link force strength; None lets d3 pick its own per-link default.
        sticky : bool, (default: True)
            Whether a dragged node stays pinned where dropped.
        shape : (str, dict), (default: 'circle')
            'circle' or 'square' for every node, or a dict/Series keyed by
            node name for a per-node mix.
        color : str, (default: 'cluster')
            Node color. 'cluster': Louvain community color (same as D3graph).
        opacity : str, (default: 'degree')
            Node opacity. 'degree': degree-centrality based (same as D3graph).
        size : str, (default: 'degree')
            Node size. 'degree': degree-centrality based (same as D3graph).
        cmap : str, (default: 'Set2')
        scaler : str, (default: 'zscore')
            Node size/opacity scaler: 'zscore', 'minmax', or None.
        minmax : list, (default: [8, 13])
            Node size range.
        edge_color : str, (default: '#808080')
        edge_opacity : (float, str), (default: 'weight')
            'weight': opacity scaled by edge weight (same as D3graph).
        edge_scaler : str, (default: 'zscore')
        edge_minmax : list, (default: [0.5, 15])
            Edge/link width range.
        min_weight : float, (default: 1.0)
            Edges are kept with weight > min_weight.
        significance_test : str, (default: None)
            None = skip. One of 'pagerank', 'hits_hub', 'hits_authority',
            'closeness', 'betweenness' to run d3graph.network_significance()
            and attach node_proba for the Significance radio option.
        significance_alpha : float, (default: 0.05)
        significance_n_top : int, (default: 100)
        significance_n_random : int, (default: 1000)
        significance_seed : int, (default: None)
        show_side_panel : bool, (default: True)
            Show left side panels (Export, Layout, Network Statistic, Edge panels).
        show_top_panel : bool, (default: True)
            Show the top bar (logo, search, flow/ripple, theme).
        show_bottom_panel : bool, (default: True)
            Show the bottom node-detail panel.
        dark_mode : bool, (default: True)
            Start in dark theme when True; light theme when False.
        color_background : list of str, str, or None, (default: None)
            Backgrounds for center / top / side panels as ``[dark_hex, light_hex]``.
            Named themes: ``'streamlit'``, ``'darkblue'``. None → ``['#222222', '#ffffff']``.
        font : dict.
            font properties.
                * {'size': 10}
        title : String, (default: None)
            Title of the figure.
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [800, 800]
        showfig : bool, (default: True)
        overwrite : bool, (default: True)
        notebook : bool
        save_button : bool, (default: True)
        return_html : bool, (default: False)
        reset_properties : bool, (default: True)

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks()
        >>> df = d3.import_example('energy')
        >>> d3.radialgraph(df)                       # focus = highest-degree
        >>> d3.radialgraph(df, center='Solar')        # explicit focus
        >>> d3.radialgraph(df, significance_test='pagerank')

        References
        ----------
        * https://d3js.org/d3-force
        * https://d3blocks.github.io/d3blocks/pages/html/RadialGraph.html

        """
        # Create unique dataframe, update weights
        df = utils.create_unique_dataframe(df, method='sum', logger=logger)
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('RadialGraph', logger)
        # Store properties
        self.config = self.chart.set_config(
            config=self.config, filepath=filepath, font=font, title=title,
            showfig=showfig, overwrite=overwrite, figsize=figsize,
            center=center, ring_spacing=ring_spacing,
            auto_ring_spacing=auto_ring_spacing,
            radial_strength=radial_strength, ripple_delay_ms=ripple_delay_ms,
            charge=charge, collision=collision, link_distance=link_distance,
            link_strength=link_strength, sticky=sticky, shape=shape,
            expand_all_on_load=expand_all_on_load,
            reset_properties=reset_properties, notebook=notebook,
            save_button=save_button, color=color, opacity=opacity, size=size,
            cmap=cmap, scaler=scaler, minmax=minmax, edge_color=edge_color,
            edge_opacity=edge_opacity, edge_scaler=edge_scaler,
            edge_minmax=edge_minmax, min_weight=min_weight,
            significance_test=significance_test,
            significance_alpha=significance_alpha,
            significance_n_top=significance_n_top,
            significance_n_random=significance_n_random,
            significance_seed=significance_seed,
            show_side_panel=show_side_panel,
            show_top_panel=show_top_panel,
            show_bottom_panel=show_bottom_panel,
            dark_mode=dark_mode,
            color_background=color_background,
            logger=logger,
        )
        # Cleaning of data
        df = utils.pre_processing(df, labels=[str(x) for x in df.columns.values[:-1]], logger=logger)

        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(
                df, center=center, shape=shape, color=color, opacity=opacity,
                size=size, cmap=cmap, scaler=scaler, minmax=minmax,
                significance_test=significance_test,
                significance_alpha=significance_alpha,
                significance_n_top=significance_n_top,
                significance_n_random=significance_n_random,
                significance_seed=significance_seed,
            )
        # Set edge properties
        self.set_edge_properties(df, edge_color=edge_color, edge_opacity=edge_opacity, edge_scaler=edge_scaler, edge_minmax=edge_minmax, min_weight=min_weight)

        # Create the plot
        html = self.show()

        # Return
        if return_html:
            return html

    def flowgraph(self,
                  df,
                  nodes=None,
                  groups: dict = None,
                  direction: str = None,
                  layout: str = 'dagre',
                  shape: str = 'process',
                  color: str = 'group',
                  cmap: str = 'Set2',
                  edge_color: str = '#8c8c8c',
                  nodesep: int = 40,
                  ranksep: int = 70,
                  edgesep: int = 20,
                  ranker: str = 'network-simplex',
                  curve: str = 'smooth',
                  animate: bool = False,
                  draggable: bool = True,
                  show_edge_labels: bool = True,
                  show_groups: bool = True,
                  steps: list = None,
                  font: dict = {'size': 13},
                  title: str = 'Flowgraph - D3blocks',
                  filepath: str = 'flowgraph.html',
                  figsize=[None, None],
                  showfig: bool = True,
                  overwrite: bool = True,
                  notebook: bool = False,
                  save_button: bool = True,
                  show_side_panel: bool = True,
                  show_top_panel: bool = True,
                  dark_mode=True,
                  color_background=None,
                  return_html: bool = False,
                  return_mermaid: bool = False,
                  reset_properties: bool = True,
                  legend=None):
        """Flowgraph block: process flows and architecture diagrams.

        Nodes are arranged in ranks along the flow direction with a layered
        layout, drawn as flowchart shapes and optionally nested in groups such as
        swimlanes, services or network boundaries. The input is either an edge
        list, a Mermaid flowchart or a Mermaid state diagram.

        Parameters
        ----------
        df : pd.DataFrame, str or path-like
            * DataFrame with the edges. Required columns: 'source', 'target'.
              Optional columns: 'label' (edge text), 'weight' (line width),
              'variant', 'style' ('solid', 'dashed', 'dotted'), 'color' and 'animation'.
              A 'source' or 'target' may name a group in `groups` (one with member
              nodes and no entry in `nodes`); the edge is then drawn to the group box.
            * str: a Mermaid flowchart, e.g. 'flowchart LR; A[Start] --> B{Valid?}',
              a Mermaid state diagram ('stateDiagram-v2'), or Markdown text
              containing a fenced Mermaid code block.
            * Path to a Markdown file (.md, .markdown) with a fenced Mermaid code block,
              so the same diagram renders on GitHub, or to a .mmd / .mermaid file.
              From Markdown, the first flowchart or state diagram block is used.

            Node shapes, edge labels, dotted/thick links, (nested) subgraphs and
            linkStyle colours are converted; `nodes`, `groups` and `direction` override
            what it defines. State diagrams: transitions with labels, '[*]' start/end
            (small circles), notes (shown in the state's tooltip), direction and
            classDef colours; laid out 'TB' by default. Statements that do not parse or
            have no equivalent (click, links to subgraphs, ...) raise a ValueError naming
            the line.
        nodes : pd.DataFrame or dict, (default: None)
            Per-node attributes keyed by node name (a 'name' column or the index):
                * 'label': display text; use '\\n' for line breaks.
                * 'shape': 'process', 'decision', 'terminal', 'io', 'subprocess',
                  'database', 'queue', 'document', 'external' or 'circle'.
                * 'group': group (swimlane / boundary) the node belongs to.
                * 'color': node colour; overrides `color`.
                * 'tooltip': extra text or HTML shown on hover below the label.
        groups : dict, (default: None)
            Group settings: {group: {'label': str, 'parent': str, 'color': hex}}.
            Use 'parent' to nest groups (e.g. a subnet inside a VPC). The short form
            {group: parent} is also accepted.
        direction : str, (default: None)
            Flow direction: 'LR', 'TB' (or 'TD'), 'RL' or 'BT'. None: the direction
            of the Mermaid header, otherwise 'LR'.
        layout : str, (default: 'dagre')
            * 'dagre': layered layout with smooth edges; small output (~0.5 MB).
            * 'elk': ELK layered layout with orthogonal edge routing and native
              nested groups; tidier for architecture diagrams, adds ~1.5 MB to the HTML.
        shape : str, (default: 'process')
            Default shape for nodes without one.
        color : str, (default: 'group')
            * 'group': colour nodes by group.
            * 'shape': colour nodes by shape.
            * '#RRGGBB': one colour for all nodes.
        cmap : str, (default: 'Set2')
            Colormap for group / shape colouring.
        edge_color : str, (default: '#8c8c8c')
            Default edge colour.
        nodesep : int, (default: 40)
            Pixels between nodes in the same rank.
        ranksep : int, (default: 70)
            Pixels between ranks.
        edgesep : int, (default: 20)
            Pixels between parallel edges.
        ranker : str, (default: 'network-simplex')
            dagre ranking algorithm: 'network-simplex', 'tight-tree' or 'longest-path'.
        curve : str, (default: 'smooth')
            Edge shape: 'smooth' (curved, or rounded corners with ELK) or 'straight'.
        animate : bool, (default: False)
            Animate pulses along the edges to show the direction of flow.
        draggable : bool, (default: True)
            Nodes can be dragged; connected edges and groups follow.
        show_edge_labels : bool, (default: True)
            Draw edge labels.
        show_groups : bool, (default: True)
            Draw groups as containers (and keep their members together).
        steps : list of dict, (default: None)
            Captioned walkthrough; "Walk through" in the top panel steps through it:
            [{'title': str, 'caption': str, 'highlight': {'nodes': [...], 'edges': [(source, target), ...]}}].
            Each step highlights its nodes and edges, dims the rest and zooms to them.
            None: the "Trace" button walks the flow uncaptioned.
        font : dict, (default: {'size': 13})
            Font properties.
        title : str, (default: 'Flowgraph - D3blocks')
            Title of the figure.
        filepath : str, (default: 'flowgraph.html')
            File path to save the output. None: return HTML only.
        figsize : list, (default: [None, None])
            [width, height] in pixels. None: full window.
        showfig : bool, (default: True)
            Open the chart in the browser.
        overwrite : bool, (default: True)
            Overwrite an existing file.
        notebook : bool, (default: False)
            Display inline in a Jupyter notebook, isolated in an iframe sized by
            `figsize` (default: full width x 650 px). The returned HTML is then
            that iframe.
        save_button : bool, (default: True)
            Show the SVG/PNG save buttons.
        show_side_panel : bool, (default: True)
            Show the left side panels (Export / Save, Layout, Legend).
        show_top_panel : bool, (default: True)
            Show the top bar (logo, search, fit, theme).
        dark_mode : bool or 'auto', (default: True)
            Initial theme; the theme button switches at runtime in every mode.
                * True: start in the dark theme.
                * False: start in the light theme.
                * 'auto': follow the operating system theme until the theme button is used.
        color_background : list of str, str, or None, (default: None)
            Backgrounds for center / top / side panels as ``[dark_hex, light_hex]``.
            Named themes: ``'streamlit'``, ``'darkblue'``. None → ``['#222222', '#ffffff']``.
        return_html : bool, (default: False)
            Return the HTML string.
        return_mermaid : bool, (default: False)
            Return Mermaid flowchart source instead of generating HTML. When True,
            the interactive chart is not written or opened; the return value is the
            Mermaid text (shapes, edge labels, subgraphs and node colours).
        reset_properties : bool, (default: True)
            Recompute node and edge properties from the input.
        legend : bool, list of dict or dict, (default: None)
            True: automatic legend, one entry per distinct edge colour + line style (labelled with the edge label or
            variant they share). It is skipped when all edges look the same. False/None: no legend.
            Legend of the edge styles. It is shown in the Legend panel of the HTML chart (hover an entry to
            highlight its edges) and, with return_mermaid=True, as a separate 'Legend' box in the Mermaid text.
                * list of dict: ``[{'label': 'Missing edge', 'color': '#000000', 'style': 'dashed'}, ...]``.
                  Keys: 'label' (required), 'color' (css colour), 'style' ('solid', 'dashed' or 'dotted'),
                  'width' (3 or more is drawn thick) and 'bidirectional' (bool).
                * dict: ``{'Extra edge': '#ff0000'}`` or ``{'Missing edge': {'color': '#000000', 'style': 'dashed'}}``.

        Returns
        -------
        d3.node_properties : DataFrame of dictionary
             Node properties; edit and call d3.show() to update.
        d3.edge_properties : DataFrame
             Edge properties; edit and call d3.show() to update.
        d3.config : dictionary
             Configuration. d3.config['groups'] holds the group settings (merged with
             Mermaid subgraphs); edit and call d3.show(). Labels, nesting and colours
             are resolved from it on every draw.
        str
             When return_mermaid is True: Mermaid flowchart source.
             When return_html is True: the HTML string.

        Examples
        --------
        >>> # Edge list with shapes and edge labels
        >>> import pandas as pd
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks(frame=False)
        >>> df = pd.DataFrame({'source': ['Start', 'Valid?', 'Valid?', 'Fix'],
        ...                    'target': ['Valid?', 'Done', 'Fix', 'Valid?'],
        ...                    'label': ['', 'yes', 'no', 'retry']})
        >>> nodes = {'Start': {'shape': 'terminal'}, 'Valid?': {'shape': 'decision'},
        ...          'Done': {'shape': 'terminal'}}
        >>> d3.flowgraph(df, nodes=nodes, direction='TB')
        >>> # Change a node and redraw
        >>> d3.node_properties['Fix']['color'] = '#e15759'
        >>> d3.show()
        >>>
        >>> # Mermaid diagram kept in a Markdown file (renders on GitHub too)
        >>> d3.flowgraph('docs/process.md')
        >>>
        >>> # Mermaid flowchart with a subgraph, laid out with ELK
        >>> d3.flowgraph('''
        ... flowchart LR
        ...   subgraph api [API]
        ...     gw[Gateway] --> svc[Orders]
        ...   end
        ...   svc --> db[(Postgres)]
        ...   svc -.->|events| q[[Worker]]
        ... ''', layout='elk')
        >>>
        >>> # Export the current graph as Mermaid (no HTML)
        >>> mermaid = d3.flowgraph(df, nodes=nodes, direction='TB', return_mermaid=True)
        >>> print(mermaid)
        >>>
        >>> # Mermaid with a legend of the edge styles
        >>> legend = [{'label': 'Correct edge', 'color': '#000000'},
        ...           {'label': 'Missing edge', 'color': '#000000', 'style': 'dashed'}]
        >>> mermaid = d3.flowgraph(df, nodes=nodes, return_mermaid=True, legend=legend)

        References
        ----------
        * dagre: https://github.com/dagrejs/dagre
        * ELK: https://eclipse.dev/elk/
        * https://d3blocks.github.io/d3blocks/pages/html/Flowgraph.html

        """
        if return_html and return_mermaid:
            logger.warning('Can not return both html and mermaid graph. return_html will be used.')
            return_html = True
            return_mermaid=False
            
        # Mermaid input (text, Markdown or file): convert to edges, nodes, groups and direction.
        if Flowgraph.is_mermaid_source(df):
            df, m_nodes, m_groups, m_direction = Flowgraph.from_mermaid(df, logger=logger)
            nodes = Flowgraph.merge_node_attributes(m_nodes, nodes)
            groups = Flowgraph.merge_group_attributes(m_groups, groups)
            direction = direction or m_direction
        direction = direction or 'LR'
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Flowgraph', logger)
        # Store properties
        self.config = self.chart.set_config(
            config=self.config, font=font, title=title, filepath=filepath, figsize=figsize,
            showfig=showfig, overwrite=overwrite, notebook=notebook, direction=direction,
            layout=layout, nodesep=nodesep, ranksep=ranksep, edgesep=edgesep, ranker=ranker,
            curve=curve, animate=animate, draggable=draggable,
            show_edge_labels=show_edge_labels, show_groups=show_groups, groups=groups, cmap=cmap, steps=steps,
            color_background=color_background, dark_mode=dark_mode, save_button=save_button,
            show_side_panel=show_side_panel, show_top_panel=show_top_panel,
            reset_properties=reset_properties, legend=legend, logger=logger,
        )
        # Set default node properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, nodes=nodes, shape=shape, color=color, cmap=cmap, groups=groups, logger=logger)
        # Set edge properties
        self.set_edge_properties(df, edge_color=edge_color, logger=logger)

        # Create the plot
        html = self.show()

        # Return mermaid
        if return_mermaid:
            return Flowgraph.to_mermaid(self.node_properties, self.edge_properties, config=self.config, logger=logger)
        elif return_html:
            return html

    def architecture(self,
                     df,
                     nodes=None,
                     groups=None,
                     positions=None,
                     columns: int = None,
                     direction: str = 'LR',
                     icon_size: int = 56,
                     snap: bool = True,
                     show_edge_labels: bool = True,
                     show_groups: bool = True,
                     show_title: bool = True,
                     show_legend: bool = True,
                     legend: dict = None,
                     animate: bool = True,
                     font: dict = {'size': 13},
                     title: str = 'Architecture - D3blocks',
                     subtitle: str = None,
                     filepath: str = 'architecture.html',
                     figsize=[None, None],
                     showfig: bool = True,
                     overwrite: bool = True,
                     notebook: bool = False,
                     save_button: bool = True,
                     show_side_panel: bool = True,
                     show_top_panel: bool = True,
                     dark_mode=True,
                     color_background=None,
                     return_html: bool = False,
                     reset_properties: bool = True):
        """Architecture block: system and cloud architecture diagrams.

        Components are service icons with a name and technology, placed in typed boundaries (cloud, region, VPC,
        subnet, ...) and connected by right-angled connectors with protocols and numbered steps. The first layout is
        automatic. Nodes and boundaries (by their header) can be dragged, and the positions can be saved and reused.

        Parameters
        ----------
        df : pd.DataFrame
            Connections, one per row.
                * 'source', 'target': (required) names of nodes or groups.
                * 'label': what is exchanged.
                * 'protocol': shown below the label, such as 'HTTPS/443'.
                * 'step': number of the step in the request flow.
                * 'kind': 'sync', 'async', 'data', 'security', 'operations' or 'relation'; sets the line style and
                  legend. Default: 'relation' when an end is a box or an 'area', otherwise 'sync'.
                * 'color': overrides the colour of the kind.
                * 'bidirectional': True for an arrow head on both ends.
        nodes : dict or pd.DataFrame, (default: None)
            Attributes per node, as {name: {...}} or a DataFrame with the column 'name'.
                * 'label': text below the icon (default: the name).
                * 'tech': technology, shown below the label.
                * 'icon': name of a bundled icon or the path of an image file (svg, png, jpg, webp, gif), which is
                  embedded in the HTML. Bundled: see d3blocks.architecture.icons.ICONS. With the diagrams package
                  installed also a vendor icon, such as 'aws.compute.EC2'.
                * 'shape': 'icon' (default), or 'box' for text in a coloured box without an icon.
                * 'group': boundary that contains the node.
                * 'color': colour of the icon tile or box. A box takes the colour of its 'area' by default.
                * 'tooltip': replaces the default tooltip.
                * 'row', 'col': cell in a grid; used when every node has both. With 'columns' (see below) they count
                  within the boundary, and are used when everything in that boundary has both.
                * 'span', 'order': see 'columns'.
        groups : dict or pd.DataFrame, (default: None)
            Boundaries, as {name: {...}}.
                * 'label': text in the header (default: the name).
                * 'type': 'cloud', 'region', 'zone', 'vpc', 'public_subnet', 'private_subnet' (or 'subnet'), 'cluster',
                  'security', 'onprem', 'dmz', 'vlan', 'rack', 'area' (tinted, with only a title) or 'system' (default).
                * 'parent': boundary that contains this one.
                * 'color': overrides the colour of the type.
                * 'fill': strength of the background colour, 0 to 1.
                * 'columns': arrange the contents in this many columns.
                * 'row', 'col', 'span', 'order': place of the boundary itself, as for nodes.
        positions : dict or str, (default: None)
            Centre of the icons as {name: [x, y]}, or the JSON file saved with the Positions button.
        columns : int, (default: None)
            Arrange the diagram in this many columns, for enterprise and capability maps. Boundaries have their own
            'columns' and stretch to line up. One without 'columns' is laid out automatically when its contents are
            connected, and stacked otherwise. 'span' lets a node or boundary cover several columns, and 'order'
            (a number) sets the sequence; by default nodes come before boundaries.
        direction : str, (default: 'LR')
            Main direction of the automatic layout: 'LR', 'TB', 'RL' or 'BT'.
        icon_size : int, (default: 56)
            Size of the icons in pixels.
        snap : bool, (default: True)
            Snap dragged nodes to a grid.
        show_edge_labels : bool, (default: True)
            Show the label and protocol of the connections. Step numbers are always shown.
        show_groups : bool, (default: True)
            Show the boundaries.
        show_title : bool, (default: True)
            Show the title and subtitle above the diagram.
        show_legend : bool, (default: True)
            Show the legend of connection kinds below the diagram.
        legend : dict, (default: None)
            Your own legend texts per kind, such as {'relation': 'Drives', 'data': 'Informs'}.
        animate : bool, (default: True)
            Move packets along the connections. Off when the operating system asks for reduced motion.
            Numbered steps can always be played with the 'Play flow' button in the top bar.
        font : dict, (default: {'size': 13})
            Font size of the labels.
        title : str, (default: 'Architecture - D3blocks')
            Title of the page and diagram.
        subtitle : str, (default: None)
            Second line, for example the environment, version and date.
        filepath : str, (default: 'architecture.html')
            File path to save the output. None: do not write a file.
        figsize : list, (default: [None, None])
            Width and height in pixels. None: full window.
        showfig : bool, (default: True)
            Open the chart in the browser.
        overwrite : bool, (default: True)
            Overwrite an existing file.
        notebook : bool, (default: False)
            Show the chart in a notebook.
        save_button : bool, (default: True)
            Show the SVG and PNG buttons.
        show_side_panel : bool, (default: True)
            Show the left side panels (Export / Save, Layout, Display).
        show_top_panel : bool, (default: True)
            Show the top bar (logo, search, fit, theme).
        dark_mode : bool or 'auto', (default: True)
            Initial theme; the theme button switches at runtime in every mode.
                * True: start in the dark theme.
                * False: start in the light theme.
                * 'auto': follow the operating system theme until the theme button is used.
        color_background : list of str, str, or None, (default: None)
            Backgrounds of the page and panels as ``[dark_hex, light_hex]``, or a named theme.
        return_html : bool, (default: False)
            Return the HTML.
        reset_properties : bool, (default: True)
            Reset the node properties at each run.

        Returns
        -------
        d3.node_properties: dict or DataFrame
            Editable node attributes.
        d3.edge_properties: DataFrame
            Editable connections.
        d3.config: dict
            Configuration, including the groups and positions.

        Examples
        --------
        >>> import pandas as pd
        >>> from d3blocks import D3Blocks
        >>>
        >>> df = pd.DataFrame({
        >>>     'source': ['web', 'api', 'api'],
        >>>     'target': ['api', 'db', 'bus'],
        >>>     'label': ['Place order', 'Store order', 'OrderPlaced'],
        >>>     'protocol': ['HTTPS/443', 'TCP/5432', ''],
        >>>     'kind': ['sync', 'data', 'async'],
        >>> })
        >>> nodes = {
        >>>     'web': {'label': 'Web shop', 'tech': 'React', 'icon': 'browser'},
        >>>     'api': {'label': 'Orders API', 'tech': 'FastAPI', 'icon': 'container', 'group': 'private'},
        >>>     'db': {'label': 'Orders', 'tech': 'PostgreSQL 17', 'icon': 'database', 'group': 'private'},
        >>>     'bus': {'label': 'Event bus', 'icon': 'eventbus', 'group': 'cloud'},
        >>> }
        >>> groups = {
        >>>     'cloud': {'label': 'Production account', 'type': 'cloud'},
        >>>     'private': {'label': 'Private subnet', 'type': 'private_subnet', 'parent': 'cloud'},
        >>> }
        >>> d3 = D3Blocks(frame=False)
        >>> d3.architecture(df, nodes=nodes, groups=groups, title='Order service')
        >>>
        >>> # Reuse positions that were saved in the browser
        >>> d3.architecture(df, nodes=nodes, groups=groups, positions='Order_service_positions.json')

        References
        ----------
        * https://d3blocks.github.io/d3blocks/pages/html/Architecture.html
        * https://raw.githack.com/d3blocks/d3blocks/main/docs/figs/architecture/architecture.html

        """
        self._clean(clean_config=reset_properties, logger=logger)
        self.chart = set_chart_func('Architecture', logger)
        self.config = self.chart.set_config(
            config=self.config, font=font, title=title, subtitle=subtitle, filepath=filepath, figsize=figsize,
            showfig=showfig, overwrite=overwrite, notebook=notebook, groups=groups, positions=positions,
            columns=columns, direction=direction, icon_size=icon_size, snap=snap, show_edge_labels=show_edge_labels,
            show_groups=show_groups, show_title=show_title, show_legend=show_legend, legend=legend, animate=animate,
            color_background=color_background, dark_mode=dark_mode, save_button=save_button,
            show_side_panel=show_side_panel, show_top_panel=show_top_panel,
            reset_properties=reset_properties, logger=logger,
        )
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, nodes=nodes, groups=groups, logger=logger)
        self.set_edge_properties(df, logger=logger)
        html = self.show()
        if return_html:
            return html

    def sequence(
        self,
        df,
        participants=None,
        groups: list = None,
        steps: list = None,
        message_spacing: int = 44,
        wrap: int = 28,
        cmap: str = "Set2",
        font: dict = {"size": 13},
        title: str = "Sequence - D3blocks",
        filepath: str = "sequence.html",
        figsize=[None, None],
        showfig: bool = True,
        overwrite: bool = True,
        notebook: bool = False,
        save_button: bool = True,
        show_side_panel: bool = True,
        show_top_panel: bool = True,
        dark_mode=True,
        color_background=None,
        return_html: bool = False,
        reset_properties: bool = True,
    ):
        """Sequence block: request/response flows between participants.

        Participants are columns with lifelines and messages are rows in time order:
        calls are solid with a filled arrowhead, replies dashed with an open arrowhead.
        Regions highlight a run of messages. The input is a Mermaid sequenceDiagram or
        a DataFrame of messages.

        Parameters
        ----------
        df : pd.DataFrame, str or path-like
            * DataFrame with one row per message, in time order. Required columns:
              'source', 'target'. Optional columns: 'label', 'style' ('sync' or
              'reply') and 'variant' ('default', 'emphasis', 'security', 'async',
              'error'; sets the colour and width as in flowgraph).
            * str: a Mermaid sequenceDiagram, or Markdown text with a fenced mermaid block.
            * Path to a Markdown file (.md, .markdown) or a .mmd / .mermaid file. From
              Markdown, the first sequenceDiagram block is used.

            Supported Mermaid: 'participant A', 'participant A as Label', 'actor A',
            'A->>B: text' (call), 'A-->>B: text' (reply), 'rect rgb(...)' ... 'end'
            (a region) and '%%' comments. Other statements raise a ValueError naming the line.
        participants : pd.DataFrame or dict, (default: None)
            Per-participant attributes keyed by participant id (a 'name' column or the index):
                * 'label': display text; use '\\n' for line breaks.
                * 'kind': 'participant' or 'actor' (drawn with a stick figure).
                * 'color': participant colour; overrides `cmap`.
                * 'tooltip': text shown on hover.

            Participants that are not listed are created in order of first appearance.
        groups : list of dict, (default: None)
            Highlighted regions: [{'label': str, 'from': i, 'to': j, 'color': hex}],
            where i and j are message indexes (0-based, inclusive). Mermaid 'rect' blocks
            fill this list; a list passed here replaces them.
        steps : list of dict, (default: None)
            Captioned walkthrough; "Walk through" in the top panel steps through it:
            [{'title': str, 'caption': str, 'highlight': {'messages': [i, ...], 'participants': [...]}}].
            None: one step per message, captioned with the message label. []: no walkthrough.
        message_spacing : int, (default: 44)
            Minimum pixels per message row; long labels make a row taller.
        wrap : int, (default: 28)
            Wrap message labels at this many characters.
        cmap : str, (default: 'Set2')
            Colormap for participant colours.
        font : dict, (default: {'size': 13})
            Font properties.
        title : str, (default: 'Sequence - D3blocks')
            Title of the figure.
        filepath : str, (default: 'sequence.html')
            File path to save the output. None: return HTML only.
        figsize : list, (default: [None, None])
            [width, height] in pixels. None: full window.
        showfig : bool, (default: True)
            Open the chart in the browser.
        overwrite : bool, (default: True)
            Overwrite an existing file.
        notebook : bool, (default: False)
            Display inline in a Jupyter notebook, isolated in an iframe sized by
            `figsize` (default: full width x 650 px).
        save_button : bool, (default: True)
            Show the SVG/PNG save buttons.
        show_side_panel : bool, (default: True)
            Show the left side panels (Export / Save, Layout, Legend).
        show_top_panel : bool, (default: True)
            Show the top bar (logo, search, walk through, fit, theme).
        dark_mode : bool or 'auto', (default: True)
            Initial theme; the theme button switches at runtime in every mode.
                * True: start in the dark theme.
                * False: start in the light theme.
                * 'auto': follow the operating system theme until the theme button is used.
        color_background : list of str, str, or None, (default: None)
            Backgrounds for center / top / side panels as ``[dark_hex, light_hex]``.
            Named themes: ``'streamlit'``, ``'darkblue'``. None → ``['#222222', '#ffffff']``.
        return_html : bool, (default: False)
            Return the HTML string.
        reset_properties : bool, (default: True)
            Recompute participant and message properties from the input.

        Returns
        -------
        d3.node_properties : DataFrame of dictionary
             Participant properties; edit and call d3.show() to update.
        d3.edge_properties : DataFrame
             Message properties; edit and call d3.show() to update.
        d3.config : dictionary
             Configuration, including 'groups' and 'steps'.

        Examples
        --------
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks(frame=False)
        >>> d3.sequence('''
        ... sequenceDiagram
        ...     actor User
        ...     participant API
        ...     participant DB as Database
        ...     rect rgb(220, 252, 231)
        ...         User->>API: GET /orders
        ...         API->>DB: SELECT orders
        ...         DB-->>API: rows
        ...     end
        ...     API-->>User: 200 JSON
        ... ''')
        >>>
        >>> # DataFrame input with a captioned walkthrough
        >>> import pandas as pd
        >>> df = pd.DataFrame({'source': ['app', 'auth', 'app'], 'target': ['auth', 'app', 'api'],
        ...                    'label': ['login', 'token', 'call with token'], 'style': ['sync', 'reply', 'sync']})
        >>> steps = [{'title': 'Sign in', 'caption': 'The app gets a token.', 'highlight': {'messages': [0, 1]}},
        ...          {'title': 'Call', 'caption': 'The token authorizes the call.', 'highlight': {'messages': [2]}}]
        >>> d3.sequence(df, steps=steps)

        References
        ----------
        * https://raw.githack.com/d3blocks/d3blocks/main/docs/figs/sequence/sequence.html

        """
        # Mermaid input (text, Markdown or file): convert to messages, participants and regions.
        if Sequence.is_mermaid_source(df):
            df, m_participants, m_groups = Sequence.from_mermaid(df, logger=logger)
            participants = Sequence.merge_node_attributes(m_participants, participants)
            groups = m_groups if groups is None else groups
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func("Sequence", logger)
        # Store properties
        self.config = self.chart.set_config(
            config=self.config,
            font=font,
            title=title,
            filepath=filepath,
            figsize=figsize,
            showfig=showfig,
            overwrite=overwrite,
            notebook=notebook,
            message_spacing=message_spacing,
            wrap=wrap,
            cmap=cmap,
            groups=groups,
            steps=steps,
            color_background=color_background,
            dark_mode=dark_mode,
            save_button=save_button,
            show_side_panel=show_side_panel,
            show_top_panel=show_top_panel,
            reset_properties=reset_properties,
            logger=logger,
        )
        # Set default participant properties
        if self.config["reset_properties"] or (not hasattr(self, "node_properties")):
            self.set_node_properties(
                df, participants=participants, cmap=cmap, logger=logger
            )
        # Set message properties
        self.set_edge_properties(df, logger=logger)

        # Create the plot
        html = self.show()

        # Return
        if return_html:
            return html

    def erd(
        self,
        df,
        entities=None,
        steps: list = None,
        direction: str = None,
        show_columns: str = "all",
        show_types: bool = True,
        nodesep: int = 50,
        ranksep: int = 90,
        font: dict = {"size": 12},
        title: str = "ERD - D3blocks",
        filepath: str = "erd.html",
        figsize=[None, None],
        showfig: bool = True,
        overwrite: bool = True,
        notebook: bool = False,
        save_button: bool = True,
        show_side_panel: bool = True,
        show_top_panel: bool = True,
        dark_mode=True,
        color_background=None,
        return_html: bool = False,
        reset_properties: bool = True,
    ):
        """ERD block: entity-relationship diagrams of database schemas.

        Entities are table boxes with one row per column (name, type and PK/FK/UK
        badges); relationships carry crow's-foot cardinality markers and are dashed
        when non-identifying. Laid out with dagre. The input is a Mermaid erDiagram or
        a DataFrame of relationships.

        Parameters
        ----------
        df : pd.DataFrame, str or path-like
            * DataFrame with the relationships. Required columns: 'source', 'target'.
              Optional columns: 'source_card' and 'target_card' ('one', 'zero_or_one',
              'one_or_more' or 'zero_or_more'; missing: no marker), 'label' and
              'identifying' (bool; default True).
            * str: a Mermaid erDiagram, or Markdown text with a fenced mermaid block.
            * Path to a Markdown file (.md, .markdown) or a .mmd / .mermaid file. From
              Markdown, the first erDiagram block is used.

            Supported Mermaid: relationships 'A ||--o{ B : label' with all four markers
            per end, '--' (identifying) and '..' (non-identifying), entity blocks
            'A { type name PK "comment" }' with PK/FK/UK and comma lists, a top-level
            'direction' and '%%' comments. Other statements raise a ValueError naming
            the line.
        entities : pd.DataFrame or dict, (default: None)
            Per-entity attributes keyed by entity name (a 'name' column or the index):
                * 'label': display text.
                * 'color': header and border colour.
                * 'tooltip': text shown on hover.
                * 'columns': [{'name', 'type', 'key', 'comment'}], where 'key' is '',
                  'PK', 'FK', 'UK' or a comma list such as 'PK,FK'.

            Entities that only occur in `df` are drawn without columns.
        steps : list of dict, (default: None)
            Captioned walkthrough; "Walk through" in the top panel steps through it:
            [{'title': str, 'caption': str, 'highlight': {'nodes': [...], 'edges': [(a, b), ...]}}].
            'nodes' are entities, 'edges' are relationships (in either order). Each step
            highlights them, dims the rest and zooms to them. None: no walkthrough.
        direction : str, (default: None)
            Layout direction: 'LR', 'TB' (or 'TD'), 'RL' or 'BT'. None: the Mermaid
            'direction' statement if there is one, otherwise 'LR'.
        show_columns : str, (default: 'all')
            Columns shown in the table boxes; the top panel switches this at runtime.
                * 'all': every column.
                * 'keys': PK/FK/UK columns only.
                * 'none': table names only.
        show_types : bool, (default: True)
            Show the column types.
        nodesep : int, (default: 50)
            Pixels between entities in the same rank.
        ranksep : int, (default: 90)
            Pixels between ranks.
        font : dict, (default: {'size': 12})
            Font properties.
        title : str, (default: 'ERD - D3blocks')
            Title of the figure.
        filepath : str, (default: 'erd.html')
            File path to save the output. None: return HTML only.
        figsize : list, (default: [None, None])
            [width, height] in pixels. None: full window.
        showfig : bool, (default: True)
            Open the chart in the browser.
        overwrite : bool, (default: True)
            Overwrite an existing file.
        notebook : bool, (default: False)
            Display inline in a Jupyter notebook, isolated in an iframe sized by
            `figsize` (default: full width x 650 px).
        save_button : bool, (default: True)
            Show the SVG/PNG save buttons.
        show_side_panel : bool, (default: True)
            Show the left side panels (Export / Save, Layout, Legend).
        show_top_panel : bool, (default: True)
            Show the top bar (logo, search, columns, walk through, fit, theme).
        dark_mode : bool or 'auto', (default: True)
            Initial theme; the theme button switches at runtime in every mode.
                * True: start in the dark theme.
                * False: start in the light theme.
                * 'auto': follow the operating system theme until the theme button is used.
        color_background : list of str, str, or None, (default: None)
            Backgrounds for center / top / side panels as ``[dark_hex, light_hex]``.
            Named themes: ``'streamlit'``, ``'darkblue'``. None → ``['#222222', '#ffffff']``.
        return_html : bool, (default: False)
            Return the HTML string.
        reset_properties : bool, (default: True)
            Recompute entity and relationship properties from the input.

        Returns
        -------
        d3.node_properties : DataFrame of dictionary
             Entity properties; edit and call d3.show() to update.
        d3.edge_properties : DataFrame
             Relationship properties; edit and call d3.show() to update.
        d3.config : dictionary
             Configuration, including 'steps' and 'show_columns'.

        Examples
        --------
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks(frame=False)
        >>> d3.erd('''
        ... erDiagram
        ...     customers ||--o{ orders : places
        ...     orders ||--|{ order_lines : contains
        ...     customers {
        ...         uuid id PK
        ...         text email UK
        ...     }
        ...     orders {
        ...         uuid id PK
        ...         uuid customer_id FK "who ordered"
        ...     }
        ... ''', show_columns='keys')

        References
        ----------
        * dagre: https://github.com/dagrejs/dagre
        * https://raw.githack.com/d3blocks/d3blocks/main/docs/figs/erd/erd.html

        """
        # Mermaid input (text, Markdown or file): convert to relationships and entities.
        if Erd.is_mermaid_source(df):
            df, m_entities, m_direction = Erd.from_mermaid(df, logger=logger)
            entities = Erd.merge_node_attributes(m_entities, entities)
            direction = direction or m_direction
        direction = direction or "LR"
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func("Erd", logger)
        # Store properties
        self.config = self.chart.set_config(
            config=self.config,
            font=font,
            title=title,
            filepath=filepath,
            figsize=figsize,
            showfig=showfig,
            overwrite=overwrite,
            notebook=notebook,
            direction=direction,
            show_columns=show_columns,
            show_types=show_types,
            nodesep=nodesep,
            ranksep=ranksep,
            steps=steps,
            color_background=color_background,
            dark_mode=dark_mode,
            save_button=save_button,
            show_side_panel=show_side_panel,
            show_top_panel=show_top_panel,
            reset_properties=reset_properties,
            logger=logger,
        )
        # Set default entity properties
        if self.config["reset_properties"] or (not hasattr(self, "node_properties")):
            self.set_node_properties(df, entities=entities, logger=logger)
        # Set relationship properties
        self.set_edge_properties(df, logger=logger)

        # Create the plot
        html = self.show()

        # Return
        if return_html:
            return html

    def treemap(self,
                df: pd.DataFrame,
                margin = {"top": 40, "right": 10, "bottom": 10, "left": 10},
                border = {'type': 'solid', 'color': '#FFFFFF', 'width': 0},
                font = {'size': 10, 'type': 'sans-serif', 'position': 'absolute'},
                value: str = 'size',
                show_side_panel: bool = True,
                show_top_panel: bool = True,
                color_background = None,
                dark_mode: bool = True,
                title: str = 'Treemap - D3blocks',
                filepath: str = 'treemap.html',
                figsize = [1000, 600],
                showfig: bool = True,
                overwrite: bool = True,
                notebook: bool = False,
                save_button: bool = True,
                return_html: bool = False,
                reset_properties: bool = True):
        """Treemap block.

        A Treemap chart is a visualization to hierarchically show the data as a set of nested rectangles.
        For demonstration purposes, the "energy" and "stormofswords" dataset can be used.
        The javascript code is forked from Mike Bostock and then Pythonized.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source', 'target', 'weight'
                * 'level0', 'level1', 'level2', 'weight'
        margin : dict.
            margin, in pixels.
                * {"top": 40, "right": 10, "bottom": 10, "left": 10}
        border : dict.
            border properties.
                * {'type': 'solid', 'color': '#FFFFFF', 'width': 0}
        font : dict.
            font properties.
                * {'size': 10, 'type':'sans-serif', 'position': 'absolute'}
        value : str, (default: 'size')
            Default treemap value mode for cell sizing.
                * 'size': Use edge weight / size.
                * 'count': Treat each leaf equally.
        show_side_panel : bool, (default: True)
            * True: Show the left side panels (Export / Save, Physics).
            * False: Hide left side panels.
        show_top_panel : bool, (default: True)
            * True: Show the top bar (logo, Size/Count radios, theme).
            * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults (#222222 dark, #ffffff light)
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
            * True: Start in dark theme.
            * False: Start in light theme.
        title : String, (default: None)
            Title of the figure.
                * 'Treemap'
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [1000, 600]
                * [None, None]: Use the screen resolution.
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        d3.node_properties: DataFrame of dictionary
             Contains properties of the unique input label/nodes/samples.

        d3.edge_properties: DataFrame of dictionary
             Contains properties of the unique input edges/links.

        d3.config: dictionary
             Contains configuration properties.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('energy')
        >>> df = d3.import_example('animals')
        >>> #
        >>> # Plot
        >>> d3.treemap(df)
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Treemap', frame=True)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df)
        >>> print(d3.node_properties)
        >>> #
        >>> d3.set_edge_properties(df)
        >>> print(d3.edge_properties)
        >>> #
        >>> # Show the chart
        >>> d3.show()

        Examples
        --------
        >>> # Add tooltip
        >>> #
        >>> # Intialize Treemap
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks(chart='treemap', frame=False)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Set node properties
        >>> d3.set_node_properties(df)
        >>> #
        >>> # Set tooltip for specific nodes
        >>> d3.node_properties['Bio-conversion']['tooltip'] = 'Title: Bio conversion Operations'
        >>> d3.node_properties.get('Losses')['tooltip'] = 'losses tooltip'
        >>> #
        >>> # Set edge properties
        >>> d3.set_edge_properties(df)
        >>> #
        >>> # Show chart
        >>> d3.show(filepath=r'c://temp//treemap.html')

        References
        ----------
        * Mike Bostock; http://bl.ocks.org/mbostock/4063582
        * https://d3blocks.github.io/d3blocks/pages/html/Treemap.html

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Treemap', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, border=border, font=font, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, margin=margin, reset_properties=reset_properties, notebook=notebook, value=value, show_side_panel=show_side_panel, show_top_panel=show_top_panel, color_background=color_background, dark_mode=dark_mode, save_button=save_button, logger=logger)
        # Cleaning of data
        # Convert NumPy types to regular Python types for proper JSON serialization
        df = utils.pre_processing(df, labels=[str(x) for x in df.columns.values[:-1]], logger=logger)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'], labels=[str(x) for x in df.columns.values[:-1]])
        # Set edge properties
        self.set_edge_properties(df)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def circlepacking(self,
                      df,
                      size: str ='sum',
                      zoom: str = 'click',
                      speed: int = 750,
                      border = {'color': '#FFFFFF', 'width': 1.5, 'fill': '#FFFFFF', "padding": 5},
                      font: dict = {'size': 20, 'color': '#000000', 'type': 'Source Serif Pro', 'outlinecolor': '#FFFFFF'},
                      title: str = 'Circlepacking - D3blocks',
                      filepath: str = 'Circlepacking.html',
                      figsize = [900, 1920],
                      showfig: bool = True,
                      overwrite: bool = True,
                      notebook: bool = False,
                      save_button: bool = True,
                      show_side_panel: bool = True,
                      show_top_panel: bool = True,
                      dark_mode: bool = True,
                      color_background=None,
                      return_html: bool = False,
                      reset_properties: bool = True,
                      ):
        """Circlepacking block.

        The Circlepacking chart is a visualization to hierarchically show the data as a set of nested circles.
        For demonstration purposes, the "energy" and "stormofswords" dataset can be used.
        The javascript code is forked from Mike Bostock and then Pythonized.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns:
                * 'source', 'target', 'weight'
                * 'level0', 'level1', 'level2', 'weight'
        size : str (default: "sum")
            Size of the nodes can automatically be set in with:
                * 'sum' : This is the sum of the weights for the edges
                * 'constant' : All nodes are set to 1
        speed : int (default: 750)
            Speed in ms to zoom in/out
        zoom : str (default: "click")
            Zooming method.
                * 'click'
                * 'mouseover'
        border : dict.
            border properties.
                * {'color': '#FFFFFF', 'width': 1.5, 'fill': '#FFFFFF', "padding": 2}
                * border color: color for the circles
                * width: width for the circles
                * fill: fill color for the circles
                * padding: size of the circles
        font : dict.
            font properties.
                * {'size': 20, 'type':'sans-serif'}
        title : String, (default: None)
            Title of the figure.
                * 'Circlepacking'
        filepath : String, (Default: user temp directory)
                * File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        figsize : tuple
            Size of the figure in the browser, [width, height].
                * [1000, 1200]
                * [None, None]: Use the screen resolution.
        showfig : bool, (default: True)
                * True: Open browser-window.
                * False: Do not open browser-window.
        overwrite : bool, (default: True)
                * True: Overwrite the html in the destination directory.
                * False: Do not overwrite destination file but show warning instead.
        notebook : bool
                * True: Use IPython to show chart in notebook.
                * False: Do not use IPython.
        save_button : bool, (default: True)
                * True: Save button is shown in the HTML to save the image in svg.
                * False: No save button is shown in the HTML.
        show_side_panel : bool, (default: True)
                * True: Show left side panels (Export / Save, Display).
                * False: Hide side panels.
        show_top_panel : bool, (default: True)
                * True: Show top bar (logo, search, reset, theme toggle).
                * False: Hide top bar.
        dark_mode : bool, (default: True)
                * True: Dark theme by default.
                * False: Light theme by default.
        color_background : list or str, optional
                Background for page, top panel, and side panels.
                ``[dark_hex, light_hex]``, or a named preset (e.g. ``'streamlit'``).
                None uses theme defaults.
        return_html : bool, (default: False)
                * True: Return html
                * False: Nothing is returned
        reset_properties : bool, (default: True)
                * True: Reset the node_properties at each run.
                * False: Use the d3.node_properties()

        Returns
        -------
        str or None
            HTML string when ``return_html=True``, otherwise ``None``.
            Also populates ``d3.node_properties``, ``d3.edge_properties``, ``d3.config``.

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example data
        >>> df = d3.import_example('animals')
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Plot
        >>> d3.circlepacking(df)
        >>> #

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks(chart='Circlepacking', frame=True)
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Node properties
        >>> d3.set_node_properties(df)
        >>> print(d3.node_properties)
        >>> #
        >>> d3.set_edge_properties(df)
        >>> print(d3.edge_properties)
        >>> #
        >>> # Show the chart
        >>> d3.show()

        Examples
        --------
        >>> # Load d3blocks
        >>> from d3blocks import D3Blocks
        >>> #
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Import example
        >>> df = d3.import_example('energy')
        >>> #
        >>> html = d3.circlepacking(df,
        >>>                         speed=1500,
        >>>                         zoom='mouseover',
        >>>                         filepath='c://temp//circlepacking.html',
        >>>                         border={'color': '#FFFFFF', 'width': 1.5, 'fill': '#FFFFFF', "padding": 2},
        >>>                         overwrite=True,
        >>>                         )
        >>> #
        >>> # Show the chart
        >>> d3.show()
        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Circlepacking', logger)
        # Store properties
        self.config = self.chart.set_config(config=self.config, filepath=filepath, size=size, zoom=zoom, speed=speed, border=border, font=font, title=title, showfig=showfig, overwrite=overwrite, figsize=figsize, reset_properties=reset_properties, notebook=notebook, save_button=save_button, show_side_panel=show_side_panel, show_top_panel=show_top_panel, dark_mode=dark_mode, color_background=color_background, logger=logger)
        # Cleaning of data
        # Convert NumPy types to regular Python types for proper JSON serialization
        df = utils.pre_processing(df, labels=[str(x) for x in df.columns.values[:-1]], logger=logger)
        # Set default label properties
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'], labels=[str(x) for x in df.columns.values[:-1]], size=self.config['size'])
        # Set edge properties
        self.set_edge_properties(df)
        # Create the plot
        html = self.show()
        if return_html:
            return html

    def maps(self,
             df=None,
             size=10,
             color='#0981D1',
             opacity=0.8,
             label='',
             countries=None,
             country_names=None,
             country_colors=None,
             country_opacity=None,
             country_values=None,
             map_name: str = 'world',
             include_overseas: bool = True,
             cmap='Set2',
             title: str = 'Maps - D3blocks',
             filepath: str = 'maps.html',
             figsize=None,
             showfig: bool = True,
             overwrite: bool = True,
             notebook: bool = False,
             save_button: bool = True,
             show_side_panel: bool = True,
             show_top_panel: bool = True,
             color_background=None,
             dark_mode: bool = True,
             return_html: bool = False,
             reset_properties: bool = True,
             ):
        """Maps block.

        Interactive world map with optional country coloring (choropleth) and
        lon/lat markers. Country coloring follows the same idea as the worldmap
        package: pass names (fuzzy-matched to the map) plus optional colors,
        opacity, or numeric values.

        Parameters
        ----------
        df : pd.DataFrame or None
            Marker data with columns ``lon``, ``lat``, and optionally
            ``label``, ``size``, ``opacity``, ``color``.
            None or empty → country-only map (no markers).
        size, color, opacity, label :
            Marker defaults (see previous docs). Used when building node properties.
        countries : dict or None
            Explicit country styling::

                {'World': {'color': '#D3D3D3', 'opacity': 0.6, 'line': 'none', 'linewidth': 1},
                 'Netherlands': {'color': '#000FFF', 'opacity': 0.8}}

            Ignored when ``country_names`` is provided.
        country_names : list of str or None
            Countries to color (worldmap-style). Fuzzy-matched to GeoJSON names.
        country_colors : list of str or None
            Hex colors or category labels for each name (via ``cmap``).
        country_opacity : float, list, or None
            Opacity per country. If None and ``country_values`` is set, opacity
            is scaled from the values.
        country_values : list of float or None
            Numeric values → sequential colors/opacity.
        map_name : str, (default: 'world')
            Map geometry to load.

                * ``'world'``: country-level world map
                * Any country name or ISO code for admin-1 regions, e.g.
                  ``'netherlands'``, ``'NL'``, ``'germany'``, ``'US'``, ``'japan'``

            Full catalog: ``Maps.list_map_names()`` (~240 regional maps).
            Region names: ``Maps.list_country_names(map_name)``.
        include_overseas : bool, (default: False)
            For regional maps, keep distant overseas territories (e.g. Caribbean
            islands for the Netherlands). When False, only the main landmass
            cluster is shown so the map fills the view.
        cmap : str
            Colormap for markers and/or country colors.
        title, filepath, figsize, showfig, overwrite, notebook :
            Standard figure options.
        save_button : bool, (default: True)
            Show Save (SVG) control.
        show_side_panel : bool, (default: True)
            * True: Show the left side panels (Export / Save, Display).
            * False: Hide left side panels.
        show_top_panel : bool, (default: True)
            * True: Show the top bar (logo, search, reset, theme).
            * False: Hide the top bar.
        color_background : list or str or None, (default: None)
            Background colors for page, top panel, and side panels.
                * None: theme defaults
                * [dark_hex, light_hex]: per-theme backgrounds
                * 'streamlit' / 'darkblue': named presets
                * single hex: same color for both themes
        dark_mode : bool, (default: True)
            Default theme.
        return_html : bool, (default: False)
            Return HTML string.
        reset_properties : bool, (default: True)
            Rebuild node properties each call.

        Returns
        -------
        HTML string if return_html else None.
        Side effects: sets ``node_properties``, ``edge_properties``, ``config``.

        Examples
        --------
        >>> from d3blocks import D3Blocks
        >>> d3 = D3Blocks()
        >>> # Markers only
        >>> df = d3.import_example('surfspots')
        >>> d3.maps(df)
        >>>
        >>> # Country coloring (worldmap-style) without markers
        >>> d3.maps(country_names=['Netherlands', 'France', 'Germany'], cmap='Set1')
        >>>
        >>> # Regional map: Dutch provinces
        >>> d3.maps(country_names=['Zeeland', 'Overijssel', 'Flevoland'],
        ...         map_name='netherlands', cmap='Set1')
        >>>
        >>> # Countries + values (opacity scaled) + markers
        >>> d3.maps(df,
        ...         country_names=['Netherlands', 'Australia', 'USA'],
        ...         country_values=[10, 5, 20],
        ...         cmap='Blues')
        >>>
        >>> # Explicit countries dict
        >>> d3.maps(df, countries={
        ...     'World': {'color': '#D3D3D3', 'opacity': 0.4, 'line': 'none', 'linewidth': 0.1},
        ...     'Netherlands': {'color': '#000FFF', 'opacity': 0.5},
        ...     'France': {'color': '#FFA500', 'opacity': 1, 'line': 'dashed', 'linewidth': 2},
        ... })
        >>>
        >>> # Stepwise workflow
        >>> d3 = D3Blocks(chart='maps', frame=False)
        >>> d3.set_node_properties(df)
        >>> d3.set_edge_properties(country_names=['Netherlands', 'Belgium'], cmap='Set2')
        >>> d3.show()

        """
        # Cleaning
        self._clean(clean_config=reset_properties, logger=logger)
        # Store chart
        self.chart = set_chart_func('Maps', logger)
        # Store properties
        self.config = self.chart.set_config(
            config=self.config, cmap=cmap, filepath=filepath, title=title,
            showfig=showfig, overwrite=overwrite, figsize=figsize,
            reset_properties=reset_properties, notebook=notebook,
            save_button=save_button, show_side_panel=show_side_panel,
            show_top_panel=show_top_panel, color_background=color_background,
            dark_mode=dark_mode, map_name=map_name,
            include_overseas=include_overseas, logger=logger,
        )

        # Markers (optional)
        if self.config['reset_properties'] or (not hasattr(self, 'node_properties')):
            self.set_node_properties(df, cmap=self.config['cmap'], size=size, color=color, opacity=opacity, label=label)

        # Countries: worldmap-style names take precedence over the countries dict
        if country_names is not None:
            self.set_edge_properties(
                country_names=country_names, country_colors=country_colors, country_opacity=country_opacity, country_values=country_values,
                cmap=self.config['cmap'], map_name=map_name, include_overseas=include_overseas)
        else:
            if countries is None: countries = {'World': {'color': '#D3D3D3', 'opacity': 0.6, 'line': 'none', 'linewidth': 1}}
            self.set_edge_properties(countries)

        # Create the plot
        html = self.show()
        if return_html:
            return html


    def set_edge_properties(self, *args, **kwargs):
        """Set edge properties.

        The input for edge properties are the arguments that are inherited from the chart-function. As an example, the
        edge properties for the scatter chart are those described in the scatter function.

        Parameters
        ----------
        df : pd.DataFrame()
            Input data containing the following columns: 'source', 'target', 'weight', and optionally 'color' and 'opacity'.

        color : Union[float, List[float]], optional
            Link colors in Hex notation. Should be the same size as the input DataFrame. Examples: None (use 'cmap'), 'source' (use source node color), 'target' (use target node color), 'source-target' (use colormap by unique source-target edges), '#ffffff' (single color), or a list of colors per link.

        opacity : float or list/array [0..1] (default: None)
            Link opacity. Can be a single float or a list per link. Examples: 'source' (use source node opacity), 'target' (use target node opacity), 0.8 (single value), or a list like [0.1, 0.75, ...].

        cmap : String, (default: 'tab20')
            Colormap used when color=None. Examples: 'tab20c', 'Set1', 'Set2', 'rainbow', 'bwr', 'binary', 'seismic', 'Blues', 'Reds', 'Pastel1', 'Paired', 'twilight', 'hsv'.

        Returns
        -------
        None.

        """
        if self.config['chart'] is None:
            raise Exception('"chart" parameter is mandatory. Hint: Initialize with the chart type such as: d3 = D3Blocks(chart="chord")')
        if (not hasattr(self, 'node_properties')) and np.any(np.isin(self.config['chart'], ['Violin', 'Scatter'])):
            self.node_properties = self.chart.set_node_properties()
        if not hasattr(self, 'node_properties'):
            raise Exception('Set the node_properties first. Hint: d3.node_properties(df)')
        if hasattr(self, 'edge_properties'):
            del self.edge_properties

        # Compute edge properties for the specified chart.
        if self.chart is not None:
            edge_properties = self.chart.set_edge_properties(*args, config=self.config, node_properties=self.node_properties, **kwargs)

        # Convert to frame/dictionary
        # self.edge_properties = utils.convert_dataframe_dict(edge_properties, frame=self.config['frame'], chart=self.config['chart'], logger=logger)
        self.edge_properties = edge_properties

        # Store and return
        logger.info('Edge properties are set.')

    def set_node_properties(self, *args, **kwargs):
        """Set label properties.

        Parameters
        ----------
        labels : array-like (default: None)
            The unique names of the nodes/labels.
                * In case of pd.DataFrame, the 'source' and 'target' columns are used.

        Returns
        -------
        labels : dict()
            Dictionary containing class information.

        """
        # Make dict with properties
        if self.config['chart']=='Sankey' and hasattr(self, 'config') and kwargs.get('fontsize', None) is None:
            kwargs['fontsize'] = self.config['fontsize']
        if self.chart is not None:
            labels = self.chart.set_node_properties(*args, **kwargs)
        else:
            raise Exception(logger.error('You need to specify the chart during initialization. Hint: d3 = D3Blocks(chart="movingbubbles")'))

        # Convert to frame
        self.node_properties = utils.convert_dataframe_dict(labels, frame=self.config['frame'], logger=logger)
        if self.node_properties is not None: logger.info('Node properties are set.')

    def set_config(self):
        """Set the general configuration setting."""
        # Set default config settings for the specified chart.
        if self.chart is not None:
            self.config = self.chart.set_config(self.config, logger=logger)

    def show(self, **kwargs) -> None:
        """Build and show the graph.

        Parameters
        ----------
        figsize : tuple
            Size of the figure in the browser, [height, width].
        title : String, (default: None)
            Title of the figure.
        filepath : String, (Default: user temp directory)
            File path to save the output.
                * Temporarily path: 'd3blocks.html'
                * Relative path: './d3blocks.html'
                * Absolute path: 'c://temp//d3blocks.html'
                * None: Return HTML
        showfig : bool
                * True: Open the browser and show chart.
                * False: Do not open browser.
        notebook : bool
                * True: Use IPython to show chart in notebooks.
                * False: Do not use IPython.
        kwargs : Various
            Other options are possible depending on the chart that is being used.

        Returns
        -------
        None.

        """
        html = None
        # Some checks
        if not hasattr(self, 'edge_properties') or not hasattr(self, 'node_properties'):
            logger.error('Can not show the chart without the edge_properties and/or node_properties. <return>"')
            return None

        # Use the user-defined config parameters.
        if kwargs.get('config', None) is not None:
            self.config = kwargs.get('config')
            kwargs.pop('config')
        if kwargs.get('edge_properties', None) is not None:
            self.edge_properties = kwargs.get('edge_properties')
            kwargs.pop('edge_properties')
        if kwargs.get('node_properties', None) is not None:
            self.node_properties = kwargs.get('node_properties')
            kwargs.pop('node_properties')

        # Create the plot
        if self.chart is not None:
            # Set logo
            self.config['logo'] = self.logo
            # Create chart
            html = self.chart.show(self.edge_properties, config=self.config, node_properties=self.node_properties, logger=logger, **kwargs)

        # Display the chart
        self.display(html)
        # Return html
        return html

    def display(self, html):
        """Display."""
        if self.config.get('notebook'):
            try:
                import IPython
            except Exception:
                logger.warning('IPython is not installed; cannot display in notebook. Returning without displaying.')
                return None
            logger.info('Display in notebook using IPython.')
            IPython.display.display(IPython.display.HTML(html))
        elif self.config.get('filepath') is not None:
            # Open the webbrowser
            self.open_browser(logger=logger)
        else:
            logger.info('Nothing to display when filepath is None and notebook is False.')

    # Open the webbrowser
    def open_browser(self, sleep=0.2, logger=None):
        """Open browser to show chart."""
        if self.config['showfig']:
            # Sleeping is required to pevent overlapping windows
            time.sleep(sleep)
            file_location = os.path.abspath(self.config['filepath'])
            if platform == "darwin":  # check if on OSX
                file_location = "file:///" + file_location
            if os.path.isfile(file_location):
                webbrowser.open(file_location, new=2)
            else:
                if logger is not None: logger.info('File not found: [%s]' %(file_location))
            logger.info('Open browser: %s' %(file_location))

    def _clean(self, clean_config=True, logger=None):
        """Clean previous results to ensure correct working."""
        if logger is not None: logger.info('Cleaning edge_properties and config parameters..')
        if hasattr(self, 'G'): del self.G
        if hasattr(self, 'edge_properties'): del self.edge_properties
        if clean_config and hasattr(self, 'config'):
            # Remove all configurations except for the chart, frame and path
            chart = self.config.get('chart', None)
            frame = self.config.get('frame', True)
            support = self.config.get('support', 'text')
            curpath = self.config.get('curpath', os.path.dirname(os.path.abspath(__file__)))
            self.config = {'chart': chart, 'frame': frame, 'curpath': curpath, 'notebook': False, 'support': support}

    @staticmethod
    def vec2adjmat(source, target, weight=None, symmetric=True, aggfunc='sum'):
        """Convert source and target into adjacency matrix.

        Parameters
        ----------
        source : list
            The source node.
        target : list
            The target node.
        weight : list of int
            The Weights between the source-target values
        symmetric : bool, optional
            Make the adjacency matrix symmetric with the same number of rows as columns. The default is True.
        aggfunc : str, optional
            Aggregate function in case multiple values exists for the same relationship.
                * 'sum' (default)

        Returns
        -------
        pd.DataFrame
            adjacency matrix.

        Examples
        --------
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example
        >>> df = d3.import_example('energy')
        >>> #
        >>> # Convert to adjmat
        >>> adjmat = d3.vec2adjmat(df['source'], df['target'], df['weight'])

        """
        # return d3network.vec2adjmat(source, target, weight=weight, symmetric=symmetric, aggfunc=aggfunc)
        return utils.vec2adjmat(source, target, weight=weight, symmetric=symmetric, aggfunc=aggfunc)

    @staticmethod
    def adjmat2vec(df, min_weight=1):
        """Convert adjacency matrix into vector with source and target.

        Parameters
        ----------
        adjmat : pd.DataFrame()
            Adjacency matrix.

        min_weight : float
            edges are returned with a minimum weight.

        Returns
        -------
        pd.DataFrame()
            nodes that are connected based on source and target

        Examples
        --------
        >>> # Initialize
        >>> d3 = D3Blocks()
        >>> #
        >>> # Load example
        >>> df = d3.import_example('energy')
        >>> Convert into adjmat
        >>> adjmat = d3.vec2adjmat(df['source'], df['target'], df['weight'])
        >>> #
        >>> # Convert back to vector
        >>> vector = d3.adjmat2vec(adjmat)

        """
        return d3network.adjmat2vec(df, min_weight=min_weight)

    def import_example(self, data, n=10000, c=300, date_start="17-12-1903 00:00:00", date_stop="17-12-1903 23:59:59", overwrite=False):
        """Import example dataset from github source.

        Import one of the few datasets from github sourcek.

        Parameters
        ----------
        data : str
            Example datasets:
                * "movingbubbles"
                * "random_time"
                * "timeseries"
                * "bigbang"
                * "southern_nebula_internet"
                * "climate"
                * "mnist"
                * "animals"
            Datazets:
                * "energy"
                * "stormofswords"
                * "southern_nebula"
                * "cancer"
                * "breast_cancer"
                * "iris"
                * "occupancy"
        n : int, (default: 1000).
            Number of events (samples).
        c : int, (default: 100).
            Number of classes.
        date_start : str, (default: None)
            Start date.
                * "17-12-1903 00:00:00" : start date
        date_stop : str, (default: None)
            Stop date.
                * "17-12-1903 23:59:59" : Stop date

        Returns
        -------
        pd.DataFrame()
            Dataset containing mixed features.

        """
        if np.isin(data, ['animals', 'mnist', 'movingbubbles', 'random_time', 'timeseries', 'southern_nebula_internet', 'climate']):
            return _import_example(data=data, n=n, c=c, date_start=date_start, date_stop=date_stop, dt_format='%d-%m-%Y %H:%M:%S', logger=logger)
        else:
            return dz.get(data=data, verbose=get_logger(), overwrite=overwrite)


# %% Import example dataset from github.
def _import_example(data, n=10000, c=1000, date_start=None, date_stop=None, dt_format='%d-%m-%Y %H:%M:%S', logger=None):
    """Import example dataset from github source.

    Import one of the few datasets from github source.

    Parameters
    ----------
    data : str
        Example datasets:
            * "movingbubbles"
            * "random_time"
            * "timeseries"
            * "bigbang"
            * "southern_nebula_internet"
            * "climate"
            * "mnist"
            * "animals"
        Datazets:
            * "bigbang"
            * "energy"
            * "stormofswords"
            * "southern_nebula"
            * "cancer"
            * "breast_cancer"
            * "iris"
            * "occupancy"
    n : int, (default: 1000).
        Number of events (samples).
    c : int, (default: 100).
        Number of classes.
    date_start : str, (default: None)
        Start date.
            * "17-12-1903 00:00:00" : start date
    date_stop : str, (default: None)
        Stop date.
            * "17-12-1903 23:59:59" : Stop date

    Returns
    -------
    pd.DataFrame()
        Dataset containing mixed features.

    """
    ext = '.csv'
    sep=','
    url=None

    if data=='movingbubbles':
        url='https://erdogant.github.io/datasets/movingbubbles.zip'
    elif data=='random_time':
        return Movingbubbles.generate_data_with_random_datetime(n, c=c, date_start=date_start, date_stop=date_stop, dt_format=dt_format, logger=logger)
    elif data=='timeseries':
        df = pd.DataFrame(np.random.randint(0, n, size=(n, 6)), columns=list('ABCDEF'))
        df['datetime'] = list(map(lambda x: random_date(date_start, date_stop, random.random(), dt_format=dt_format), range(0, n)), dt_format=dt_format)
        return df
    elif data=='bigbang':
        # Initialize
        d3model = d3network.d3graph()
        df = d3model.import_example('bigbang')[0]
        return d3network.adjmat2vec(df)
    elif data=='southern_nebula_internet':
        # Image slider demo
        before = 'https://erdogant.github.io/datasets/images/southern_nebula_before.jpg'
        after = 'https://erdogant.github.io/datasets/images/southern_nebula_after.jpg'
        return before, after
    elif data=='unsplash':
        # Image slider demo
        before = 'https://erdogant.github.io/datasets/images/unsplash_before.jpg'
        after = 'https://erdogant.github.io/datasets/images/unsplash_after.jpg'
        return before, after
    elif data=='climate':
        url='https://erdogant.github.io/datasets/kaggle_daily_delhi_climate_test.zip'
    elif data=='mnist':
        url='https://erdogant.github.io/datasets/mnist.zip'
        sep=';'
    elif data=='animals':
        # example data with three levels and a single value field
        data = {'group1': ['Animal', 'Animal', 'Animal', 'Plant', 'Animal'],
                'group2': ['Mammal', 'Mammal', 'Fish', 'Tree', 'Fish'],
                'group3': ['Fox', 'Lion', 'Cod', 'Oak', 'Ape'],
                'weight': [35000, 25000, 10000, 1500, 1750]}
        df = pd.DataFrame.from_dict(data)
        return df

    if url is None:
        logger.info('Nothing to download.')
        return None

    curpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    filename = os.path.basename(urlparse(url).path)
    PATH_TO_DATA = os.path.join(curpath, filename)
    if not os.path.isdir(curpath):
        os.makedirs(curpath, exist_ok=True)

    # Check file exists.
    if not os.path.isfile(PATH_TO_DATA):
        logger.info('Downloading [%s] dataset from github source..' %(data))
        wget(url, PATH_TO_DATA)

    csvfile = unzip(PATH_TO_DATA, ext=ext)

    # Import local dataset
    logger.info('Import dataset: [%s]' %(data))
    if data=='movingbubbles':
        X = Movingbubbles.import_example(csvfile)
        labels = "{'index': '0', 'short': 'Sleeping', 'desc': 'Sleeping'}, {'index': '1', 'short': 'Personal Care', 'desc': 'Personal Care'}, {'index': '2', 'short': 'Eating & Drinking', 'desc': 'Eating and Drinking'}, {'index': '3', 'short': 'Education', 'desc': 'Education'}, {'index': '4', 'short': 'Work', 'desc': 'Work and Work-Related Activities'}, {'index': '5', 'short': 'Housework', 'desc': 'Household Activities'}, {'index': '6', 'short': 'Household Care', 'desc': 'Caring for and Helping Household Members'}, {'index': '7', 'short': 'Non-Household Care', 'desc': 'Caring for and Helping Non-Household Members'}, {'index': '8', 'short': 'Shopping', 'desc': 'Consumer Purchases'}, {'index': '9', 'short': 'Pro. Care Services', 'desc': 'Professional and Personal Care Services'}, {'index': '10', 'short': 'Leisure', 'desc': 'Socializing, Relaxing, and Leisure'}, {'index': '11', 'short': 'Sports', 'desc': 'Sports, Exercise, and Recreation'}, {'index': '12', 'short': 'Religion', 'desc': 'Religious and Spiritual Activities'}, {'index': '13', 'short': 'Volunteering', 'desc': 'Volunteer Activities'}, {'index': '14', 'short': 'Phone Calls', 'desc': 'Telephone Calls'}, {'index': '15', 'short': 'Misc.', 'desc': 'Other'}, {'index': '16', 'short': 'Traveling', 'desc': 'Traveling'}"
        df = {}
        df['type'] = 'movingbubbles'
        df['data'] = X
        df['labels'] = labels
    elif data=='energy':
        df = pd.read_csv(csvfile)
        df.rename(columns={'value': 'weight'}, inplace=True)
        # Convert NumPy types to regular Python types for proper JSON serialization
        df['source'] = df['source'].apply(str)
        df['target'] = df['target'].apply(str)
    elif data=='stormofswords':
        df = pd.read_csv(csvfile)
        # df.rename(columns={'weight':'value'}, inplace=True)
    elif data=='southern_nebula':
        img_before = os.path.join(os.path.split(csvfile)[0], 'southern_nebula', 'southern_nebula_before.jpg')
        img_after = os.path.join(os.path.split(csvfile)[0], 'southern_nebula', 'southern_nebula_after.jpg')
        return img_before, img_after
    elif data=='cancer':
        df = pd.read_csv(PATH_TO_DATA, sep=',')
        # df.rename(columns={'tsneX': 'x', 'tsneY': 'y', 'labx': 'labels'}, inplace=True)
        # df.set_index(df['labels'], inplace=True)
    else:
        df = pd.read_csv(PATH_TO_DATA, sep=sep)

    # Return
    return df


# %%
def random_date(start, end, prop, dt_format='%d-%m-%Y %H:%M:%S', strftime=True):
    """Create random dateTimes."""
    return str_time_prop(start, end, prop, dt_format=dt_format, strftime=strftime)


def str_time_prop(start, end, prop, dt_format='%d-%m-%Y %H:%M:%S', strftime=True):
    """Get a time at a proportion of a range of two formatted times.

    start and end should be strings specifying times formatted in the
    given format (strftime-style), giving an interval [start, end].
    prop specifies how a proportion of the interval to be taken after
    start.  The returned time will be in the specified format.

    """
    stime = time.mktime(time.strptime(start, dt_format))
    etime = time.mktime(time.strptime(end, dt_format))
    ptime = stime + prop * (etime - stime)
    if strftime:
        return time.strftime(dt_format, time.localtime(ptime))
    else:
        return time.localtime(ptime)


# %% Retrieve files files.
def wget(url, writepath):
    """Retrieve file from url.

    Parameters
    ----------
    url : str.
        Internet source.
    writepath : str.
        Directory to write the file.

    Returns
    -------
    None.

    """
    r = requests.get(url, stream=True)
    with open(writepath, "wb") as fd:
        for chunk in r.iter_content(chunk_size=1024):
            fd.write(chunk)


# %% unzip
def unzip(path_to_zip, ext=''):
    """Unzip files.

    Parameters
    ----------
    path_to_zip : str
        Path of the zip file.

    Returns
    -------
    getpath : str
        Path containing the unzipped files.

    """
    getpath = None
    if path_to_zip[-4:]=='.zip':
        if not os.path.isdir(path_to_zip):
            logger.info('Extracting files..')
            pathname, _ = os.path.split(path_to_zip)
            # Unzip
            zip_ref = zipfile.ZipFile(path_to_zip, 'r')
            zip_ref.extractall(pathname)
            zip_ref.close()
            getpath = path_to_zip.replace('.zip', ext)
    else:
        logger.warning('Input is not a zip file: [%s]', path_to_zip)
    # Return
    return getpath


# %%
def get_logger():
    """Get logger status."""
    return logger.getEffectiveLevel()


# %%
def set_logger(verbose: [str, int] = 'info', return_status: bool = False):
    """Set the logger for verbosity messages.

    Parameters
    ----------
    verbose : [str, int], default is 'info' or 20
        Set the verbose messages using string or integer values.
            * 0, 60, None, 'silent', 'off', 'no']: No message.
            * 10, 'debug': Messages from debug level and higher.
            * 20, 'info': Messages from info level and higher.
            * 30, 'warning': Messages from warning level and higher.
            * 50, 'critical': Messages from critical level and higher.

    Returns
    -------
    None.

    Examples
    --------
    >>> # Set the logger to warning
    >>> set_logger(verbose='warning')
    >>>
    >>> # Test with different messages
    >>> logger.debug("Hello debug")
    >>> logger.info("Hello info")
    >>> logger.warning("Hello warning")
    >>> logger.critical("Hello critical")
    >>>
    """
    # Set 0 and None as no messages.
    if (verbose==0) or (verbose is None):
        verbose=60
    # Convert str to levels
    levels = {
        'silent': logging.CRITICAL + 10,
        'off': logging.CRITICAL + 10,
        'no': logging.CRITICAL + 10,
        'debug': logging.DEBUG,
        'info': logging.INFO,
        'warning': logging.WARNING,
        'error': logging.ERROR,
        'critical': logging.CRITICAL,
    }
    verbose = levels[verbose]

    # Show examples
    logger.setLevel(verbose)
    if return_status:
        return verbose

# %%
def disable_tqdm():
    """Set the logger for verbosity messages."""
    return (True if (get_logger()>=30) else False)


# %% Do checks
def set_chart_func(chart=None, logger=None):
    """Library compatibility checks.

    Returns
    -------
    chart function as Object.

    """
    # Check the presence of the chart name.
    if chart is not None:
        if logger is not None: logger.info('Initializing [%s]' %(chart))
        chart = str.capitalize(chart)
        if np.isin(chart, ['RadialGraph', 'Maps', 'Chord', 'Sankey', 'Timeseries', 'Violin', 'Movingbubbles', 'Scatter', 'Heatmap', 'Matrix', 'Treemap', 'Tree', 'Circlepacking', 'Radialgraph', 'Flowgraph', 'Sequence', 'Erd', 'Architecture']):
            chart=eval(chart)
        else:
            if logger is not None: logger.info('%s is not yet implemented in such manner.' %(chart))
            chart = None

    return chart
