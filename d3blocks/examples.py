from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('energy') # 'bigbang', 'stormofswords'
# Create network using default
d3.d3graph(df, filepath='d3graph.html', showfig=False, show_side_panel=True)

# Change scaler
# d3.d3graph(df, scaler='minmax', showfig=False)


# %%


from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')

# Default (False): allow same label under different parents (fixed behaviour)
d3.tree(df, filepath='tree.html')

# Original behaviour: globally unique labels (first occurrence wins)
d3.tree(df, unique_nodes=True, filepath='tree_original.html')


# %%

from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('titanic')

from pca import pca
from df2onehot import df2onehot

out = df2onehot(df)
model = pca(normalize=False, method='pca')
model.fit_transform(out['onehot'])
model.plot()
model.scatter(s=df['Fare'].values, c=df['Survived'].values)

d3.scatter(model.results['PC']['PC1'], model.results['PC']['PC2'], df=df)

# %%
# Edge list with shapes and edge labels
import pandas as pd
from d3blocks import D3Blocks
d3 = D3Blocks(frame=False)
df = pd.DataFrame({'source': ['Start', 'Valid?', 'Valid?', 'Fix'],
                   'target': ['Valid?', 'Done', 'Fix', 'Valid?'],
                   'label': ['', 'yes', 'no', 'retry']})
nodes = {'Start': {'shape': 'terminal'}, 'Valid?': {'shape': 'decision'},
         'Done': {'shape': 'terminal'}}

# Export the current graph as Mermaid (no HTML)
mermaid = d3.flowgraph(df, nodes=nodes, direction='TB', return_mermaid=True, showfig=False)
print(mermaid)

# Mermaid with a legend of the edge styles
legend = [{'label': 'Correct edge', 'color': '#000fff'},
           {'label': 'Missing edge', 'color': '#000000', 'style': 'dashed'}]
mermaid = d3.flowgraph(df, nodes=nodes, return_mermaid=True, legend=legend, showfig=False)
print(mermaid)


# %% Sequence

# Mermaid sequence diagram: actors, calls (->>), replies (-->>) and rect regions
import pandas as pd

from d3blocks import D3Blocks

d3 = D3Blocks(frame=False)
d3.sequence(
    """
sequenceDiagram
    actor User
    participant Web as Web App
    participant API
    participant DB as Postgres
    rect rgb(224, 242, 254)
        User->>Web: open dashboard
        Web->>API: GET /dashboard
    end
    API->>DB: query profile
    DB-->>API: rows
    API-->>Web: 200 JSON
    Web-->>User: render
""",
    showfig=True,
)

# %%


# DataFrame input with regions and a captioned walkthrough
df = pd.DataFrame(
    {
        "source": ["app", "auth", "app", "api"],
        "target": ["auth", "app", "api", "app"],
        "label": ["login", "token", "GET /orders with token", "200 JSON"],
        "style": ["sync", "reply", "sync", "reply"],
        "variant": ["security", "default", "emphasis", "default"],
    }
)
steps = [
    {
        "title": "Sign in",
        "caption": "The app exchanges credentials for a token.",
        "highlight": {"messages": [0, 1]},
    },
    {
        "title": "Call the API",
        "caption": "The token authorizes the request.",
        "highlight": {"messages": [2, 3]},
    },
]

d3.sequence(
    df,
    participants={"app": {"label": "Mobile app", "kind": "actor"}},
    groups=[{"label": "Sign in", "from": 0, "to": 1}],
    steps=steps,
    dark_mode="auto",
    showfig=True,
)

# %% ERD

# Mermaid ER diagram: crow's-foot cardinality, PK/FK/UK columns, keys-only view
from d3blocks import D3Blocks

d3 = D3Blocks(frame=False)
d3.erd(
    """
erDiagram
    customers ||--o{ orders : places
    orders ||--|{ order_lines : contains
    products ||--o{ order_lines : "ordered as"
    orders |o..o| invoices : "billed by"
    customers {
        uuid id PK
        text email UK
    }
    orders {
        uuid id PK
        uuid customer_id FK "who ordered"
    }
    order_lines {
        uuid order_id PK,FK
        uuid product_id PK,FK
        int quantity
    }
""",
    show_columns="all",
    showfig=True,
)

# Change an entity and redraw
d3.node_properties["orders"]["color"] = "#f28e2b"
d3.show(showfig=True)

# %% Flowgraph state diagram

# Mermaid stateDiagram-v2 with notes, classDef colours and a captioned walkthrough
from d3blocks import D3Blocks

d3 = D3Blocks(frame=False)
out = d3.flowgraph(
    """
stateDiagram-v2
    [*] --> pending : created1
    pending --> running : worker picks up task
    running --> completed : success
    running --> failed : error
    completed --> [*]
    failed --> [*]
    note right of running
        retried up to 3 times
    end note
    classDef bad fill:#e15759
    class failed bad
""",
    steps=[
        {
            "title": "Queued",
            "caption": "A task waits for a worker.",
            "highlight": {"nodes": ["pending"]},
        },
        {
            "title": "Outcome",
            "caption": "A run ends completed or failed.",
            "highlight": {"edges": [("running", "completed"), ("running", "failed")]},
        },
    ],
    showfig=False,
    return_mermaid=True,
    legend={'Missing edge': {'color': '#000000', 'style': 'dashed'}},

)

# %% Flowgraph

# Edge list with shapes and edge labels
from d3blocks import D3Blocks
import pandas as pd

d3 = D3Blocks(frame=False)
df = pd.DataFrame({'source': ['Start', 'Valid?', 'Valid?', 'Fix'],
                   'target': ['Valid?', 'Done', 'Fix', 'Valid?'],
                   'label': ['', 'yes', 'no', 'retry']})

nodes = {'Start': {'shape': 'terminal'}, 'Valid?': {'shape': 'decision'},
         'Done': {'shape': 'terminal'}}

# Set the flowgraph
d3.flowgraph(df, nodes=nodes, direction='TB',
             showfig=False,
             return_mermaid=False,
             legend={'Missing edge': {'color': '#000000', 'style': 'dashed'}},
             )

# Change a node and redraw
d3.node_properties['Fix']['color'] = '#e15759'
out = d3.show(showfig=False, return_mermaid=True)

# %%


# Mermaid diagram kept in a Markdown file (renders on GitHub too)
d3.flowgraph('docs/process.md')

# Mermaid flowchart with a subgraph, laid out with ELK
d3.flowgraph('''
flowchart LR
  subgraph api [API]
    gw[Gateway] --> svc[Orders]
  end
  svc --> db[(Postgres)]
  svc -.->|events| q[[Worker]]
''', layout='elk')


# %% imageslider
from d3blocks import D3Blocks
d3 = D3Blocks()
img_before, img_after = d3.import_example('southern_nebula_internet')
html = d3.imageslider(img_before,
                      img_after,
                      dark_mode=True,
                      color_background='streamlit',
                      )


# %%
# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('stormofswords') # 'stormofswords'
html = d3.circlepacking(
          df,
          show_side_panel=True,
          show_top_panel=True,
          dark_mode=True,
          # color_background='streamlit',
          )

# %%
# Import library
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy')

# Create network graph
html = d3.elasticgraph(
          df,
          show_side_panel=True,
          show_top_panel=False,
          dark_mode=True,
          color_background='streamlit',
          return_html=True,
          )

# %%
# timeseries
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('climate')

html = d3.timeseries(
          df,
          datetime='date',
          dt_format='%Y-%m-%d',
          show_side_panel=True,
          show_top_panel=True,
          dark_mode=True,
          # color_background='streamlit',
          )

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('surfspots')

d3.maps(
          df=df,
          show_side_panel=False,
          show_top_panel=True,
          dark_mode=False,
          color_background='streamlit',
          )

# %%
# Import example dataset
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

df = d3.import_example('socialmedia')
df = df[0:200]
# Create the chart
d3.heatmap(
          df=df,
          show_side_panel=True,
          show_top_panel=True,
          dark_mode=True,
          # color_background='streamlit',
          )


# %%
# Sankey
from d3blocks import D3Blocks
d3 = D3Blocks()

df = d3.import_example(data='energy')

# Set properties
d3.treemap(df,
          show_side_panel=True,
          show_top_panel=True,
          dark_mode=True,
          color_background='streamlit',
          )

# %%
# Sankey
from d3blocks import D3Blocks
d3 = D3Blocks()

df = d3.import_example(data='energy')

# Set properties
d3.chord(df,
          show_side_panel=True,
          show_top_panel=False,
          dark_mode=False,
          # color_background='streamlit',
          )

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('surfspots')
d3.maps(df, filepath=r'c:/temp/test/', show_side_panel=True, dark_mode=False)

# %%
# timeseries
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('climate')
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', filepath=r'c:\temp\timeseries1.html')

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
d3.particles('D3Blocks', fontsize=60, radius=1, spacing=4, collision=0.05, mouse_radius=20, shape='square', cmap='Turbo', figsize=[900, 200])
# d3.particles('D3Blocks', spacing=8, shape='square', square_scale=1.5)

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
# Default: mainland only
d3.maps(country_names=['Zeeland', 'Overijssel'], map_name='netherlands', cmap='Set1', include_overseas=False)
# Keep overseas territories
d3.maps(map_name='France', include_overseas=False)

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
d3.maps(country_names=['Zeeland', 'Overijssel'], map_name='netherlands', cmap='Set1')
d3.maps(map_name='usa', cmap='Set1')

# %%
# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('stormofswords') # 'stormofswords'
# Create force-directed-network (without cluster labels)
html = d3.circlepacking(df)


# %% Fontsize in violin map
# Import example dataset
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

df = d3.import_example('cancer')

# Create the chart
d3.violin(x=df['labx'].values,
          y=df['age'].values,
          tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values,
          bins=50,
          fontsize_axis=10,
          fontsize=10,
          size=df['survival_months'].values/10,
          # x_order=['acc','kich', 'brca','lgg','blca','coad','ov'],
          filepath=r'c:\temp\violine.html',
          figsize=[None, None],
          df=df,
          show_side_panel=True,
          dark_mode=False
          )


#%% Scatter
import pandas as pd
import numpy as np

# Load d3blocks
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(chart='Scatter')

# Import example
df = d3.import_example('cancer')

size=(df['survival_months'].fillna(1)/10)
color=df['labx']

tooltip = df['labx'].values + ' <br> Survival: ' + df['survival_months'].astype(str).str[0:4].values
tooltip[0] = r'URL image and Image: <br><br> https://www.topdesk.com/en/wp-content/media/sites/30/SD-memes-Paper-jam-2.jpg <br> <br> With great audio too: <br><br> https://samplelib.com/mp3/sample-12s.mp3'
tooltip[1] = r'Local image: <br><br> D:\data\star-history-202596.png'
tooltip[2] = r'URL audio file: <br><br> https://samplelib.com/mp3/sample-3s.mp3'
tooltip[3] = r'local audio file: <br><br>D:\data\50_speakers_audio\Speaker_0000\Speaker_0000_00030.wav'
size[0]=30
size[1]=30
size[2]=30
size[3]=30
color[0] = 'special'
color[1] = 'special'
color[2] = 'special'
color[3] = 'special'

# Set properties
d3.scatter(df['tsneX'].values,
                       df['tsneY'].values,
                       x1=df['PC1'].values,
                       y1=df['PC2'].values,
                       size=size,
                       color=color,
                       opacity=0.5,
                       tooltip=tooltip,
                       scale=True,
                       label_radio=['tSNE','PCA'],
                       df=df,
                       show_side_panel=True,
                       show_top_panel=True,
                       dark_mode=True,
                       color_background='streamlit',
                       )

# %%
import numpy as np
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(frame=False)

# Example dataset
df = d3.import_example('socialmedia')
df = df[0:2000]
df["weight"] = np.random.randint(1, 101, size=len(df))
# d3.set_edge_properties(df)

# radialgraph
# d3.radialgraph(df, expand_all_on_load=False, edge_minmax=[0.5, 20])
# d3.node_properties['@k9hXVu2Rzmastodon.social']
# d3.node_properties['@medvjed@witter.czmastodon.social']
# d3.edge_properties
# d3.edge_properties['edge_width']
# d3.edge_properties['edge_width']

# radialgraph
html = d3.d3graph(df,
           show_side_panel=True,
           show_top_panel=True,
           # show_slider=True,
           # show_density=True,
           color_background='streamlit',
           return_html=True,
           showfig=True,
           )    

# d3.elasticgraph(df)

# # radialgraph
# d3.sankey(df)

# # radialgraph
# d3.chord(df)

# %%
# Intialize Treemap
from d3blocks import D3Blocks
d3 = D3Blocks(chart='radialgraph', frame=False)
#
# Import example
df = d3.import_example('energy')
#
# Set node properties
d3.set_node_properties(df)
#
# Set tooltip for specific nodes
d3.node_properties['Bio-conversion']['size'] = 20
d3.node_properties['Bio-conversion']['color'] = '#000000'
d3.node_properties['Bio-conversion']['tooltip'] = 'My tooltip for Bio conversion Operations'

