"""Blocks with Azure icons: an on-premises data centre connected to the cloud.

Shows two-way connections, connections between boundaries and own colours.
The vendor icons need: pip install diagrams
Run: python examples/architecture_hybrid.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    VPC,
    Cloud,
    Diagram,
    Edge,
    Firewall,
    OnPremises,
    PrivateSubnet,
    PublicSubnet,
    Router,
    Server,
    Users,
    azure,
    onprem,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "Hybrid landing zone",
    subtitle="Data centre and Azure",
    support=None,
    dark_mode=False,
    **output,
):
    with OnPremises("Data centre"):
        employees = Users("Employees")
        erp = Server("ERP", tech="Windows Server")
        oracle = onprem.database.Oracle("Finance database")
        router = Router("VPN device", tech="IPsec")
    with Cloud("Azure subscription"):
        entra = azure.identity.AzureActiveDirectory("Entra ID", tech="Single sign-on")
        with VPC("Hub network", color="#0078d4"):
            vpn = azure.network.VirtualNetworkGateways(
                "VPN gateway", tech="Route based"
            )
            firewall = Firewall("Firewall", tech="Allow list")
        with VPC("Spoke network", color="#0078d4") as spoke:
            with PublicSubnet("Ingress"):
                entry = azure.network.ApplicationGateway("App gateway", tech="WAF")
            with PrivateSubnet("Workload"):
                aks = azure.compute.AKS("Portal", tech="AKS")
                sql = azure.database.SQLDatabases("Portal data", tech="Azure SQL")
        vault = azure.security.KeyVaults("Secrets", tech="Key Vault")

    employees >> Edge("Open portal", step=1) >> router
    erp >> Edge(kind="data") >> oracle
    erp >> router
    (
        router
        >> Edge(
            "Site-to-site tunnel",
            protocol="IPsec",
            step=2,
            bidirectional=True,
            color="#8a6d4b",
        )
        >> vpn
    )
    vpn >> firewall >> Edge("Inspected traffic", step=3) >> entry >> aks
    aks >> Edge(protocol="TCP/1433", kind="data", step=4) >> sql
    aks >> Edge("Tokens", kind="security") >> entra
    spoke >> Edge("Managed identity", kind="security") >> vault
