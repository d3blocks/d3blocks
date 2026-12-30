"""Pandas input: a data platform described by two tables, placed on a grid.

The tables are inline here; pd.read_csv or a database query works the same way.
Run: python examples/architecture_data_platform.py [output.html]
"""

import io
import sys

import pandas as pd

from d3blocks import D3Blocks

# row and col place every node; leave them out for the automatic layout.
NODES = """name,label,tech,icon,group,row,col
shop,Web shop,PostgreSQL,database,sources,0,0
crm,CRM,REST API,external,sources,1,0
events,Clickstream,Kafka,stream,sources,2,0
batch,Batch ingestion,Airflow,scheduler,platform,0,1
streaming,Stream ingestion,Flink,worker,platform,2,1
raw,Raw,Parquet,storage,lake,0,2
clean,Clean,Iceberg,storage,lake,1,2
curated,Curated,Iceberg,storage,lake,2,2
transform,Transformations,dbt,pipeline,platform,1,3
warehouse,Warehouse,Columnar,warehouse,platform,2,3
dashboards,Dashboards,BI,analytics,consumers,0,4
features,Forecasting,Python,ml,consumers,1,4
reports,Reports,Weekly e-mail,email,consumers,2,4
"""

CONNECTIONS = """source,target,label,step,kind
shop,batch,Nightly,1,data
crm,batch,,,data
events,streaming,,1,async
batch,raw,Load,2,data
streaming,raw,Append,2,async
raw,clean,Validate,3,data
clean,curated,Model,4,data
transform,lake,Runs on,,operations
curated,warehouse,Publish,5,data
warehouse,dashboards,,6,sync
warehouse,features,,6,sync
warehouse,reports,,6,sync
"""

GROUPS = {
    "sources": {"label": "Sources", "type": "onprem"},
    "platform": {"label": "Data platform", "type": "cloud"},
    "lake": {"label": "Lakehouse", "type": "cluster", "parent": "platform"},
    "consumers": {"label": "Consumers", "type": "system"},
}

if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else "architecture_data_platform.html"
    d3 = D3Blocks(frame=False, support=None)
    d3.architecture(
        pd.read_csv(io.StringIO(CONNECTIONS)),
        nodes=pd.read_csv(io.StringIO(NODES)),
        groups=GROUPS,
        title="Data platform",
        subtitle="From two CSV tables",
        dark_mode=False,
        filepath=output,
        showfig=len(sys.argv) < 2,
    )
