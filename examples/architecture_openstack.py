"""Blocks with OpenStack icons: what happens when a server is launched in a private cloud.

The vendor icons need: pip install diagrams
Run: python examples/architecture_openstack.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import (
    SAN,
    Cluster,
    Diagram,
    Edge,
    OnPremises,
    Rack,
    System,
    Users,
    VirtualMachine,
    onprem,
    openstack,
)

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

with Diagram(
    "OpenStack private cloud",
    subtitle="Launching a server",
    support=None,
    dark_mode=False,
    **output,
):
    operators = Users("Project members")
    with OnPremises("Data centre"):
        with Cluster("Control plane"):
            horizon = openstack.frontend.Horizon("Dashboard", tech="Horizon")
            heat = openstack.orchestration.Heat("Orchestration", tech="Heat")
            nova = openstack.compute.Nova("Compute API", tech="Nova")
            keystone = openstack.sharedservices.Keystone("Identity", tech="Keystone")
            with System("Shared services"):
                glance = openstack.sharedservices.Glance("Images", tech="Glance")
                neutron = openstack.networking.Neutron("Networking", tech="Neutron")
                cinder = openstack.storage.Cinder("Volumes", tech="Cinder")
            rabbit = onprem.queue.RabbitMQ("Message bus", tech="RabbitMQ")
        with Rack("Compute rack"):
            server = VirtualMachine("New server", tech="KVM")
        ceph = SAN("Storage cluster", tech="Ceph")

    operators >> Edge("Launch stack", protocol="HTTPS", step=1) >> horizon
    horizon >> Edge("Get token", kind="security", step=2) >> keystone
    horizon >> Edge("Create stack", step=3) >> heat >> Edge("Boot", step=4) >> nova
    nova >> Edge("Image", kind="data", step=5) >> glance
    nova >> Edge("Port", step=6) >> neutron
    nova >> Edge("Volume", step=7) >> cinder
    nova >> Edge("Schedule", kind="async", step=8) >> rabbit
    rabbit >> Edge("Spawn", kind="async", step=9) >> server
    [glance, cinder] >> Edge(protocol="RBD", kind="data") >> ceph