d3.node_properties['Bio-conversion']['fontsize'] = 20
d3.node_properties['Bio-conversion']['opacity'] = 0.3
d3.node_properties['Bio-conversion']['edge_size'] = 1
d3.node_properties['Bio-conversion']['edge_color'] = '#FF0000'

# Set edge properties
d3.set_edge_properties(df)
d3.edge_properties

# Show chart
d3.show(show_bottom_panel=False,
        show_side_panel=True,
        )

# %%
# Import
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Example dataset
df = d3.import_example('energy')

# Configure radialgraph
d3.radialgraph(
    df,
    center='Solar',
    significance_test='hits_hub',   # pagerank or 'betweenness', 'closeness', 'hits_hub', 'hits_authority'
    significance_n_random=50,     # number of randomized networks
)

# %%
from d3blocks import D3Blocks

# ----------------------------------------------------------------------
# 1. Basic: focus = highest-degree node, default panels
# ----------------------------------------------------------------------
d3 = D3Blocks()
df = d3.import_example('socialmedia')
df = df[0:500]
html = d3.radialgraph(df, showfig=True, return_html=True, significance_n_random=50, significance_test='hits_hub')
print('Wrote radialgraph_energy.html (center auto = highest degree)')

# %%
# ----------------------------------------------------------------------
# 2. Explicit focus node
# ----------------------------------------------------------------------
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('socialmedia')
df = df[0:500]

d3 = D3Blocks()
html = d3.radialgraph(
    df,
    center='Solar',
    ring_spacing=80,
    auto_ring_spacing=True,
    filepath='radialgraph_solar.html',
    showfig=True,
    return_html=True,
    show_top_panel=True,
    show_side_panel=True,
    show_bottom_panel=True,
    color_background='streamlit',
)
print('Wrote radialgraph_solar.html (center=Solar)')

# %%
# ----------------------------------------------------------------------
# 3. With significance testing (PageRank null model via d3graph)
#    Note: n_random is expensive; lower it for a quick smoke test.
# ----------------------------------------------------------------------
d3 = D3Blocks()
html = d3.radialgraph(
    df,
    center='Solar',
    significance_test='pagerank',
    significance_n_random=50,   # use 1000 for real runs
    significance_alpha=0.05,
    filepath='radialgraph_significance.html',
    showfig=True,
    return_html=True,
)
print('Wrote radialgraph_significance.html (Significance radio uses node_proba)')

# %%
# ----------------------------------------------------------------------
# 4. Hide panels / light mode
# ----------------------------------------------------------------------
d3 = D3Blocks()
html = d3.radialgraph(
    df,
    center='Solar',
    show_stats_panel=False,
    show_node_panel=False,
    dark_mode=False,
    background_color='#ffffff',
    filepath='radialgraph_minimal.html',
    showfig=True,
    return_html=True,
)
print('Wrote radialgraph_minimal.html (minimal chrome, light theme)')


# %%
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks()

# Load example data
df = d3.import_example('socialmedia')
# Slice first 10000 rows
df = df[0:2000]
df['weight'] = np.random.randint(1, 11, size=df.shape[0])

# Show graph with custom specific settings
d3.d3graph(df, 
           dark_mode=True,
           show_density=True,
           show_slider=True,
           show_side_panel=True,
           )

adjmat = d3.vec2adjmat(df['source'], df['target'], df['weight'])
node_stats = d3.D3graph.network_statistic(adjmat, 'betweenness')

node_stats = d3.D3graph.network_statistic(adjmat, 'closeness')
node_stats = d3.D3graph.network_statistic(adjmat, 'degree')
node_stats = d3.D3graph.network_statistic(adjmat, 'hits_authority')
node_stats = d3.D3graph.network_statistic(adjmat, 'hits_hub')
node_stats = d3.D3graph.network_statistic(adjmat, 'pagerank')

# %%
# Import library
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy')

# Create network graph
d3.elasticgraph(df)

# %%
import pandas as pd
from d3blocks import D3Blocks

# Degree-focused graph
# X connects to many nodes with strong weights → highest degree centrality
df = pd.DataFrame({
    'source': ['X','X','X','X','X','A','B','C'],
    'target': ['A','B','C','D','E','F','G','H'],
    'weight': [5,4,3,2,1,1,1,1]
})

# Most important node for Degree Centrality: X

d3 = D3Blocks()
d3.d3graph(df, filepath='degree_graph.html', show_side_panel=False)

# Compute stats
adjmat = d3.vec2adjmat(df['source'], df['target'], df['weight'])
node_stats = d3.D3graph.network_statistic(adjmat, 'degree')

# %%


from d3blocks import D3Blocks
#
# Initialize
d3 = D3Blocks()
#
# Import example
df = d3.import_example('energy') # 'bigbang', 'stormofswords'
#
# Create network using default
d3.d3graph(df, filepath='d3graph.html')
#
# Change scaler
d3.d3graph(df, scaler='minmax')
#
# Change node properties
d3.D3graph.set_node_properties(color=None)
d3.D3graph.node_properties['Solar']['size']=30
d3.D3graph.node_properties['Solar']['color']='#FF0000'
d3.D3graph.node_properties['Solar']['edge_color']='#000000'
d3.D3graph.node_properties['Solar']['edge_size']=5
d3.D3graph.node_properties['Solar']['label']='this is a long test'
# d3.D3graph.show(filepath=r'D:\REPOS\erdogant.github.io\docs\d3blocks\d3graph_example1.html')
#
# Change edge properties
d3.D3graph.set_edge_properties(directed=True, marker_end='arrow')
# d3.D3graph.show(filepath=r'D:\REPOS\erdogant.github.io\docs\d3blocks\d3graph_example2.html')
#
# Node properties
d3.D3graph.node_properties
#
# Node properties
d3.D3graph.edge_properties
#
# After making changes, show the graph again using show()
# d3.D3graph.show(filepath=r'D:\REPOS\erdogant.github.io\docs\d3blocks\d3graph_example3.html')


# %%
from d3blocks import D3Blocks
import pandas as pd

# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy') # 'stormofswords'

# adjmat = vec2adjmat(source=df['source'], target=df['target'], weight=df['weight'])

# Create force-directed-network (without cluster labels)
# d3.elasticgraph(df, filepath='Elasticgraph.html', showfig=False)
# d3.elasticgraph(df, filepath='Elasticgraph.html', collision=0.8, charge=1500, size=4, hull_offset=10, showfig=True)
d3.elasticgraph(df)

# Set all colors to the same color
# d3.Elasticgraph.D3graph.set_node_properties(fontcolor='#000000')

d3.Elasticgraph.D3graph.node_properties
d3.Elasticgraph.D3graph.node_properties['Wind']
d3.Elasticgraph.D3graph.node_properties['Wind']['size']=15
d3.Elasticgraph.D3graph.node_properties['Wind']['edge_color']='#FFFFFF'
d3.Elasticgraph.D3graph.node_properties['Wind']['edge_size']=5
d3.Elasticgraph.D3graph.node_properties['Wind']['fontsize']=20
d3.Elasticgraph.D3graph.node_properties['Wind']['fontcolor']='#000000'
d3.Elasticgraph.D3graph.node_properties['Wind']['group']='new group'

# Create new group label
d3.Elasticgraph.D3graph.node_properties['Wave']['size']=8
d3.Elasticgraph.D3graph.node_properties['Wave']['group']='new group'
d3.Elasticgraph.D3graph.node_properties['Wave']['fontcolor']='#000000'

d3.Elasticgraph.D3graph.node_properties['Coal']['size']=10
d3.Elasticgraph.D3graph.node_properties['Biomass_imports']['size']=1

# Set edge properties
d3.Elasticgraph.D3graph.edge_properties
d3.Elasticgraph.D3graph.edge_properties[('Wind', 'Electricity_grid')]['label']='TEST'
#
# Show elasticgraph
d3.Elasticgraph.show()

# %%
from d3blocks import D3Blocks
import pandas as pd

# Initialize
d3 = D3Blocks()
df = d3.import_example('socialmedia') # 'stormofswords'

# df = pd.read_csv('https://github.com/d3blocks/d3blocks/files/11995798/Df.csv', sep=',', index_col=False)
# del df['Unnamed: 0']
df = df[0:1000]


d3.elasticgraph(df, filepath='Elasticgraph.html', collision=0.1, charge=2000, size=4, hull_offset=15, showfig=False)
d3.Elasticgraph.show(figsize=[2500, 2500])


# %% Force directed clustered graphs
# Load library
from d3blocks import D3Blocks
#
# Initialize
d3 = D3Blocks()
#
# Import example
df = d3.import_example('energy') # 'stormofswords'
#
# Create force-directed-network (without cluster labels)
d3.elasticgraph(df, figsize=[800, 700], collision=1, charge=3000)
#
# Show elasticgraph
d3.Elasticgraph.show()
# Show original graph with the same properties
d3.Elasticgraph.D3graph.show()
#
# Add cluster labels (no need to do it again because it is the default)
# d3.Elasticgraph.set_node_properties(color=None)
#
# After making changes, show the graph again using show()
d3.Elasticgraph.show()
# Show original graph
d3.Elasticgraph.D3graph.show()
#
# Node properties
# d3.Elasticgraph.D3graph.node_properties
#
# Node properties
# d3.Elasticgraph.D3graph.edge_properties


# %% issue 48
# https://github.com/d3blocks/d3blocks/issues/48
import pandas as pd
# Load library
from d3blocks import D3Blocks

# df = pd.read_csv(r'C:\temp\sample1.csv')

# Initialize
d3 = D3Blocks(chart='tree', frame=False)
# Import example
df = d3.import_example('energy')

# Set node properties
d3.set_node_properties(df)
# Set node properties
d3.set_edge_properties(df)

# Show chart
# d3.show(hierarchy=[1, 2, 3, 4, 5, 6, 7, 8], filepath=r'c:\temp\tree.html')
d3.show(filepath=r'c:\temp\tree.html', margin = {"top": 20, "right": 80, "bottom": 20, "left": 60},
        link_length=120,
        font={'size':20},
        dark_mode=True,
        show_side_panel=True,
        )


#%%
# MOVINGBUBBLES
import numpy as np
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
df['int var'] = np.random.randint(1, 18, size=df.shape[0])
df['float var'] = np.random.random(size=df.shape[0])

d3.movingbubbles(df, size=df['int var'], opacity=df['float var'], stroke='#ffffff')

# %% Issue 45
from d3blocks import D3Blocks
d3 = D3Blocks()
d3=D3Blocks(chart='Sankey', frame = False, support = False)
# Sankey
df = d3.import_example(data='energy')

d3.set_node_properties(df, ordering = "ascending")
d3.set_edge_properties(df, color='target', opacity='target', ordering = "ascending")
# filename =  f"test.html"
# html = d3.show(filepath = filename)
html = d3.show()

# %% issue 49
# https://github.com/d3blocks/d3blocks/issues/49
# Treemap
import pandas as pd
import numpy as np

from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='treemap', frame=False)
# Import example
df = d3.import_example('energy')

# Set node properties
d3.set_node_properties(df)

# Set specific properties
d3.node_properties['Bio-conversion']['tooltip'] = 'Title: Bio conversion Operations'
d3.node_properties.get('Losses')['tooltip'] = 'losses tooltip'

# Set edge properties
d3.set_edge_properties(df)

# Show chart
d3.show(filepath=r'c:\temp\treemap.html')


# %%
# Load d3blocks
from d3blocks import D3Blocks
#
# Initialize
d3 = D3Blocks(chart='Chord', frame=False)
#
# Import example
df = d3.import_example('energy')
#
# Node properties
d3.set_node_properties(df, opacity=0.9, cmap='tab20')
d3.set_edge_properties(df, color='source', opacity='source')
#
# Show the chart
d3.show()
#
# Make some edits to highlight the Nuclear node
# d3.node_properties
# d3.node_properties.get('Nuclear')['color']='#ff0000'
# d3.node_properties.get('Nuclear')['opacity']=1
# # Show the chart
# #
# d3.show()

# Make edits to highlight the Nuclear Edge
# d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'color'] = '#ff0000'
# d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'opacity'] = 0.8
# d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'weight'] = 1000
# #
# # Show the chart
# d3.show()

# %%

# Load d3blocks
from d3blocks import D3Blocks
#
# Initialize
d3 = D3Blocks(chart='Radialgraph', frame=False)
#
# Import example
df = d3.import_example('energy')
#
# Node properties
d3.set_node_properties(df, opacity=0.2, cmap='tab20')
d3.set_edge_properties(df, color='source', opacity='source')
#
# Show the chart
d3.show()
#
# Make some edits to highlight the Nuclear node
# d3.node_properties
d3.node_properties.get('Nuclear')['color']='#ff0000'
d3.node_properties.get('Nuclear')['opacity']=1
# Show the chart
#
d3.show()

