"""Blocks with the bundled icons only: an on-premises data centre with a recovery site.

Shows a DMZ, VLANs, a rack, a virtualisation cluster and replication between sites.
Run: python examples/architecture_onprem.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    DMZ,
    SAN,
    VLAN,
    VPN,
    Backup,
    Cluster,
    Database,
    Diagram,
    Edge,
    Firewall,
    Identity,
    LoadBalancer,
    Monitoring,
    OnPremises,
    Rack,
    Switch,
    Users,
    VirtualMachine,
    Workstation,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "On-premises data centre",
    subtitle="Primary and recovery site",
    support=None,
    dark_mode=False,
    **output,
):
    customers = Users("Customers", tech="Internet")
    staff = Workstation("Remote staff", tech="Laptop")

    with OnPremises("Primary data centre"):
        with DMZ("DMZ, VLAN 10"):
            edge = Firewall("Edge firewall", tech="HA pair")
            proxy = LoadBalancer("Reverse proxy", tech="HAProxy")
            vpn = VPN("VPN gateway", tech="IPsec")
        core = Switch("Core switch", tech="2 x 100 GbE")
        with VLAN("Applications, VLAN 20"), Cluster("Virtualisation cluster"):
            portal = VirtualMachine("Portal", tech="2 VMs")
            erp = VirtualMachine("ERP", tech="4 VMs")
        with VLAN("Management, VLAN 40"):
            directory = Identity("Directory", tech="LDAP, Kerberos")
            monitoring = Monitoring("Monitoring", tech="SNMP")
        with Rack("Rack B4, VLAN 30"):
            database = Database("ERP database", tech="Active node")
            storage = SAN("Storage array", tech="Fibre Channel")
            backup = Backup("Backup", tech="Nightly")

    with OnPremises("Recovery site"):
        standby = Database("ERP database", tech="Standby", name="Standby database")
        vault = Backup("Off-site copy", tech="Immutable")

    customers >> Edge("Open portal", protocol="TCP/443", step=1) >> edge
    edge >> Edge(protocol="TCP/443", step=2) >> proxy
    proxy >> Edge(protocol="TCP/8443", step=3) >> core
    staff >> Edge("Tunnel", protocol="UDP/500", kind="security") >> vpn >> core
    core >> Edge(protocol="VLAN 20", step=4) >> [portal, erp]
    core >> Edge("Sign in", protocol="TCP/636", kind="security") >> directory
    core >> Edge("Traps", protocol="UDP/162", kind="operations") >> monitoring
    erp >> Edge("Orders", protocol="TCP/1521", kind="data", step=5) >> database
    database >> Edge("Blocks", protocol="FC", kind="data", step=6) >> storage
    storage >> Edge("Snapshot", kind="operations") >> backup
    database >> Edge("Log shipping", kind="async") >> standby
    backup >> Edge("Copy", kind="async") >> vault
