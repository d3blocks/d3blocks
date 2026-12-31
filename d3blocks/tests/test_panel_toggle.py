"""The tab that hides and shows the left side panels is in every chart that has these panels."""
import numpy as np
import pandas as pd
import pytest

from d3blocks import D3Blocks
from d3blocks._shared import add_panel_toggle

TAB = '<button id="sidePanelToggle"'
EDGES = pd.DataFrame({
    'source': ['A', 'A', 'B', 'B'],
    'target': ['B', 'C', 'D', 'E'],
    'weight': [2, 3, 4, 5],
})


def _xy(method):
    x = np.array(['a', 'b'] * 10) if method == 'violin' else np.arange(20.0)
    return dict(x=x, y=np.arange(20.0))


def _args(chart):
    if chart in ('scatter', 'violin'):
        return (), _xy(chart)
    if chart == 'timeseries':
        df = pd.DataFrame({'date': pd.date_range('2020-01-01', periods=5).strftime('%Y-%m-%d'), 'v': range(5)})
        return (df,), dict(datetime='date', dt_format='%Y-%m-%d')
    if chart == 'movingbubbles':
        df = pd.DataFrame({
            'datetime': pd.date_range('2020-01-01', periods=6, freq='h').strftime('%d-%m-%Y %H:%M:%S'),
            'sample_id': [1, 2, 1, 2, 1, 2],
            'state': ['Home', 'Work', 'Work', 'Home', 'Home', 'Work'],
        })
        return (df,), {}
    if chart == 'maps':
        return (pd.DataFrame({'lon': [4.9, 2.35], 'lat': [52.4, 48.85], 'label': ['a', 'b']}),), {}
    return (EDGES.copy(),), {}


CHARTS = [
    'architecture', 'chord', 'circlepacking', 'd3graph', 'elasticgraph', 'erd', 'flowgraph', 'heatmap', 'maps',
    'movingbubbles', 'radialgraph', 'sankey', 'scatter', 'sequence', 'timeseries', 'tree', 'treemap', 'violin',
]


@pytest.mark.parametrize('chart', CHARTS)
def test_toggle_follows_show_side_panel(chart, tmp_path, monkeypatch):
    # The world map is in the package; the regional maps are a download.
    monkeypatch.setattr('d3blocks.maps.Maps.ensure_geo_data', lambda *a, **k: None)
    for shown in (True, False):
        path = tmp_path / ('%s_%s.html' % (chart, shown))
        args, kwargs = _args(chart)
        html = getattr(D3Blocks(), chart)(
            *args, filepath=str(path), showfig=False, return_html=True, show_side_panel=shown, **kwargs)
        page = path.read_text(encoding='utf-8')
        for text in (html, page):
            assert text.count(TAB) == int(shown)
            assert 'panel_toggle.html' not in text and '$PANEL_TOGGLE$' not in text
        if shown:
            # The script looks up the panels, so it comes after them.
            assert page.rindex(TAB) > page.rindex('<div class="stats-panel')


def test_d3graph_keeps_toggle_when_shown_again(tmp_path):
    path = tmp_path / 'd3graph.html'
    d3 = D3Blocks()
    d3.d3graph(EDGES.copy(), filepath=str(path), showfig=False)
    d3.D3graph.show(filepath=str(path), showfig=False)
    assert path.read_text(encoding='utf-8').count(TAB) == 1


def test_add_panel_toggle_leaves_other_pages_alone():
    assert add_panel_toggle('<body><p>x</p></body>') == '<body><p>x</p></body>'
    page = add_panel_toggle('<body><div class="stats-panel"></div></body>')
    assert page.count(TAB) == 1
    assert add_panel_toggle(page) == page