# Make edits to highlight the Nuclear Edge
d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'color'] = '#ff0000'
d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'opacity'] = 0.8
d3.edge_properties.loc[(d3.edge_properties['source'] == 'Nuclear') & (d3.edge_properties['target'] == 'Thermal generation'), 'weight'] = 1000
#
# Show the chart
d3.show()



# %%
from d3blocks import D3Blocks
d3 = D3Blocks()

# Sankey
sankey_table = d3.import_example(data='energy')
# Sort the Sankey table by 'source'
sankey_table.sort_values(by='source', inplace=True)

# Create a D3Blocks Sankey chart
d3 = D3Blocks(chart='Sankey', frame=True)
d3.config['figsize'] = [1200, 800]
d3.config['fontsize'] = 20

# Node properties
sankey_table['source'] = sankey_table['source'].astype(str)
sankey_table['target'] = sankey_table['target'].astype(str)
sankey_table['weight'] = sankey_table['weight'].astype(str)
d3.set_node_properties(sankey_table)

# Edge properties
d3.set_edge_properties(sankey_table, color='target', opacity='target')
d3.show()

# %%

# Initialize
from d3blocks import D3Blocks
# Sankey chart
d3 = D3Blocks(chart='Sankey', frame=True)
# Get example data
df = d3.import_example(data='energy')
# Create chart
html = d3.sankey(df,
                 fontsize=20,
                 color={'Nuclear': '#FF0000',
                        'Wind':'#FF0000',
                        'Electricity grid':'#7FFFD4',
                        'Bio-conversion':'#000000',
                        'Industry': '#000000'},
                 filepath=r'c:/temp/sankey.html'
                 )


# %%
from d3blocks import D3Blocks
d3 = D3Blocks()

# Sankey
df = d3.import_example(data='energy')
html = d3.sankey(df, fontsize=20)

d3.node_properties


# %% issue 45
# https://github.com/d3blocks/d3blocks/issues/45
from d3blocks import D3Blocks
d3 = D3Blocks()

# Sankey
df = d3.import_example(data='energy')
html = d3.sankey(df, filepath=r'c:\temp\sankey.html', fontsize=12)
html = d3.sankey(df, filepath=None, fontsize=12)
html = d3.sankey(df, filepath=None, fontsize=12, return_html=True)


# %% Save functionality
from d3blocks import D3Blocks
d3 = D3Blocks(support=False)

# Violin
df = d3.import_example('cancer')
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=r'c:\temp\violin1.html')
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=r'c:\temp\violin2.html', save_button=False)
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=r'c:\temp\violin3.html', save_button=True)
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=r'c:\temp\violin3.html', return_html=True)

# Treemap
df = d3.import_example(data='energy')
html = d3.treemap(df, filepath=r'c:\temp\treemap1.html')

# Tree
df = d3.import_example(data='energy')
html = d3.treemap(df)
html = d3.tree(df, save_button=False)
html = d3.tree(df, save_button=True)
html = d3.tree(df, return_html=True, filepath=None)

# Timeseries
df = d3.import_example('climate')
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', filepath=r'c:\temp\timeseries1.html')
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', filepath=r'c:\temp\timeseries1.html', save_button=False)
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', filepath=r'c:\temp\timeseries1.html', save_button=True)
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', filepath=r'c:\temp\timeseries1.html', return_html=True)

# Scatter
df = d3.import_example('cancer')
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, c_gradient='opaque', color=df['labx'].values, stroke='#000000')
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, c_gradient='opaque', color=df['labx'].values, stroke='#000000', save_button=False)
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, c_gradient='opaque', color=df['labx'].values, stroke='#000000', save_button=True)

# Sankey
df = d3.import_example(data='energy')
html = d3.sankey(df, filepath=r'c:\temp\sankey.html')
html = d3.sankey(df, filepath=r'c:\temp\sankey.html', save_button=False)
html = d3.sankey(df, filepath=r'c:\temp\sankey.html', save_button=True)

# particles
df = d3.import_example('energy')
from d3blocks import D3Blocks
d3 = D3Blocks(support=False)
html = d3.particles('D3blocks', save_button=False)
html = d3.particles('D3blocks', save_button=True)

# MOVINGBUBBLES
from d3blocks import D3Blocks
d3 = D3Blocks()
# df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
d3.movingbubbles(df, size=5, filepath='c://temp/movingbubbles.html')
d3.movingbubbles(df, size=5, filepath='c://temp/movingbubbles.html', save_button=False)
d3.movingbubbles(df, size=5, filepath='c://temp/movingbubbles.html', save_button=True)

# maps
df = d3.import_example('surfspots')
# df = df.iloc[0:100,:]
html = d3.maps(df, filepath='c://temp//maps.html', color=df['label'].values, cmap='Set2')
html = d3.maps(df, filepath='c://temp//maps.html', color=df['label'].values, cmap='Set2', save_button=False)
html = d3.maps(df, filepath='c://temp//maps.html', color=df['label'].values, cmap='Set2', save_button=True)


# Imageslider
from d3blocks import D3Blocks
d3 = D3Blocks()
img_before, img_after = d3.import_example('southern_nebula_internet')
html = d3.imageslider(img_before, img_after, filepath=r'c:/temp/imageslider2.html')

# Matrix
df = pd.DataFrame(np.random.randint(0, 10, size=(6, 20)))
d3.matrix(df, cmap='interpolateGreens')
d3.matrix(df, cmap='interpolateGreens', save_button=False)
d3.matrix(df, cmap='interpolateGreens', save_button=True)

# Heatmap
df = d3.import_example('bigbang')
d3.heatmap(df, filepath=r'c:/temp/chord1.html', color=[1,1,1,2,2,2,2], cmap='Set1')
d3.heatmap(df, filepath=r'c:/temp/chord2.html', color=[1,1,1,2,2,2,2], cmap='Set1', save_button=False)
d3.heatmap(df, filepath=r'c:/temp/chord3.html', color=[1,1,1,2,2,2,2], cmap='Set1', save_button=True)

# Chord
df = d3.import_example('energy')
d3.chord(df, filepath=r'c:/temp/chord1.html')
d3.chord(df, filepath=r'c:/temp/chord1.html', save_button=False)
d3.chord(df, filepath=r'c:/temp/chord2.html', save_button=True)

# Circlepacking
html = d3.circlepacking(df, filepath='c://temp//circlepacking1.html')
html = d3.circlepacking(df, filepath='c://temp//circlepacking1.html', save_button=False)
html = d3.circlepacking(df, filepath='c://temp//circlepacking2.html', save_button=True)


# %% Chord ORdering of labels
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy')
d3.chord(df, filepath=r'c:/temp/chord.html', arrowhead=-1, save_button=False)

# %% Chord ORdering of labels
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks(verbose=10, support='text')

# Import example
df = d3.import_example('energy')
d3.chord(df, filepath=r'c:/temp/chord.html', ordering=np.sort(np.unique(df['source'].values)))
d3.chord(df, filepath=r'c:/temp/chord.html', ordering=['Bio-conversion', 'Liquid','Tidal', 'Electricity grid'])
d3.chord(df, filepath=r'c:/temp/chord.html', ordering='ascending')
d3.chord(df, filepath=r'c:/temp/chord.html', ordering='descending')


# %%

from d3blocks import D3Blocks
d3 = D3Blocks(chart='Sankey', frame=True)

df = d3.import_example(data='energy')
html = d3.sankey(df, filepath=r'c:\temp\sankey.html')
html = d3.sankey(df, filepath=r'c:\temp\sankey.html', color=None)

# Initialize
from d3blocks import D3Blocks
# Sankey chart
d3 = D3Blocks(chart='Sankey', frame=True)
# Get example data
df = d3.import_example(data='energy')
# Create chart
html = d3.sankey(df,
                 color={'Nuclear': '#FF0000',
                        'Wind':'#FF0000',
                        'Electricity grid':'#7FFFD4',
                        'Bio-conversion':'#000000',
                        'Industry': '#000000'})

# Initialize
from d3blocks import D3Blocks
# Sankey chart
d3 = D3Blocks(chart='Sankey', frame=True)
# Get example data
df = d3.import_example(data='energy')
# Set node properties
d3.set_node_properties(df,
                       color={'Nuclear': '#FF0000',
                              'Wind':'#FF0000',
                              'Electricity grid':'#7FFFD4',
                              'Bio-conversion':'#000000',
                              'Industry': '#000000'})
# Set edge properties
d3.set_edge_properties(df, color='target', opacity='target')
d3.show(filepath=r'c:\temp\sankey.html')



# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('surfspots')
df = df.iloc[0:100,:]
# Defaults
# html = d3.maps(df, filepath='c://temp//maps.html')
html = d3.maps(df, filepath='c://temp//maps1.html', color=df['label'].values, cmap='Set2')

# Customize a bit
html = d3.maps(df,
               color=df['label'].values,
               filepath='c://temp//maps2.html',
               cmap='Set2',
               countries = {'World': {'color':'#D3D3D3', 'opacity': 0.8, 'line': 'none', 'linewidth': 0.1},
                            'Netherlands': {'color': '#000FFF', 'opacity': 0.5, 'line': 'none', 'linewidth': 1},
                            'France': {'color': '#FFA500', 'opacity': 1, 'line': 'dashed', 'linewidth': 2},
                            'Australia': {'color': '#008000', 'opacity': 0.3, 'line': 'dashed', 'linewidth': 5},
                            })

# Few countries
html = d3.maps(df,
               filepath='c://temp//maps3.html',
               countries = {'Netherlands': {'color': '#000FFF', 'opacity': 0.8, 'line': 'dashed', 'linewidth': 1},
                            'Australia': {'opacity': 1, 'line': 'dashed', 'linewidth': 1},
                            })

# %%
# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='maps', frame=False)
# Import example
df = d3.import_example('surfspots', overwrite=True)

# Set node properties
d3.set_node_properties(df)
d3.node_properties

# Set edge properties
d3.set_edge_properties({'Australia': {'color': '#008000', 'opacity': 0.3, 'line': 'dashed', 'linewidth': 5},
                        'Netherlands': {'color': '#000FFF', 'line': 'dashed'},
                        })
d3.edge_properties

# Show chart
d3.show(filepath=r'c:\temp\maps.html')



# %%
from d3blocks import D3Blocks, convert_flare2source_target
filepath=r'c:\\Users\\playground\\Downloads\\flare-2 (2).json'
df = convert_flare2source_target(filepath)
# df['weight']=1
# df=df.iloc[0:10:]

from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')
html = d3.circlepacking(df, filepath='c://temp//circlepacking.html', size='sum')
d3.node_properties

# html = d3.treemap(df)
# html = d3.tree(df)
# html = d3.sankey(df)

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')

html = d3.circlepacking(df, filepath='c://temp//circlepacking.html', font={'size': 16}, zoom='click', figsize=[900, 1900])
# html = d3.treemap(df, filepath='c://temp//treemap.html', show_side_panel=True, dark_mode=True, value='count')
# html = d3.tree(df, filepath='c://temp//tree.html')
# html = d3.sankey(df)
# html = d3.chord(df)

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()

# Load example data
df = d3.import_example('energy')
html = d3.circlepacking(df, filepath='c://temp//circlepacking1.html', save_button=True)
html = d3.sankey(df, filepath=r'c:\temp\sankey.html')

# %%
from d3blocks import D3Blocks
d3 = D3Blocks()

# Load example data
df = d3.import_example('energy')

html = d3.circlepacking(df,
                        speed = 750,
                        border = {'color': '#FFFFFF', 'width': 1.5, 'fill': '#FFFFFF', "padding": 5},
                        font = {'size': 20, 'color': '#000000', 'type': 'Source Serif Pro', 'outlinecolor': '#FFFFFF'},
                        filepath='c://temp//circlepacking.html',
                      )


# %%
# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Load stormofswords data sets
df = d3.import_example(data='energy')

# Create the network graph
d3.d3graph(df, cmap='Set2', dark_mode=False, background_color='#FFF000', show_side_panel=True, showfig=True)
# Extract the node colors from the network graph.
# node_colors = d3.D3graph.node_properties

# %%

# https://observablehq.com/@d3/zoomable-circle-packing
# https://observablehq.com/@mkfreeman/baby-name-circle-packing

import pandas as pd
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')
# df = pd.DataFrame({'source': ['A','A','B'], 'target': ['C','D','E'], 'weight': [1,1,1]})
html = d3.circlepacking(df, filepath='c://temp//circlepacking.html')

html = d3.circlepacking(df,
                      speed=1500,
                      zoom=20,
                      size=1000,
                      filepath='c://temp//circlepacking.html',
                      border={'color': '#FFFFFF', 'width': 1.5, 'fill': '#FFFFFF', "padding": 2},
                      overwrite=True,
                      )

html = d3.tree(df, filepath='c://temp//tree.html')
html = d3.treemap(df, filepath='c://temp//treemap.html')


