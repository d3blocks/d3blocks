Architecture
#############

.. automethod:: d3blocks.d3blocks.D3Blocks.architecture


Example
*******

.. raw:: html

    <iframe src="https://raw.githack.com/d3blocks/d3blocks/main/docs/figs/architecture/architecture.html" height="600px" width="100%", frameBorder="0"></iframe>

More in the notebook ``notebooks/architecture.ipynb``.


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


Enterprise and capability maps
******************************

``Box`` is text in a coloured box and ``Area`` a tinted area with a title. With ``columns``, the diagram and
each area arrange their contents in a grid, and areas stretch to line up. Areas can be connected like blocks.

.. code:: python

	from d3blocks.architecture.blocks import Area, Box, Diagram

	with Diagram("Capability map", columns=2, support=None):
	    with Area("Customer", color="#3a6ea5", columns=2) as customer:
	        Box("Marketing")
	        Box("Sales")
	    with Area("Operations", color="#2f7d7a", columns=2) as operations:
	        Box("Planning")
	        Box("Delivery")
	    Box("Technology", span=2)
	    customer >> operations

* ``span=2`` covers two columns; ``row`` and ``col`` choose the cell within an area.
* An area without ``columns`` is laid out automatically when its contents are connected, and stacked otherwise.
* A box takes the colour of its area. Icons and boxes can be mixed.
* Connections of boxes and areas are relationships (``kind="relation"``). Give the legend your own texts with
  ``legend={"relation": "Drives", "data": "Informs"}``.

In DataFrame input, use ``shape="box"`` for nodes, ``type="area"`` for groups, and ``columns`` for both the
groups and ``d3.architecture``. See ``examples/architecture_enterprise.py`` for a complete diagram.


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
In Streamlit, generate the HTML with ``return_html=True`` and embed it with ``st.iframe``; see
``streamlit/architecture_streamlit_demo.py``.


.. include:: add_bottom.add
