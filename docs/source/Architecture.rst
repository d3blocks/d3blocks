Architecture
#############

.. automethod:: d3blocks.d3blocks.D3Blocks.architecture


Playground
**********

Write a diagram as code and see it while typing:

.. code:: console

	python -m d3blocks.architecture.playground

Search the blocks on the left and click one to add it to the code. Drag blocks in the diagram and use
**Save positions** to write the new layout into the code. The code you type runs as Python on your own
computer; the page is not reachable from other computers. Options: ``--port`` and ``--no-browser``.


Diagram as code
***************

``>>`` and ``<<`` connect blocks, and a ``with`` statement puts blocks inside a boundary.

.. code:: python

	from d3blocks.architecture.blocks import Cloud, Database, Diagram, Edge, Service, User

	with Diagram("Web shop", filepath="webshop.html", support=None):
	    user = User("Customer")
	    with Cloud("Production"):
	        api = Service("API", tech="Python")
	        db = Database("Orders", tech="SQL")
	    user >> Edge("Place order", protocol="HTTPS", step=1) >> api
	    api >> Edge("Store", kind="data", step=2) >> db


DataFrame input
***************

The same diagram from a DataFrame of connections. Only ``source`` and ``target`` are required.

.. code:: python

	import pandas as pd
	from d3blocks import D3Blocks

	df = pd.DataFrame(
	    [
	        ("Customer", "API", "Place order", "HTTPS", "sync", 1),
	        ("API", "Orders", "Store", None, "data", 2),
	    ],
	    columns=["source", "target", "label", "protocol", "kind", "step"],
	)
	nodes = {
	    "Customer": {"icon": "user"},
	    "API": {"icon": "service", "tech": "Python", "group": "Production"},
	    "Orders": {"icon": "database", "tech": "SQL", "group": "Production"},
	}

	d3 = D3Blocks(support=None)
	d3.architecture(
	    df,
	    nodes=nodes,
	    groups={"Production": {"type": "cloud"}},
	    title="Web shop",
	    filepath="webshop.html",
	)


Vendor icons
************

Icons of AWS, Azure, Google Cloud, Kubernetes, OpenStack and others are read from the optional
`diagrams <https://diagrams.mingrammer.com>`_ package (``pip install diagrams``). Graphviz is not needed.

.. code:: python

	from d3blocks.architecture.blocks import Diagram, aws

	with Diagram("Web service", support=None):
	    aws.network.ELB("lb") >> aws.compute.EC2("web") >> aws.database.RDS("userdb")

In a DataFrame, use the same path as icon: ``{"web": {"icon": "aws.compute.EC2"}}``.

More examples are in the ``examples`` folder: ``architecture_*.py``.


.. include:: add_bottom.add