# %%
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('bigbang')
d3.d3graph(df)
d3.circlepacking(df)

# %%

# Initialize
from d3blocks import D3Blocks
d3 = D3Blocks()
#
# Load example data
df = d3.import_example('bigbang')
#
# Plot
d3.heatmap(df, color=[1,1,1,2,2,2,2], cmap='Set1')
d3.node_properties

# Color on hex
d3.heatmap(df, color=['#FFF000', '#FFF000', '#FFF000', '#000FFF' , '#000FFF', '#000FFF', '#000FFF'])
d3.node_properties

# %%
# Load library
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Load stormofswords data sets
df = d3.import_example(data='energy')

# Create network graph
d3.d3graph(df, charge=800, collision=2, showfig=True)
# d3.elasticgraph(df, charge=800, collision=2, scaler='zscore')
# Extract the node colors from the network graph.
node_colors = d3.D3graph.node_properties

# Initialize
d3 = D3Blocks()
# Create the heatmap but do not show it yet because we first need to adjust the colors
d3.heatmap(df, showfig=False)
# Update the colors of the network graph to be consistent with the colors
d3.node_properties

for i, label in enumerate(d3.node_properties['label']):
    if node_colors.get(label) is not None:
        d3.node_properties['color'].iloc[i] = node_colors.get(label)['color']

d3.show(showfig=True, figsize=[600, 600], filepath='c:/temp/heatmap.html', fontsize=10, scaler='zscore')

# Initialize
d3 = D3Blocks()
# Create sankey graph
d3.sankey(df, filepath='c:/temp/sankey.html', showfig=True)


# %%
# d3.heatmap(df, color='cluster', showfig=True, cluster_params = {'min_clust': 5, 'max_clust': 25, 'normalize': True}, cmap='Set2')
# d3.heatmap(df, color=[0, 0, 0, 1, 1, 1, 2, 2, 2], showfig=True, filepath='c:/temp/heatmap.html')

# Load library
from d3blocks import D3Blocks
# Initialize
# df = d3.import_example('energy')
# df = d3.import_example('stormofswords')
# df = d3.import_example('bigbang')

# Initialize
d3 = D3Blocks()
# Import example
# df = d3.import_example('bigbang')
# df = d3.import_example('stormofswords')
df = d3.import_example('energy')
adjmat = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)

# d3.heatmap(df, filepath='c:/temp/heatmap.html', classlabel=[1,1,1,2,2,2,3])
d3.heatmap(adjmat, filepath='c:/temp/heatmap.html', color='cluster', stroke='red', figsize=(600, 600),
           cluster_params={'min_clust': 8, 'max_clust': 25, 'normalize': True, 'plot':True})

d3.d3graph(df, filepath='c:/temp/d3graph.html', showfig=True)
# Transform DataFrame to dictionary
# label_color_dict = d3.node_properties[['label', 'color']].set_index('label')['color'].to_dict()

d3.chord(df, filepath='c:/temp/chord.html', showfig=True)

d3.sankey(df, filepath='c:/temp/sankey.html', showfig=True)

d3.heatmap(df, filepath='heatmap.html')
# d3 = D3Blocks(chart='Sankey', frame=True)
# d3.set_node_properties(df)
# d3.node_properties
# d3.set_edge_properties(df, color='target', opacity='target')
# d3.edge_properties
# d3.show()



# %% Tree with custom properties

# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='tree', frame=False)
# Import example
df = d3.import_example('energy')

# Set node properties
d3.set_node_properties(df)

# Set specific properties
d3.node_properties['Bio-conversion']['size'] = 30
d3.node_properties['Bio-conversion']['color'] = '#000000'
d3.node_properties['Bio-conversion']['edge_color'] = '#00FFFF'
d3.node_properties['Bio-conversion']['edge_size'] = 5
d3.node_properties['Bio-conversion']['opacity'] = 0.4
d3.node_properties['Bio-conversion']['tooltip'] = 'Title: P Operations<br><img src="https://source.unsplash.com/collection/385548/150x100">'

# Set properties for Losses
d3.node_properties.get('Losses')['color'] = '#FF0000'
d3.node_properties.get('Losses')['size'] = 15
d3.node_properties.get('Losses')['tooltip'] = ''
# Set properties for Agriculture
d3.node_properties.get('Agriculture')['color'] = '#00FFFF'
d3.node_properties.get('Agriculture')['size'] = 5
d3.node_properties.get('Agriculture')['edge_color'] = '#89CFF0'
d3.node_properties.get('Agriculture')['edge_size'] = 3
d3.node_properties.get('Agriculture')['opacity'] = 0.7

# Set edge properties
d3.set_edge_properties(df)

# Show chart
d3.show(hierarchy=[1, 2, 3, 4, 5, 6, 7, 8], filepath=r'c:\temp\tree.html')

# %% Tree with defaults
# Import library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(verbose='info', chart='tree')
# Import example
df = d3.import_example('energy')
# Create tree
html = d3.tree(df, filepath=r'c:\temp\tree.html', hierarchy=[1, 2, 3, 4, 5, 6, 7, 8])

# %% Issue
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

df = d3.import_example(data='energy')

d3.d3graph(df, filepath='d3graph.html', showfig=False)

# Set edge properties
d3.D3graph.set_edge_properties(minmax_distance=[50, 100])
d3.D3graph.set_node_properties(color='cluster')

# Plot
d3.D3graph.show()


# %%
# Scatter
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('cancer')
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, c_gradient='opaque', color=df['labx'].values, stroke='#000000', df=df)

# %%
import pandas as pd
import numpy as np
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(support='text')

# Import example
df = d3.import_example('energy')
html = d3.chord(df, filepath=r'c:/temp/chord.html')


# Import example
df = d3.import_example('stormofswords')
df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)
d3.heatmap(df, color='cluster', stroke='red')

df = pd.DataFrame(np.random.randint(0, 10, size=(6, 20)))
d3.matrix(df, cmap='interpolateGreens')

df = d3.import_example('energy')
html = d3.particles('D3blocks')

df = d3.import_example(data='energy')
d3.sankey(df, link={"color":"source-target"})

df = d3.import_example('cancer')
html = d3.scatter(df['tsneX'].values, df['tsneY'].values)

df = d3.import_example('climate')
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d')

df = d3.import_example('energy')
html = d3.treemap(df)

df = d3.import_example('cancer')
html = d3.violin(x=df['labx'].values, y=df['age'].values)

# %%
# group by source and target, and count occurrences
# counts = dfnew.groupby(['source', 'target']).count()
# add weight column with count values
# counts['weight'] = counts['weight']
# reset index to make columns from groupby into columns of the dataframe
# counts = counts.reset_index()


# %% Treemap
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(verbose='info')
# Import example
# df = d3.import_example('animals')
df = d3.import_example('energy')
# df = d3.import_example('stormofswords')
# df = d3.import_example('bigbang')
# Create treemap
html = d3.treemap(df, notebook=False, filepath=None)
# html = d3.treemap(df, notebook=False, filepath=r'c:\temp\treemap.html', figsize=[1400, 800], font={'size':8}, border={'color': '#000000', 'width': 1})
# html = d3.treemap(df, notebook=False, filepath=r'c:\temp\treemap.html', figsize=[None, None], font={'size':8}, border={'color': '#000000', 'width': 1})




# %% VIOLIN - EXAMPLE
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Import example dataset
df = d3.import_example('cancer')

# Set some input variables.
tooltip = df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values
fontsize = df['survival_months'].values/10

# Create the chart
d3.violin(x=df['labx'].values,
          y=df['age'].values,
          fontsize=fontsize,
          tooltip=tooltip,
          bins=50,
          size=df['survival_months'].values/10,
          x_order=['acc','kich', 'brca','lgg','blca','coad','ov'],
          filepath=r'c:\temp\violine.html', figsize=[900, None])


from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='Violin', frame=True)
# Import example
df = d3.import_example('cancer')
# Edge properties
tooltip = df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values
d3.set_edge_properties(x=df['labx'].values,
                        y=df['age'].values,
                        fontsize=16,
                        tooltip=tooltip,
                        size=df['survival_months'].values/10,
                        x_order=['acc','kich', 'brca','lgg','blca','coad','ov'],
                        filepath='violine_demo.html')
# d3.edge_properties
d3.show(filepath='c://temp//violin1.html')


# %%
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(verbose=10)
# Import example
df = d3.import_example('energy')
html = d3.chord(df, filepath=None, notebook=True)

# Link settings
# d3.chord(df, filepath=None, color='target', showfig=False)
# html = d3.chord(df, filepath=None, showfig=True)


d3.chord(df, filepath=r'c:\temp\chord\chord.html', color='target', notebook=False)


# %% Movingbubbles - Make manual dataset to test the working

# This is an example to demonstrate standardize='samplewise'.
# 

import pandas as pd
from d3blocks import D3Blocks
d3 = D3Blocks()

df1 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df1['datetime'] = ['01-01-2000 00:00:00',
                   '01-01-2000 00:05:00',
                   '01-01-2000 00:10:00',
                   '01-01-2000 00:15:00',
                   '01-01-2000 00:20:00',
                   '01-01-2000 00:25:00']
df1['sample_id'] = [1, 1, 1, 1, 1, 1]
df1['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

df2 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df2['datetime'] = ['01-01-2000 00:00:00',
                   '01-01-2000 00:10:00',
                   '01-01-2000 00:15:00',
                   '01-01-2000 00:20:00',
                   '01-01-2000 00:25:00',
                   '01-01-2000 00:30:00']
df2['sample_id'] = [2, 2, 2, 2, 2, 2]
df2['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

df3 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df3['datetime'] = ['01-01-2000 01:00:00',
                   '01-01-2000 01:15:00',
                   '01-01-2000 01:20:00',
                   '01-01-2000 01:25:00',
                   '01-01-2000 01:30:00',
                   '01-01-2000 01:35:00']
df3['sample_id'] = [3, 3, 3, 3, 3, 3]
df3['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

# Concatenate the dataframes
df = pd.concat([df1, df2, df3], axis=0)

print(df)
#               datetime  sample_id     state
# 0  01-01-2000 00:00:00          1      home
# 1  01-01-2000 00:05:00          1    school
# 2  01-01-2000 00:10:00          1      work
# 3  01-01-2000 00:15:00          1    eating
# 4  01-01-2000 00:20:00          1    coffee
# 5  01-01-2000 00:25:00          1  sleeping
# 
# 0  01-01-2000 00:00:00          2      home
# 1  01-01-2000 00:10:00          2    school
# 2  01-01-2000 00:15:00          2      work
# 3  01-01-2000 00:20:00          2    eating
# 4  01-01-2000 00:25:00          2    coffee
# 5  01-01-2000 00:30:00          2  sleeping
# 
# 0  12-12-2000 00:00:00          3      home
# 1  12-12-2000 00:15:00          3    school
# 2  12-12-2000 00:20:00          3      work
# 3  12-12-2000 00:25:00          3    eating
# 4  12-12-2000 00:30:00          3    coffee
# 5  12-12-2000 00:35:00          3  sleeping

# standardize the time per sample id and make the starting-point the same
# df = d3.standardize(df, sample_id='sample_id', datetime='datetime')

# # Compute delta (this is automatically done if not seen in datafame available)
# df = d3.compute_time_delta(df, sample_id='sample_id', datetime='datetime', state='state')

# Notes that are shown between two time points.
time_notes = [{"start_minute": 1, "stop_minute": 5, "note": "In the first 5 minutes, nothing will happen and every entity is waiting in it's current state."}]
time_notes.append({"start_minute": 6, "stop_minute": 10, "note": "The first entity will move to school. The rest is still at home."})
time_notes.append({"start_minute": 11, "stop_minute": 15, "note": "The first entity will move to work and the second entity to school. There is still one at home."})
time_notes.append({"start_minute": 16, "stop_minute": 40, "note": "From this point, the entities will move behind each other towards threir final destination: sleeping."})


# df['size']=4
# df['size'][df['sample_id']==1]=10
# df['size'][df['sample_id']==3]=40
size = {1: 60, 2: 40, 3: 10}
color = {1: '#000000', 2: '#000FFF', 3: '#FFF000'}

# Make the moving bubbles
d3.movingbubbles(df, 
                 datetime='datetime',
                 state='state',
                 sample_id='sample_id',
                 size=size,
                 color=color,
                 color_method='node',
                 timedelta='minutes',
                 speed={"stop": 0, "slow": 1000, "medium": 100, "fast": 10},
                 time_notes=time_notes,
                 filepath=r'c:\temp\movingbubbles.html',
                 cmap='Set2',
                 # standardize='minimum',
                  standardize='samplewise',
                 # standardize='relative',
                 )

df1=d3.edge_properties


# %% Moving bubbles
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='movingbubbles', frame=False)
# Import example
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")

# Add node size and adjust for some sample_ids
# df['size']=4
# df['size'][df['sample_id']==1]=20
# df['size'][df['sample_id']==3]=40

# size = {1: 20, 3: 40}
# color = {1: '#000000', 3: '#000FFF'}
size = {1: 20}
color = {1: '#FF0000'}

# Node properties
d3.set_node_properties(labels=df['state'])
# d3.node_properties
d3.node_properties.get('Sleeping')['color'] = '#000000'
# d3.node_properties
d3.set_edge_properties(df, size=size, color=color)
# d3.edge_properties
# Show
d3.show(color_method='node', filepath=r'c:\temp\movingbubbles1.html', title='Movingbubbles with adjusted configurations.')
d3.show(standardize='samplewise', color_method='node', filepath=r'c:\temp\movingbubbles2.html', title='Movingbubbles with adjusted configurations.')
d3.show(standardize='sequential', color_method='node', filepath=r'c:\temp\movingbubbles3.html', title='Movingbubbles with adjusted configurations.')



df1 = d3.edge_properties
# or

from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(frame=False)
# Import example
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")

# Show with size=5
d3.movingbubbles(df, size=5, filepath='c://temp/movingbubbles.html')

# Set node size for specifiek sample_id
size = {17: 20, 8: 40}
d3.movingbubbles(df, size=size, filepath='c://temp/movingbubbles.html')


# %%
from d3blocks import D3Blocks

d3 = D3Blocks(chart='Sankey', frame=True)
df = d3.import_example(data='energy')
d3.set_node_properties(df)
d3.set_edge_properties(df, color='target', opacity='target')
d3.show()


d3 = D3Blocks()
df = d3.import_example(data='energy')
d3.sankey(df, filepath='sankey.html', link={"color":"source-target"})
d3.show()




# %% Matrix
import pandas as pd
import numpy as np
from d3blocks import D3Blocks
d3 = D3Blocks()
df = pd.DataFrame(np.random.randint(0, 10, size=(6, 20)))
d3.matrix(df, filepath='c:/temp/matrix/matrix.html', cmap='interpolateGreens')

from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('stormofswords')
df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)
d3.matrix(df, filepath='c:/temp/matrix/matrix.html', cmap='interpolateGreens', vmax=20, figsize=[1000, 800])

# %% Heatmap
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Import example
# df = d3.import_example('bigbang')
df = d3.import_example('stormofswords')
# df = d3.import_example('energy')
df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)

