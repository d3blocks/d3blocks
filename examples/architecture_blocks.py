"""Architecture as code: blocks, boundaries and >>.

The vendor icons need: pip install diagrams
Run: python examples/architecture_blocks.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    VPC,
    Cloud,
    Cluster,
    Diagram,
    Edge,
    PrivateSubnet,
    PublicSubnet,
    Region,
    User,
    aws,
    onprem,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "Order platform",
    subtitle="Written with blocks",
    support=None,
    dark_mode=False,
    **output,
):
    customer = User("Customer", tech="Browser")
    with Cloud("AWS account: production"):
        cdn = aws.network.CloudFront("CDN")
        with Region("eu-west-1"):
            with VPC("VPC 10.0.0.0/16"):
                with PublicSubnet("Public subnet"):
                    alb = aws.network.ElbApplicationLoadBalancer(
                        "Load balancer", tech="ALB"
                    )
                with PrivateSubnet("Private subnet"), Cluster("EKS cluster") as cluster:
                    web = aws.compute.EKS("Web shop", tech="Next.js")
                    orders = aws.compute.EKS("Orders API", tech="FastAPI")
                    worker = aws.compute.EKS("Fulfilment worker", tech="Python")
                with PrivateSubnet("Data subnet"):
                    cache = aws.database.ElastiCache("Session cache")
                    db = aws.database.Aurora("Orders database")
            events = aws.integration.Eventbridge("Event bus")
            queue = aws.integration.SQS("Order queue")
            invoices = aws.storage.S3("Invoices")
    grafana = onprem.monitoring.Grafana("Dashboards")

    data = Edge(protocol="TCP/5432", kind="data")
    customer >> Edge("Open shop", protocol="HTTPS/443", step=1) >> cdn
    cdn >> Edge("API calls", step=2) >> alb >> web
    alb >> Edge("Place order", step=3) >> orders
    web >> Edge("Sessions", kind="data") >> cache
    orders >> Edge("Store order", kind="data", step=4) >> db
    orders >> Edge("OrderPlaced", kind="async", step=5) >> events
    (
        events
        >> Edge(kind="async")
        >> queue
        >> Edge("Fulfil", kind="async", step=6)
        >> worker
    )
    worker >> data >> db
    worker >> Edge("Write PDF", kind="data", step=7) >> invoices
    cluster >> Edge("Metrics", kind="operations") >> grafana
