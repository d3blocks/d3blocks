"""Blocks with Kubernetes and open-source icons, created in loops.

The vendor icons need: pip install diagrams
Run: python examples/architecture_kubernetes.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    Cluster,
    Diagram,
    Edge,
    System,
    Users,
    k8s,
    onprem,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "Microservices on Kubernetes",
    subtitle="GitOps deployment",
    support=None,
    dark_mode="auto",
    **output,
):
    users = Users("Users")
    repository = onprem.vcs.Github("Manifests")
    with Cluster("Kubernetes cluster"):
        ingress = k8s.network.Ingress("Ingress", tech="NGINX")
        with System("Namespace: shop") as shop:
            services = {
                name: k8s.compute.Deploy(name, tech="3 replicas")
                for name in ("catalog", "cart", "payments")
            }
        with System("Namespace: data"):
            kafka = onprem.queue.Kafka("Events")
            database = k8s.compute.StatefulSet("PostgreSQL", tech="StatefulSet")
            volume = k8s.storage.PVC("Volume", tech="100 GiB")
        with System("Namespace: platform"):
            argo = onprem.gitops.ArgoCD("Argo CD")
            prometheus = onprem.monitoring.Prometheus("Prometheus")

    users >> Edge(protocol="HTTPS/443", step=1) >> ingress
    # One Edge can annotate a whole list; equal steps are played together.
    ingress >> Edge(protocol="HTTP", step=2) >> list(services.values())
    (
        [services["catalog"], services["cart"]]
        >> Edge(protocol="TCP/5432", kind="data", step=3)
        >> database
    )
    services["payments"] >> Edge("PaymentReceived", kind="async", step=3) >> kafka
    database >> Edge(kind="data") >> volume
    argo >> Edge("Pull", kind="operations") >> repository
    argo >> Edge("Sync", kind="operations") >> shop
    prometheus >> Edge("Scrape", kind="operations") >> shop