# d3.heatmap(df, filepath='c:/temp/heatmap.html', classlabel=[1,1,1,2,2,2,3])
d3.heatmap(df, filepath='c:/temp/heatmap.html', stroke='red')
# html = d3.heatmap(df, filepath=None, notebook=False)
# d3.heatmap(df, notebook=True)


# %% Notebook examples

# Violin
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('cancer')
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=None, notebook=False)
assert html is not None
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath=None, notebook=True)
assert html is None
html = d3.violin(x=df['labx'].values, y=df['age'].values, filepath='./test.html', notebook=False)
assert html is None


# Timeseries
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('climate')
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d %H:%M:%S', filepath=None, notebook=False)
assert html is not None
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d %H:%M:%S', filepath=None, notebook=True)
assert html is None
html = d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d %H:%M:%S', filepath='./test.html', notebook=False)
assert html is None

# Scatter
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('cancer')
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, filepath=None, notebook=False)
assert html is not None
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, filepath=None, notebook=True)
assert html is None
html = d3.scatter(df['tsneX'].values, df['tsneY'].values, filepath='./test.html', notebook=False)
assert html is None

# Sankey
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')
html = d3.sankey(df, filepath=None, notebook=False)
assert html is not None
html = d3.sankey(df, filepath=None, notebook=True)
assert html is None
html = d3.sankey(df, filepath='./test.html', notebook=False)
assert html is None


# Particles
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')
html = d3.particles('D3blocks', filepath=None, notebook=False)
assert html is not None
html = d3.particles('D3blocks', filepath=None, notebook=True)
assert html is None
html = d3.particles('D3blocks', filepath='test.html', notebook=False)
assert html is None


# Movingbubbles
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('random_time', n=10000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
html = d3.movingbubbles(df, speed={"slow": 1000, "medium": 200, "fast": 10}, filepath=None, notebook=False, return_html=True)
assert html is not None
html = d3.movingbubbles(df, speed={"slow": 1000, "medium": 200, "fast": 10}, filepath=None, notebook=True)
assert html is None
html = d3.movingbubbles(df, speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='test.html', notebook=False)
assert html is None


# Imageslider
from d3blocks import D3Blocks
d3 = D3Blocks()
img_before, img_after = d3.import_example('southern_nebula_internet')
html = d3.imageslider(img_before, img_after, filepath=None, notebook=False, return_html=True)
assert html is not None
html = d3.imageslider(img_before, img_after, filepath=None, notebook=True)
assert html is None
html = d3.imageslider(img_before, img_after, filepath='test.html', notebook=False)
assert html is None

# Chord
from d3blocks import D3Blocks
d3 = D3Blocks()
df = d3.import_example('energy')
html = d3.chord(df, filepath=None, notebook=False, return_html=True)
assert html is not None
html = d3.chord(df, filepath=None, notebook=True)
assert html is None
html = d3.chord(df, filepath='test.html', notebook=False)
assert html is None



# %%
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(verbose=10)
# Import example
df = d3.import_example('energy')
html = d3.chord(df, filepath=None, notebook=True)

# Link settings
# d3.chord(df, filepath=None, color='target', showfig=False)
# html = d3.chord(df, filepath=None, showfig=True)


d3.chord(df, filepath=None, color='target', notebook=False)

d3.chord(df, filepath='chord_demo2.html', color='source')
d3.chord(df, filepath='chord_demo3.html', color='source-target')


# %% Force directed clustered graphs
# Load library
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy') # 'stormofswords'

# Create force-directed-network (without cluster labels)
d3.elasticgraph(df, filepath='Elasticgraph.html', figsize=[700, 700])

# Show elasticgraph
d3.Elasticgraph.show()

# Show original graph with the same properties
d3.Elasticgraph.D3graph.show()

# Add cluster labels (no need to do it again because it is the default)
# d3.Elasticgraph.set_node_properties(color=None)

# After making changes, show the graph again using show()
d3.Elasticgraph.show()

# Show original graph
d3.Elasticgraph.D3graph.show()

# Node properties
d3.Elasticgraph.D3graph.node_properties

# Node properties
d3.Elasticgraph.D3graph.edge_properties


# %% Create scatter chart
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks()

# Load example data
df = d3.import_example('mnist')
# df['cluster_labels'] = df['cluster_labels'].astype(str)
size = np.random.randint(0, 8, df.shape[0])
opacity = np.random.randint(0, 8, df.shape[0])/10
tooltip = df['y'].values.astype(str)

# Set all propreties
d3.scatter(df['PC1'].values,                   # PC1 x-coordinates
           df['PC2'].values,                   # PC2 y-coordinates
           x1=df['tsne_1'].values,             # tSNE x-coordinates
           y1=df['tsne_2'].values,             # tSNE y-coordinates
           color=df['y'].values.astype(str),   # Hex-colors or classlabels
           tooltip=tooltip,                    # Tooltip
           size=size,                          # Node size
           opacity=opacity,                    # Opacity
           stroke='#000000',
           cmap='tab20',                       # Colormap
           scale=True,                         # Scale the datapoints
           label_radio=['PCA', 'tSNE'],
           showfig=False,
           )

d3.set_node_properties(df)
d3.show(filepath='scatter_demo.html', label_radio=['PCA', 'tSNE'], showfig=True)

# d3.edge_properties

#      label         x         y        x1  ...  size   stroke  opacity tooltip
# 0        0  0.472107  0.871347  0.294228  ...     0  #000000      0.1       0
# 1        1  0.624696  0.116735  0.497958  ...     0  #000000      0.5       1
# 2        2  0.608419  0.305549  0.428529  ...     4  #000000      0.6       2
# 3        3  0.226929  0.532931  0.555316  ...     4  #000000      0.0       3
# 4        4  0.866292  0.553489  0.589746  ...     1  #000000      0.6       4
#    ...       ...       ...       ...  ...   ...      ...      ...     ...
# 1792     9  0.262069  0.709428  0.693593  ...     5  #000000      0.5       9
# 1793     0  0.595571  0.837987  0.352114  ...     6  #000000      0.5       0
# 1794     8  0.668742  0.359209  0.520301  ...     6  #000000      0.4       8
# 1795     9  0.416983  0.694063  0.683949  ...     6  #000000      0.4       9
# 1796     8  0.489814  0.588109  0.529971  ...     1  #000000      0.4       8

# [1797 rows x 12 columns]


# %% Create scatter chart with movements example
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(frame=True)
# Import example
x=[1, 1, 1]
y=[1, 2, 3]

x1=[1,  1, 1]
y1=[10, 9, 5]

x2=[5, 6, 7]
y2=[5, 5, 5]

size=[15, 20, 25]
color=['#FF0000', '#0000FF', '#00FF00']
stroke=['#FFFFFF', '#FFFFFF', '#FFFFFF']
opacity=[0.7, 0.8, 0.8]
tooltip=['1st datapoint', '2nd datapoint', '3th datapoint']

# Set all propreties
d3.scatter(x=x,              # tSNE x-coordinates
           y=y,              # tSNE y-coordinates
           x1=x1,         # PC1 x-coordinates
           y1=y1,         # PC2 y-coordinates
           x2=x2,         # PC1 x-coordinates
           y2=y2,         # PC2 y-coordinates
           size=size,                   # Size
           color=color,   # Hex-colors or classlabels
           stroke=stroke,            # Edge color
           opacity=opacity,                 # Opacity
           tooltip=tooltip,             # Tooltip
           cmap='tab20',                # Colormap
           scale=False,                  # Scale the datapoints
           label_radio=['(x, y)', '(x1, y1)', '(x2, y2)'],
           filepath='c://temp//scatter_demo.html',
           )


# %% Issue: 
import pandas as pd
import numpy as np

source=['A','A','B','C','E','F']
target=['B','B','C','D','D','D']
weights=[1,1,2,1,1,1]

df = pd.DataFrame(data=np.c_[source, target, weights], columns=['source','target','weight'])
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(frame=True)
d3.chord(df)

# Edit any of the properties you want in the dataframe:
d3.node_properties

#        id label    color  opacity
# label                            
# A       0     A  #1f77b4      0.8
# B       1     B  #2ca02c      0.8
# C       2     C  #9467bd      0.8
# D       3     D  #e377c2      0.8
# E       4     E  #bcbd22      0.8
# F       5     F  #9edae5      0.8

d3.edge_properties
d3.edge_properties['color'].iloc[1]='#000000'

#   source target weight  opacity    color
# 0      A      B      1      0.8  #1f77b4
# 1      A      B      1      0.8  #1f77b4
# 2      B      C      2      0.8  #2ca02c
# 3      C      D      1      0.8  #9467bd
# 4      E      D      1      0.8  #bcbd22
# 5      F      D      1      0.8  #9edae5

# Plot again
d3.show()




# %% Force directed graphs
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Load example data
df = d3.import_example('energy')

# Plot
d3.d3graph(df, filepath='c:/temp/d3graph.html', showfig=True, charge=400, support=True)

# Set clusters
d3.D3graph.set_node_properties(color='cluster')
d3.D3graph.edge_properties['UK_land_based_bioenergy', 'Bio-conversion']['label'] = 'test'
d3.D3graph.show()


d3.D3graph.set_node_properties(color='#000000')
d3.D3graph.show()

# %% CHORD - EXAMPLE
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(chart='Chord', frame=False)
# Import example
df = d3.import_example('energy')
# Node properties
d3.set_node_properties(df, opacity=0.2, cmap='tab20')
d3.set_edge_properties(df, color='source', opacity='source')
# Show the chart
d3.show()
# Make some edits to highlight the Nuclear node
# d3.node_properties
d3.node_properties.get('Nuclear')['color']='#ff0000'
d3.node_properties.get('Nuclear')['opacity']=1
# Show the chart
d3.show()
# Make edits to highlight the Nuclear Edge
# d3.edge_properties.get(('Nuclear', 'Thermal generation'))['color']='#ff0000'
# d3.edge_properties.get(('Nuclear', 'Thermal generation'))['opacity']=0.8
# d3.edge_properties.get(('Nuclear', 'Thermal generation'))['weight']=1000
# # Show the chart
# d3.show()


# Initialize
d3 = D3Blocks(chart='Chord', frame=False)
# Import example
df = d3.import_example('energy')
# Node properties
d3.set_node_properties(df, opacity=0.2, cmap='tab20')
d3.set_edge_properties(df)
# Show the chart
d3.show()
# Make some edits to highlight the Nuclear node
# d3.node_properties
d3.node_properties.get('Electricity grid')['color']='#000000'
d3.node_properties.get('Electricity grid')['opacity']=1
d3.show()
# Make edits to highlight the link Thermal generation <-> Thermal generation
d3.edge_properties.get(('Thermal generation', 'Electricity grid'))['color']='#ff0000'
d3.edge_properties.get(('Thermal generation', 'Electricity grid'))['opacity']=0.8
# d3.edge_properties.get(('Thermal generation', 'Electricity grid'))['weight']=1000
# Show the chart
d3.show()
# Use the opacity color of the nodes to color the edges/links
d3.set_edge_properties(df, opacity='source')
d3.show()

# or

# Create chord diagram
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('energy')
# Create chord diagram
d3.chord(df)
d3.chord(df, color='target', opacity=0.8, filepath='chord_demo1.html')
d3.chord(df, color='#000000', opacity=0.4, filepath='chord_demo2.html')


# %% SCATTER - prevent overplotting by including density
# Load library
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(frame=True)
# Import example
df = d3.import_example('cancer')

# Setup the tooltip
tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values
# Set the size
size = df['survival_months'].fillna(1).values / 10

# Set all propreties
d3.scatter(df['tsneX'].values,              # tSNE x-coordinates
           df['tsneY'].values,              # tSNE y-coordinates
           x1=df['PC1'].values,         # PC1 x-coordinates
           y1=df['PC2'].values,         # PC2 y-coordinates
           size=size,                   # Size
           color=df['labx'].values,   # Hex-colors or classlabels
           stroke='#000000',            # Edge color
           opacity=0.7,                 # Opacity
           tooltip=tooltip,             # Tooltip
           cmap='tab20',                # Colormap
           scale=True,                  # Scale the datapoints
           label_radio=['tSNE', 'PCA'],
           figsize=[1024, 768],
           filepath='c://temp//scatter_demo.html',
           )


# Make edits in the dataframe.
d3.edge_properties

#      label         x         y  ...   stroke  opacity                     tooltip
# 0      acc  0.796433  0.745925  ...  #000000      0.8   acc <br /> Survival: 44.5
# 1      acc  0.795550  0.739818  ...  #000000      0.8   acc <br /> Survival: 55.0
# 2      acc  0.793272  0.739995  ...  #000000      0.8   acc <br /> Survival: 63.8
# 3      acc  0.803293  0.747982  ...  #000000      0.8   acc <br /> Survival: 11.9
# 4      acc  0.793152  0.725707  ...  #000000      0.8   acc <br /> Survival: 79.7
#    ...       ...       ...  ...      ...      ...                         ...
# 4669  brca  0.507579  0.473040  ...  #000000      0.8   brca <br /> Survival: nan
# 4670  brca  0.454501  0.570091  ...  #000000      0.8   brca <br /> Survival: nan
# 4671  brca  0.426309  0.560061  ...  #000000      0.8  brca <br /> Survival: 6.80
# 4672  brca  0.469009  0.598039  ...  #000000      0.8   brca <br /> Survival: nan
# 4673  brca  0.502737  0.478357  ...  #000000      0.8   brca <br /> Survival: nan
# [4674 rows x 12 columns]

# Show the updated chart!
d3.show(filepath='c://temp//scatter_update.html', figsize=[1020, 768], label_radio=['t-SNE', 'PCA'])

# Initialize
d3 = D3Blocks(chart='Scatter', frame=True)
# Import example
df = d3.import_example('cancer')

d3.set_edge_properties(df['tsneX'].values,
                        df['tsneY'].values,
                        x1=df['PC1'].values,
                        y1=df['PC2'].values,
                        # size=df['survival_months'].fillna(1).values / 10,
                        size=10,
                        color=df.index.values.astype(str),
                        tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values,
                        c_gradient = '#FFFFFF',
                        stroke = None,
                        opacity=0.1,
                        scale=True,
                        )




# Show the chart
d3.show(filepath='c://temp//scatter_demo.html', figsize=[800, 600], label_radio=['tSNE', 'PCA'])



# %% SCATTER
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(chart='Scatter', frame=False)
# Import example
df = d3.import_example('cancer')
# Edge properties
d3.set_edge_properties(df['tsneX'].values, df['tsneY'].values,
                       # x1=df['PC1'].values,
                       # y1=df['PC2'].values,
                       label_radio=['tSNE','PCA'],
                       size=df['survival_months'].fillna(1).values / 10,
                       color=df.index.values.astype(str),
                       tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values,
                       scale=True)
# Show the chart
d3.show(filepath='c://temp//scatter_demo.html')


from d3blocks import D3Blocks
# # Initialize
d3 = D3Blocks(frame=False)
# # import example
df = d3.import_example('cancer')
df = df.loc[(df.index.values=='kich') | (df.index.values=='brca') | (df.index.values=='laml'), :]
size = df['survival_months'].fillna(1).values / 10
tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values

# # No transition
# d3.scatter(df['tsneX'].values, df['tsneY'].values, size=df['survival_months'].values/10, tooltip=tooltip, color=df.index.values, filepath='c://temp//scatter.html')

# Two transitions
d3.scatter(df['tsneX'].values,
           df['tsneY'].values,
           x1=df['PC1'].values,
           y1=df['PC2'].values,
           size=size,
           color=df.index.values.astype(str),
           tooltip=tooltip,
           filepath='c://temp//scatter_transitions1.html')

d3.scatter(df['tsneX'].values,
           df['tsneY'].values,
           x1=df['PC1'].values,
           y1=df['PC2'].values,
           label_radio=['tSNE','PCA'],
           size=size,
           color=df.index.values.astype(str),
           tooltip=tooltip,
           scale=True,
           figsize=[600, 400],
           filepath='c://temp//scatter_transitions2.html')

d3.scatter(df['tsneX'].values,
           df['tsneY'].values,
           x1=df['PC1'].values,
           y1=df['PC2'].values,
           x2=df['PC2'].values,
           y2=df['PC1'].values,
           label_radio=['tSNE', 'PCA', 'Magic'],
           size=size,
           color=df.index.values.astype(str),
           tooltip=tooltip,
           scale=True,
           filepath='c://temp//scatter_transitions2.html')

# Three transitions
d3.scatter(df['tsneX'].values,
            df['tsneY'].values,
            x1=df['PC1'].values,
            y1=df['PC2'].values,
            x2=df['PC2'].values,
            y2=df['PC1'].values,
            size=size,
            color=df.index.values.astype(str),
            tooltip=tooltip,
            scale=True,
            filepath='c://temp//scatter_transitions10.html')


d3.scatter(df['tsneX'].values,
           df['tsneY'].values,
           x1=df['PC1'].values,
           y1=df['PC2'].values,
           x2=df['PC2'].values,
           y2=df['PC1'].values,
           label_radio=['tSNE', 'PCA', 'PCA_reverse'],
           size=size,
           color=df.index.values.astype(str),
           tooltip=tooltip,
           scale=True,
           figsize=[1024, 768],
           filepath='c://temp//scatter_transitions3.html')


# %% VIOLIN - EXAMPLE
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(chart='Violin', frame=True)
# Import example
df = d3.import_example('cancer')
# Edge properties
d3.set_edge_properties(x=df['labx'].values,
                        y=df['age'].values,
                        size=df['survival_months'].values/10,
                        x_order=['acc','kich', 'brca','lgg','blca','coad','ov'],
                        filepath='violine_demo.html')
# d3.edge_properties
d3.show(filepath='c://temp//violin1.html')

# or

# Create violin diagram
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('cancer')
# Create chord diagram
d3.violin(x=df['labx'].values, # class labels on the x axis
          y=df['age'].values,    # Age
          size=df['survival_months'].values/10, # Dotsize
          x_order=['acc','kich', 'brca','lgg','blca','coad','ov'], # Keep only these classes and plot in this order.
          figsize=[None, None],   # Figure size is automatically determined.
          filepath='violine_demo.html',
          reset_properties=True)



# %% Sankey
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('energy')
# Link settings
html = d3.sankey(df, filepath=None, notebook=False)

# Initialize
d3 = D3Blocks(chart='Sankey', frame=True)
# Import example
df = d3.import_example('energy')
# Node properties
d3.set_node_properties(df)
# d3.node_properties
d3.set_edge_properties(df, color='target', opacity='target')
# d3.edge_properties
# Show the chart
d3.show()

# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('energy')
# Link settings
d3.sankey(df, link={"color": "source"}, node={'align': 'justify'}, filepath='c:\\temp\\sankey.html')
# labels = d3.node_properties

# %% TIMESERIES
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='Timeseries', frame=False)
# Import example
df = d3.import_example('climate')
# Node properties
d3.set_node_properties(df.columns)
# d3.node_properties
d3.node_properties.get('wind_speed')['color'] = '#000000'
# d3.node_properties
d3.set_edge_properties(df, datetime='date', dt_format='%Y-%m-%d')
# d3.edge_properties
# Show
d3.show(title='Timeseries with adjusted configurations.', showfig=True, filepath='c://temp/timeseries.html')

