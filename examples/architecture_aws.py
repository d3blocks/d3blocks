"""Architecture block: an order platform on AWS.

Run: python examples/architecture_aws.py [output.html]
"""

import sys

import pandas as pd

from d3blocks import D3Blocks

connections = pd.DataFrame(
    [
        # source, target, label, protocol, step, kind
        ("customer", "cdn", "Open shop", "HTTPS/443", 1, "sync"),
        ("customer", "idp", "Sign in", "OIDC", None, "security"),
        ("cdn", "alb", "API calls", "HTTPS/443", 2, "sync"),
        ("alb", "web", None, "HTTP/8080", None, "sync"),
        ("alb", "orders", "Place order", "HTTP/8000", 3, "sync"),
        ("web", "cache", "Sessions", "TCP/6379", None, "data"),
        ("orders", "db", "Store order", "TCP/5432", 4, "data"),
        ("orders", "bus", "OrderPlaced", None, 5, "async"),
        ("bus", "queue", None, None, None, "async"),
        ("queue", "worker", "Fulfil", None, 6, "async"),
        ("worker", "db", "Update status", "TCP/5432", None, "data"),
        ("worker", "invoices", "Write PDF", "HTTPS", 7, "data"),
        ("cluster", "monitoring", "Metrics and logs", "OTLP", None, "operations"),
    ],
    columns=["source", "target", "label", "protocol", "step", "kind"],
)

nodes = {
    "customer": {"label": "Customer", "tech": "Browser", "icon": "user"},
    "idp": {"label": "Identity provider", "tech": "Auth0", "icon": "identity"},
    "cdn": {"label": "CDN", "tech": "CloudFront", "icon": "cdn", "group": "aws"},
    "alb": {
        "label": "Load balancer",
        "tech": "ALB",
        "icon": "loadbalancer",
        "group": "public",
    },
    "web": {
        "label": "Web shop",
        "tech": "Next.js",
        "icon": "service",
        "group": "cluster",
    },
    "orders": {
        "label": "Orders API",
        "tech": "FastAPI",
        "icon": "container",
        "group": "cluster",
    },
    "worker": {
        "label": "Fulfilment worker",
        "tech": "Python",
        "icon": "worker",
        "group": "cluster",
    },
    "cache": {
        "label": "Session cache",
        "tech": "ElastiCache",
        "icon": "cache",
        "group": "data",
    },
    "db": {
        "label": "Orders database",
        "tech": "Aurora PostgreSQL",
        "icon": "database",
        "group": "data",
    },
    "bus": {
        "label": "Event bus",
        "tech": "EventBridge",
        "icon": "eventbus",
        "group": "region",
    },
    "queue": {
        "label": "Order queue",
        "tech": "SQS",
        "icon": "queue",
        "group": "region",
    },
    "invoices": {
        "label": "Invoices",
        "tech": "S3",
        "icon": "storage",
        "group": "region",
    },
    "monitoring": {
        "label": "Monitoring",
        "tech": "CloudWatch",
        "icon": "monitoring",
        "group": "region",
    },
}

groups = {
    "aws": {"label": "AWS account: production", "type": "cloud"},
    "region": {"label": "eu-west-1", "type": "region", "parent": "aws"},
    "vpc": {"label": "VPC 10.0.0.0/16", "type": "vpc", "parent": "region"},
    "public": {"label": "Public subnet", "type": "public_subnet", "parent": "vpc"},
    "private": {"label": "Private subnet", "type": "private_subnet", "parent": "vpc"},
    "cluster": {"label": "EKS cluster", "type": "cluster", "parent": "private"},
    "data": {"label": "Data subnet", "type": "private_subnet", "parent": "vpc"},
}

if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else "architecture_aws.html"
    d3 = D3Blocks(frame=False, support=None)
    d3.architecture(
        connections,
        nodes=nodes,
        groups=groups,
        title="Order platform",
        subtitle="Production, eu-west-1",
        dark_mode=False,
        filepath=output,
        showfig=len(sys.argv) < 2,
    )
