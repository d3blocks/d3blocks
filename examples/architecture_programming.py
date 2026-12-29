"""Blocks with language and framework icons: the code behind a web application.

The vendor icons need: pip install diagrams
Run: python examples/architecture_programming.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    Cache,
    Cluster,
    Database,
    Diagram,
    Edge,
    EventBus,
    System,
    User,
    programming,
)

framework, language = programming.framework, programming.language
output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "Application stack",
    subtitle="Languages and frameworks per component",
    support=None,
    dark_mode=False,
    **output,
):
    user = User("Customer")
    with System("Clients"):
        web = framework.React("Web app", tech="React, TypeScript")
        mobile = framework.Flutter("Mobile app", tech="Flutter, Dart")
    with Cluster("Backend"):
        graph = framework.GraphQL("API", tech="GraphQL, Node.js")
        orders = framework.FastAPI("Orders", tech="FastAPI, Python")
        billing = framework.Spring("Billing", tech="Spring, Java")
        search = language.Rust("Search index", tech="Rust")
        mailer = language.Go("Notifications", tech="Go")
        events = EventBus("Events")
    with System("Data"):
        database = Database("Orders and invoices", tech="SQL")
        cache = Cache("Sessions")

    user >> [web, mobile]
    [web, mobile] >> Edge("Query", protocol="HTTPS", step=1) >> graph
    graph >> Edge("Session", kind="data", step=2) >> cache
    graph >> Edge("Place order", protocol="REST", step=3) >> orders
    graph >> Edge("Find", protocol="gRPC") >> search
    orders >> Edge("Charge", protocol="gRPC", step=4) >> billing
    [orders, billing] >> Edge(kind="data", step=5) >> database
    orders >> Edge("OrderPlaced", kind="async", step=6) >> events
    events >> Edge(kind="async", step=7) >> [mailer, search]