# or

# from d3blocks import D3Blocks
# # Initialize
# d3 = D3Blocks(chart='Timeseries', frame=True)
# # Import example
# df = d3.import_example('climate')
# # Show
# d3.timeseries(df, datetime='date', dt_format='%Y-%m-%d', fontsize=10, figsize=[850, 500])


# %% Moving bubbles
from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(chart='movingbubbles', frame=False)
# Import example
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
# Node properties
d3.set_node_properties(df['state'])
# d3.node_properties
d3.node_properties.get('Sleeping')['color'] = '#000000'
# d3.node_properties
d3.set_edge_properties(df)
# d3.edge_properties
# Show
d3.show(title='Movingbubbles with adjusted configurations.', showfig=True)

# or

from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks(frame=False)
# Import example
df = d3.import_example('random_time', n=1000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
# Show
d3.movingbubbles(df)
d3.movingbubbles(df, reset_properties=False, cmap='tab20', datetime='datetime', state='state', sample_id='sample_id', speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='c://temp/movingbubbles1.html')


# %% CHORD - EXAMPLE 2
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(chart='chord', frame=False)
# Import example
df = d3.import_example('energy')
# Get the node properties by setting them to defaults
d3.set_node_properties(df, opacity=0.8, cmap='Set1')

# Node properties are stored in labels
# d3.node_properties

# Set one specific node to black color
d3.node_properties.get('Bio-conversion')['color']='#000000'

# Color nodes on characteristics
for key in d3.node_properties.keys():
    # GREEN
    if 'bio' in key.lower():
        d3.node_properties.get(key)['color']='#00FF00'
        d3.node_properties.get(key)['opacity']=0.9
    # ORANGE
    elif 'gas' in key.lower():
        d3.node_properties.get(key)['color']='#FFA500'
    # GREY
    elif 'oil' in key.lower():
        d3.node_properties.get(key)['color']='#808080'
        d3.node_properties.get(key)['opacity']=0.1
    # RED
    elif 'thermal' in key.lower() or 'heat' in key.lower():
        d3.node_properties.get(key)['color']='#FF0000'
        d3.node_properties.get(key)['opacity']=0.5
    # BLUE
    elif 'electr' in key.lower() or 'solar' in key.lower() or 'nuclear' in key.lower():
        d3.node_properties.get(key)['color']='#0000FF'
        d3.node_properties.get(key)['opacity']=0.2
    else:
        d3.node_properties.get(key)['color']='#000000'
        d3.node_properties.get(key)['opacity']=0.1

# Chord diagram
d3.set_edge_properties(df, color='source-target', opacity='target', cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord1.html')

d3.set_edge_properties(df, color='source', opacity='source', cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord2.html')

d3.set_edge_properties(df, color='source', opacity='target', cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord3.html')

d3.set_edge_properties(df, color='target', opacity='target', cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord4.html')

d3.set_edge_properties(df, color='#000000', opacity='target', cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord5.html')

d3.set_edge_properties(df, color='#000000', opacity=0.1, cmap='Set1')
d3.show(showfig=True, filepath='c://temp//chord6.html')

# d3.chord(df, filepath='c://temp//chord_demo1.html', color=df['color'].values, opacity=df['opacity'].values, showfig=True)
# d3.chord(df, filepath='c://temp//chord_demo1.html', color=df['color'].values, showfig=True)

# %% Violin plot
import numpy as np
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# import example
df = d3.import_example('cancer')

tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values

d3.violin(x=df['labx'].values, y=df['age'].values, tooltip=tooltip, bins=50, size=df['survival_months'].values/10, x_order=['acc','kich', 'brca','lgg','blca','coad','ov'], filepath='c://temp//violine_demo6.html', figsize=[900, None])

d3.violin(x=df['labx'].values, y=df['age'].values, filepath='c://temp//violine_demo1.html', figsize=(1600, 400))

d3.violin(x=df['labx'].values, y=df['age'].values, filepath='c://temp//violine_demo2.html', figsize=(1600, 400), cmap='RdYlBu')

d3.violin(x=df['labx'].values, y=df['age'].values, size=df['survival_months'].values/10, filepath='c://temp//violine_demo3.html', figsize=(1600, 400))

d3.violin(x=df['labx'].values, y=df['age'].values, bins=50, size=df['survival_months'].values/10, filepath='c://temp//violine_demo4.html', figsize=(1600, 400))

d3.violin(x=df['labx'].values, y=df['age'].values, tooltip=tooltip, bins=50, size=df['survival_months'].values/10, filepath='c://temp//violine_demo5.html', figsize=(1600, 400))

d3.violin(x=df['labx'].values, y=df['age'].values, tooltip=tooltip, bins=50, size=df['survival_months'].values/10, filepath='c://temp//violine_demo6.html', figsize=(1600, 400))

d3.violin(x=df['labx'].values, y=df['age'].values, opacity=0.5, stroke='#000000', tooltip=tooltip, bins=50, size=df['survival_months'].values/10, filepath='c://temp//violine_demo7.html', figsize=(1600, 400))

# only coordinates
d3.violin(x=df['labx'].values, y=df['age'].values, tooltip=tooltip, x_order=['acc','kich', 'brca','lgg','blca','coad','ov'], bins=50, opacity=0.5, stroke='#ffffff', cmap='inferno', size=df['survival_months'].values/10, filepath='c://temp//violine_demo.html')
# d3.violin(x=df['labx'].values, y=df['age'].values,  bins=50, opacity=0.5, stroke='#000000', cmap='inferno', s=df['survival_months'].values/10, filepath='c://temp//violine_demo.html')

d3.violin(x=df['labx'].values, y=df['age'].values, opacity=0.5, stroke='#000000', tooltip=tooltip, bins=50, size=df['survival_months'].values/10, filepath='c://temp//violine_demo7.html', figsize=[None, None])



# %% Add function move scatter
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# import example
df = d3.import_example('cancer')

# df = df.loc[(df.index.values=='kich') | (df.index.values=='brca') | (df.index.values=='laml'), :]

size = df['survival_months'].fillna(1).values / 10
tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values

# No transition
# d3.scatter(df['tsneX'].values, df['tsneY'].values, size=df['survival_months'].values/10, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter.html')

# Two transitions
# d3.scatter(df['tsneX'].values, df['tsneY'].values, x1=df['PC1'].values, y1=df['PC2'].values, size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter_transitions2.html')
d3.scatter(df['tsneX'].values, df['tsneY'].values, x1=df['PC1'].values, y1=df['PC2'].values, label_radio=['tSNE','PCA'], size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter_transitions2.html', scale=True, figsize=[600, 400])

# Three transitions
# d3.scatter(df['tsneX'].values, df['tsneY'].values, x1=df['PC1'].values, y1=df['PC2'].values, x2=df['PC2'].values, y2=df['PC1'].values, size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter.html')
# d3.scatter(df['tsneX'].values, df['tsneY'].values, x1=df['PC1'].values, y1=df['PC2'].values, x2=df['PC2'].values, y2=df['PC1'].values, label_radio=['tSNE', 'PCA'], size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter_transitions3.html')
d3.scatter(df['tsneX'].values, df['tsneY'].values, x1=df['PC1'].values, y1=df['PC2'].values, x2=df['PC2'].values, y2=df['PC1'].values, label_radio=['tSNE', 'PCA', 'PCA_reverse'], size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter_transitions3.html', scale=True, figsize=[600, 400])


# %% SANKEY - EXAMPLE 1
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Import example
df = d3.import_example('energy')

# Link settings
d3.sankey(df, link={"color": "target"}, node={'align': 'justify'}, filepath='c:\\temp\\sankey.html')
# d3.sankey(df, link={"color": "source-target"}, node={'align': 'justify'}, filepath='c:\\temp\\sankey.html', figsize=[650, 500])
# labels = d3.node_properties


# %%
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# import example
df = d3.import_example('cancer')
# Tooltip
tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).values
# Make the plot
d3.violin(x=df['labx'].values, # class labels on the x axis
          y=df['age'].values,    # Age
          tooltip=tooltip,       # Tooltip for hovering
          bins=50,               # Bins used for the histogram
          size=df['survival_months'].values/10, # Dotsize
          x_order=['acc','kich', 'brca','lgg','blca','coad','ov'], # Keep only these classes and plot in this order.
          figsize=[None, None],   # Figure size is automatically determined.
          filepath='violine_demo.html')



# %% CHORD - EXAMPLE 2
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Import example
df = d3.import_example('energy')
# Make plot
d3.chord(df, filepath='c://temp//chord_demo1.html', figsize=[900, 900], fontsize=10, cmap='Set1')

# %% IMGE SLIDER
import cv2

from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Import example
img_before, img_after = d3.import_example('southern_nebula')

# Read the image
# img_before = cv2.imread(img_before, -1)
# img_after = cv2.imread(img_after, -1)

# Make comparison
d3.imageslider(img_before, img_after, showfig=True, filepath='c:/temp/imageslider.html', figsize=[400, 400], scale=True, colorscale=0)
# d3.imageslider(img_before, img_after, showfig=True, figsize=[None, None])


# %% CHORD - EXAMPLE 2
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# df = d3.import_example('energy')
# df = d3.import_example('bigbang')
# df = d3.import_example('stormofswords')
# adjmat = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)

# Chord diagram
df['opacity'] = 0.75
df['opacity'].iloc[0] = 0.1
d3.chord(df, filepath='c://temp//chord_demo.html', figsize=[900, 900], opacity=df['opacity'].values, fontsize=10)


# %% TIMESERIES
import yfinance as yf
df = yf.download(["TSLA", "TWTR", "META", "AMZN", "AAPL"], start="2019-01-01", end="2021-12-31")
df = df[["Adj Close"]].droplevel(0, axis=1).resample("M").last()
df = df.div(df.iloc[0])
df.head()

from d3blocks import D3Blocks
d3 = D3Blocks()
d3.timeseries(df, filepath='c://temp//timeseries.html', fontsize=10, figsize=[850, 500], dt_format='%Y-%m-%d %H:%M:%S', datetime=None)


# %% TIMESERIES
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
df = d3.import_example('climate')
# d3.timeseries(df, datetime='date', filepath='c://temp//timeseries.html', fontsize=10, figsize=[850, 500])
d3.timeseries(df, datetime='date', filepath='c://temp//timeseries.html', fontsize=10, dt_format='%Y-%m-%d %H:%M:%S')


# %% HEATMAP - EXAMPLE 1

from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Import example
# df = d3.import_example('bigbang')
# df = d3.import_example('stormofswords')
df = d3.import_example('energy')
df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'], symmetric=True)
# from sklearn.preprocessing import StandardScaler
# X_scaled = StandardScaler(with_mean=True, with_std=False).fit_transform(adjmat)
# X_scaled = pd.DataFrame(data=X_scaled, columns=adjmat.columns, index=adjmat.index.values)

d3.heatmap(df, stroke='red', vmax=10, figsize=(700,700), title='heatmap')


# %%
from d3blocks import D3Blocks
#
# Initialize
d3 = D3Blocks()
#
# Load example data
df = d3.import_example('energy')
#
# Plot
# d3.d3graph(df, showfig=True)
d3.d3graph(df, filepath='c:/temp/d3graph.html', figsize=[700, 700], scaler='minmax', showfig=False)

# Set colors
d3.D3graph.set_node_properties(color='cluster')
d3.D3graph.show()


# %% Particles
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Make particles
# d3.particles('D3Blocks', filepath='c://temp//D3Blocks.html', collision=0.05, spacing=7, figsize=[750, 150], fontsize=130, cmap='Turbo', background='#ffffff')
# d3.particles('D3Blocks', filepath='c://temp//D3Blocks.html', background='#ffffff', fontsize=180, figsize=[900, 200], spacing=8)
d3.particles('D3Blocks', filepath='c://temp//D3Blocks.html', color_background='#ffffff')


# %% SANKEY - EXAMPLE 1
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks(frame=True)

# Import example
df = d3.import_example('energy')

# Link settings
d3.sankey(df, link={"color": "source-target"}, filepath='c:\\temp\\sankey.html')
labels = d3.node_properties
# Link settings
# d3.d3graph(df, filepath='c:\\temp\\network.html', showfig=False)
# d3.D3graph.set_node_properties(color='cluster')
# d3.D3graph.show()


# Network
d3.d3graph(df, showfig=False)
d3.D3graph.set_node_properties()

# # Show the network graph
d3.D3graph.show(filepath='c:\\temp\\d3graph.html')

# %% Issue color match SCATTER
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks()

# import example
df = d3.import_example('cancer')

# df = df.loc[(df.index.values=='kich') | (df.index.values=='kirp'), :]
# color on labels
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')


# %% SCATTER EXAMPLE
from d3blocks import D3Blocks
import numpy as np

# Initialize
d3 = D3Blocks()

# import example
df = d3.import_example('cancer')

# only coordinates
d3.scatter(df['tsneX'].values, df['tsneY'].values, filepath='c://temp//scatter_demo.html')
# color on labels
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')
# color on labels + tooltip
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')
# size constant
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, size=5, tooltip=df.index.values, filepath='c://temp//scatter_demo.html')
# size constant + opacity
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=5, opacity=0.2, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')
# size constant + opacity
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, size=5, opacity=0.2, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')
# color on labels + cmap
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20c')
# colors + c_gradient
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, c_gradient='#ffffff', tooltip=df.index.values, filepath='c://temp//scatter_demo.html')
# colors + stroke=black
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, stroke='#000000', tooltip=df.index.values, filepath='c://temp//scatter_demo.html')
# colors + stroke with same color
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values, stroke=None, c_gradient='#ffffff', tooltip=df.index.values, filepath='c://temp//scatter_demo.html')

# Set the size
s = df['survival_months'].fillna(1).values / 10

tooltip=df['labx'].values + ' <br /> Survival: ' + df['survival_months'].astype(str).str[0:4].values

# Scatter with dynamic size
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=size, tooltip=tooltip, filepath='c://temp//scatter_demo.html', cmap='tab20')
# size + colors
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=size, color=df.index.values, tooltip=tooltip, filepath='c://temp//scatter_demo.html', cmap='tab20')
# size + colors + stroke + opacity
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=size, color=df.index.values, stroke='#000000', opacity=0.4, tooltip=df.index.values, filepath='c://temp//scatter_demo.html', cmap='tab20')
# size + colors + c_gradient
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=size, color=df.index.values, c_gradient='#ffffff', tooltip=tooltip, filepath='c://temp//scatter_demo.html', cmap='tab20')

