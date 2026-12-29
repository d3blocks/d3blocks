"""Enterprise architecture on one page: areas and text boxes instead of icons.

Shows areas arranged in columns, a box that spans the full width, connected boxes
placed by row and column, and arrows between whole areas.
Run: python examples/architecture_enterprise.py [output.html]
"""

import sys

from d3blocks.architecture.blocks import Area, Box, Diagram, Edge

output = {"filepath": sys.argv[1], "show": False} if len(sys.argv) > 1 else {}

TEAL, BLUE, VIOLET, AMBER, SLATE = "#2f7d7a", "#3a6ea5", "#7a5ba6", "#b7791f", "#5b6b7c"

with Diagram(
    "Enterprise architecture",
    subtitle="How intent becomes design",
    support=None,
    dark_mode=False,
    show_legend=False,
    columns=2,
    **output,
):
    with Area("Environment", color=SLATE, fill=0.06):
        with Area("Influencers", color=SLATE) as influencers:
            Box("Competitive pressure")
            Box("Market opportunity")
            Box("Business trends")
            Box("Legislation")
        partners = Box("Partners")

    with Area("Enterprise", color=SLATE, fill=0.06, columns=1):
        with Area("Business intent", color=AMBER, fill=0.1, columns=3):
            with Area("Drivers", color=AMBER) as drivers:
                with Area("Mission", color=AMBER):
                    Box("Vision and principles")
                with Area("Strategy", color=AMBER):
                    Box("Objectives and goals")

            with Area("Business model", color=VIOLET) as model:
                revenue = Box("Revenue and cost", row=0, col=1)
                resources = Box("Resources", row=1, col=0)
                value = Box("Value proposition", row=1, col=1)
                relations = Box("Customer relations", row=1, col=2)
                supply = Box("Partner types", row=2, col=1)
                channels = Box("Channels", row=2, col=2)
                customers = Box("Customer types", row=2, col=3)
                value >> [revenue, resources, relations]
                relations >> channels
                supply >> channels >> customers >> relations

            with Area("Operating model", color=BLUE, columns=2) as operating:
                Box("Replication")
                Box("Unification")
                Box("Diversification")
                Box("Coordination")

        with Area("Business design", color=TEAL, fill=0.1, columns=3):
            with Area("Governance", color=TEAL, columns=3, span=3) as governance:
                Box("Architecture governance")
                Box("IT governance")
                Box("Policies and procedures")
            capabilities = Box("Business capabilities")
            people = Box("People")
            processes = Box("Business processes")
            Box("Technology", span=3, color=SLATE)

    influencers >> drivers >> model
    partners >> Edge(bidirectional=True) >> model
    model >> governance
    operating >> governance
    governance >> [capabilities, people, processes]
    capabilities >> Edge(bidirectional=True) >> people
    people >> Edge(bidirectional=True) >> processes