# size + colors + stroke + opacity
d3.scatter(df['tsneX'].values, df['tsneY'].values, size=size, color=df.index.values, stroke=None, opacity=0.4, tooltip=tooltip, filepath='c://temp//scatter_demo.html', cmap='tab20')



# %%
import pandas as pd

# Create example dataset
df = pd.DataFrame()
df['source']= ['A','A','A', 'A', 'B', 'C', 'D']
df['target']= ['F','F','F', 'C', 'E', 'D', 'E']
df['weight']= [2, 1, 1, 1, 1, 1, 1]

from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# Create the chart
d3.sankey(df, link={"color": "source-target"})


# %% Moving bubbles
from d3blocks import D3Blocks

d3 = D3Blocks()
# Import example

df = d3.import_example('random_time', n=10000, c=500, date_start="01-01-2000 00:10:05", date_stop="01-02-2000 23:59:59")

# df = d3.standardize(df, sample_id='sample_id', datetime='datetime')

# Make the moving bubbles
d3.movingbubbles(df,
                 datetime='datetime',
                 sample_id='sample_id',
                 state='state',
                 center=None,
                 damper=1,
                 standardize=None,
                 timedelta='day',
                 speed={"slow": 500, "medium": 200, "fast": 100},
                 figsize=(780, 800),
                 note=None,
                 title='d3blocks_movingbubbles',
                 filepath='movingbubbles.html',
                 fontsize=14,
                 showfig=True,
                 cmap='Set1',
                 overwrite=True)


#                 datetime sample_id     state
# 0    01-01-2000 00:10:36        61    Eating
# 1    01-01-2000 00:10:51        83      Sick
# 2    01-01-2000 00:11:30        61  Sleeping
# 3    01-01-2000 00:11:37        66  Sleeping
# 4    01-01-2000 00:11:57        94  Sleeping
#                  ...       ...       ...
# 9995 2000-01-02 23:57:12         6      Home
# 9996 2000-01-02 23:57:23        48      Sick
# 9997 2000-01-02 23:57:54        61      Home
# 9998 2000-01-02 23:58:22         4  Sleeping
# 9999 2000-01-02 23:59:34        88  Sleeping

# [10000 rows x 3 columns]

# %% SCATTER EXAMPLE
from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

# import example
df = d3.import_example('iris')

# Scatter
d3.scatter(df['tsneX'].values, df['tsneY'].values, filepath='scatter_demo1.html')
# Scatter
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values.astype(str), size=5, filepath='scatter_demo2.html')
# Scatter
d3.scatter(df['tsneX'].values, df['tsneY'].values, color=df.index.values.astype(str), size=5, filepath='scatter_demo3.html', xlim=[1, 12], ylim=[])


# %% CHORD - EXAMPLE 1
from d3blocks import D3Blocks
import numpy as np
import pandas as pd

# Initialize
d3 = D3Blocks(frame=False, chart='chord')
# Import example
# df = d3.import_example('bigbang')
# df = d3.import_example('stormofswords')
# df = d3.import_example('energy')
# df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'])
# df = d3.adjmat2vec(df)

data = np.array([
    [0, 4, 3, 2, 5, 2], # "Black Widow"
    [4, 0, 3, 2, 4, 3], # Captain Americ
    [3, 3, 0, 2, 3, 3], # Hawkeye
    [2, 2, 2, 0, 3, 3], #The Hulk
    [5, 4, 3, 3, 0, 2], #Iron Man
    [2, 3, 3, 3, 2, 0], #Thor
    ])

df = pd.DataFrame(data=data, columns=["Black Widow", "Captain America", "Hawkeye", "the Hulk", "Iron Man", "Thor"], index=["Black Widow", "Captain America", "Hawkeye", "the Hulk", "Iron Man", "Thor"])
df = d3.adjmat2vec(df)

# Retrieve default label properties
d3.set_node_properties(df, cmap='Set2')

# Make some changes
d3.node_properties["Black Widow"]['color'] = "#301E1E"
d3.node_properties["Captain America"]['color'] = "#083E77"
d3.node_properties["Hawkeye"]['color'] = "#342350"
d3.node_properties["the Hulk"]['color'] = "#567235"
d3.node_properties["Iron Man"]['color'] = "#8B161C"
d3.node_properties["Thor"]['color'] = "#DF7C00"

# Chord diagram
d3.chord(df, filepath='chord_demo.html')


# %% IMGE SLIDER

from d3blocks import D3Blocks
# Initialize
d3 = D3Blocks()
# Import example
img_before, img_after = d3.import_example('unsplash')
# Make comparison
d3.imageslider(img_before, img_after, showfig=True, filepath='c:/temp/imageslider_unsplash.html', figsize=[800, None],)


# %% NETWORK - EXAMPLE 1

from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()
# Import example
# df = d3.import_example('bigbang')
# df = d3.import_example('stormofswords')
df = d3.import_example('energy')
# df = d3.vec2adjmat(df['source'], df['target'], weight=df['weight'])
# df = d3.adjmat2vec(df)

# Network diagram
d3.d3graph(df, showfig=False)
d3.D3graph.set_node_properties(color='cluster')
d3.D3graph.show()

# Make adjustments to the node: Thermal_generation
d3.D3graph.node_properties['Thermal_generation']['size']=20
d3.D3graph.node_properties['Thermal_generation']['edge_color']='#000fff' # Blue node edge
d3.D3graph.node_properties['Thermal_generation']['edge_size']=3 # Node-edge Size

# Make adjustments to the edge: 'Solar', 'Solar_Thermal'
d3.D3graph.edge_properties['Solar', 'Solar_Thermal']['color']='#000fff'
d3.D3graph.edge_properties['Solar', 'Solar_Thermal']['weight_scaled']=10

# Show the network graph
d3.D3graph.show()


# %% SANKEY - EXAMPLE 2

from d3blocks import D3Blocks

# Initialize
d3 = D3Blocks()

df = d3.import_example('stormofswords')

# Link settings
d3.sankey(df, filepath='sankey_ex1.html', figsize=(1000, 800), link={"color": "source", 'stroke_opacity': 0.2})
d3.sankey(df, filepath='sankey_ex2.html', figsize=(1800, 900), node={"width": 10}, margin={"top": 25, "left": 25}, link={"color": "source", 'stroke_opacity': 0.2})
d3.sankey(df, filepath='sankey_ex3.html', figsize=(1800, 900), node={"align": "left", "padding": 50, "width": 15}, margin={"top": 25, "left": 25}, link={"color": "source", 'stroke_opacity': 0.25})



# %% Timeseries - Example 2 - Set colors manually
# import pandas as pd
# from d3blocks import D3Blocks
# d3 = D3Blocks(cmap='Set1')

# # Import example dataset
# df = d3.import_example('timeseries', n=1000)

# # Collect label properties
# colors = d3.node_properties(df.columns.values)
# colors['A']['color'] = '#000000'
# colors['C']['color'] = '#000000'
# colors['E']['color'] = '#000000'
# # Set the label properties
# d3.node_properties(colors)
# # Check
# print(d3.node_properties)

# # Make timeseries graph where the label properties will be used
# d3.timeseries(df, datetime='datetime', filepath='timeseries.html', fontsize=10)


# %%
# from d3blocks import d3blocks
# d3 = d3blocks()
# X = d3.import_example('movingbubbles')
# d3.movingbubbles(X, filepath='c://temp/movingbubbles_original.html', center='Traveling')

# %% Movingbubbles - Make manual dataset to test the working

# This is an example to demonstrate standardize='samplewise'.
# 

import pandas as pd
from d3blocks import D3Blocks
d3 = D3Blocks()

df1 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df1['datetime'] = ['01-01-2000 00:00:00',
                   '01-01-2000 00:05:00',
                   '01-01-2000 00:10:00',
                   '01-01-2000 00:15:00',
                   '01-01-2000 00:20:00',
                   '01-01-2000 00:25:00']
df1['sample_id'] = [1, 1, 1, 1, 1, 1]
df1['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

df2 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df2['datetime'] = ['01-01-2000 00:00:00',
                   '01-01-2000 00:10:00',
                   '01-01-2000 00:15:00',
                   '01-01-2000 00:20:00',
                   '01-01-2000 00:25:00',
                   '01-01-2000 00:30:00']
df2['sample_id'] = [2, 2, 2, 2, 2, 2]
df2['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

df3 = pd.DataFrame(columns=['datetime', 'sample_id', 'state'])
df3['datetime'] = ['12-12-2000 00:00:00',
                   '12-12-2000 00:15:00',
                   '12-12-2000 00:20:00',
                   '12-12-2000 00:25:00',
                   '12-12-2000 00:30:00',
                   '12-12-2000 00:35:00']
df3['sample_id'] = [3, 3, 3, 3, 3, 3]
df3['state'] = ['home', 'school', 'work', 'eating', 'coffee', 'sleeping']

# Concatenate the dataframes
df = pd.concat([df1, df2, df3], axis=0)

print(df)
#               datetime  sample_id     state
# 0  01-01-2000 00:00:00          1      home
# 1  01-01-2000 00:05:00          1    school
# 2  01-01-2000 00:10:00          1      work
# 3  01-01-2000 00:15:00          1    eating
# 4  01-01-2000 00:20:00          1    coffee
# 5  01-01-2000 00:25:00          1  sleeping
# 0  01-01-2000 00:00:00          2      home
# 1  01-01-2000 00:10:00          2    school
# 2  01-01-2000 00:15:00          2      work
# 3  01-01-2000 00:20:00          2    eating
# 4  01-01-2000 00:25:00          2    coffee
# 5  01-01-2000 00:30:00          2  sleeping
# 0  12-12-2000 00:00:00          3      home
# 1  12-12-2000 00:15:00          3    school
# 2  12-12-2000 00:20:00          3      work
# 3  12-12-2000 00:25:00          3    eating
# 4  12-12-2000 00:30:00          3    coffee
# 5  12-12-2000 00:35:00          3  sleeping

# standardize the time per sample id and make the starting-point the same
# df = d3.standardize(df, sample_id='sample_id', datetime='datetime')

# # Compute delta (this is automatically done if not seen in datafame available)
# df = d3.compute_time_delta(df, sample_id='sample_id', datetime='datetime', state='state')

# Notes that are shown between two time points.
time_notes = [{"start_minute": 1, "stop_minute": 5, "note": "In the first 5 minutes, nothing will happen and every entity is waiting in it's current state."}]
time_notes.append({"start_minute": 6, "stop_minute": 10, "note": "The first entity will move to school. The rest is still at home."})
time_notes.append({"start_minute": 11, "stop_minute": 15, "note": "The first entity will move to work and the second entity to school. There is still one at home."})
time_notes.append({"start_minute": 16, "stop_minute": 40, "note": "From this point, the entities will move behind each other towards threir final destination: sleeping."})


# df['size']=4
# df['size'][df['sample_id']==1]=10
# df['size'][df['sample_id']==3]=40
size = {1: 10, 2: 5, 3: 20}
color = {1: '#000000', 2: '#000FFF', 3: '#FFF000'}

# Make the moving bubbles
d3.movingbubbles(df, 
                 datetime='datetime',
                 state='state',
                 sample_id='sample_id',
                 size=size,
                 color=color,
                 color_method='node',
                 timedelta='minutes',
                 speed={"slow": 1000, "medium": 200, "fast": 10},
                 time_notes=time_notes,
                 filepath=r'c:\temp\movingbubbles.html',
                 cmap='Set2',
                 standardize='samplewise',
                 )

df1=d3.edge_properties

# %% Movingbubbles - Create random dataset
from d3blocks import D3Blocks
d3 = D3Blocks()

df = d3.import_example('random_time', n=10000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-2-2000 23:59:59")

# # Compute delta (this is automatically done if not available)
# df = d3.compute_time_delta(df, sample_id='sample_id', datetime='datetime', state='state')
# d3.node_properties

# Make the moving bubbles
d3.movingbubbles(df, center='Travel', datetime='datetime', state='state', sample_id='sample_id', speed={"slow": 1000, "medium": 200, "fast": 10}, cmap='Set1', filepath='movingbubbles.html')


# %% Moving bubbles
d3 = D3Blocks()
# Import example
df = d3.import_example('random_time', n=10000, c=300, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
# standardize the time per sample id.
# df = d3.standardize(df, sample_id='sample_id', datetime='datetime')
# Make the moving bubbles
d3.movingbubbles(df, datetime='datetime', state='state', sample_id='sample_id', center='Travel', speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='c://temp/movingbubbles.html', cmap='Set1')
# d3.movingbubbles(df, datetime='datetime_norm', state='state', sample_id='sample_id', center='Travel', speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='c://temp/movingbubbles.html')


# %% Movingbubbles - Create random dataset
from d3blocks import D3Blocks
d3 = D3Blocks()

df = d3.import_example('random_time', n=10000, c=100, date_start="1-1-2000 00:10:05", date_stop="1-2-2000 23:59:59")

# # Compute delta (this is automatically done if not available)
# df = d3.compute_time_delta(df, sample_id='sample_id', datetime='datetime', state='state')
# d3.node_properties

# Make the moving bubbles
d3.movingbubbles(df, center='Travel', datetime='datetime', state='state', sample_id='sample_id', speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='movingbubbles.html', cmap='Set1')


# %% Moving bubbles
from d3blocks import D3Blocks

d3 = D3Blocks()
# Import example
# df = d3.import_example('movingbubbles')
df = d3.import_example('random_time', n=10000, c=300, date_start="1-1-2000 00:10:05", date_stop="1-1-2000 23:59:59")
# standardize the time per sample id.
# df = d3.standardize(df, sample_id='sample_id', datetime='datetime')

# Make the moving bubbles
d3.movingbubbles(df, speed={"slow": 1000, "medium": 200, "fast": 10}, filepath='c://temp/movingbubbles.html')

states = "{'index': '0', 'short': 'Sleeping', 'desc': 'Sleeping'}, {'index': '1', 'short': 'Personal Care', 'desc': 'Personal Care'}, {'index': '2', 'short': 'Eating & Drinking', 'desc': 'Eating and Drinking'}, {'index': '3', 'short': 'Education', 'desc': 'Education'}, {'index': '4', 'short': 'Work', 'desc': 'Work and Work-Related Activities'}, {'index': '5', 'short': 'Housework', 'desc': 'Household Activities'}, {'index': '6', 'short': 'Household Care', 'desc': 'Caring for and Helping Household Members'}, {'index': '7', 'short': 'Non-Household Care', 'desc': 'Caring for and Helping Non-Household Members'}, {'index': '8', 'short': 'Shopping', 'desc': 'Consumer Purchases'}, {'index': '9', 'short': 'Pro. Care Services', 'desc': 'Professional and Personal Care Services'}, {'index': '10', 'short': 'Leisure', 'desc': 'Socializing, Relaxing, and Leisure'}, {'index': '11', 'short': 'Sports', 'desc': 'Sports, Exercise, and Recreation'}, {'index': '12', 'short': 'Religion', 'desc': 'Religious and Spiritual Activities'}, {'index': '13', 'short': 'Volunteering', 'desc': 'Volunteer Activities'}, {'index': '14', 'short': 'Phone Calls', 'desc': 'Telephone Calls'}, {'index': '15', 'short': 'Misc.', 'desc': 'Other'}, {'index': '16', 'short': 'Traveling', 'desc': 'Traveling'}"

# %%
