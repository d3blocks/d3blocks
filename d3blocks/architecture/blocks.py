"""Write an architecture diagram as code: blocks, boundaries and ``>>``.

>>> from d3blocks.architecture.blocks import Diagram, Edge, Cloud, PrivateSubnet, User, aws
>>>
>>> with Diagram('Order service'):
>>>     customer = User('Customer')
>>>     with Cloud('Production'):
>>>         gateway = aws.network.APIGateway('API')
>>>         with PrivateSubnet('Private subnet'):
>>>             orders = aws.compute.Lambda('Orders')
>>>             db = aws.database.Dynamodb('Order table')
>>>     customer >> Edge('Place order', protocol='HTTPS', step=1) >> gateway >> orders
>>>     orders >> Edge('Store', kind='data', step=2) >> db

The diagram is drawn by ``D3Blocks.architecture`` when the ``with`` block ends.
Vendor blocks (aws, azure, gcp, k8s, onprem, ...) need ``pip install diagrams``.

Library     : d3blocks
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""

import re
from contextvars import ContextVar

import pandas as pd

from .vendor import vendor_blocks, vendor_module

EDGE_COLUMNS = [
    "source",
    "target",
    "label",
    "protocol",
    "step",
    "kind",
    "color",
    "bidirectional",
]
VENDORS = (
    "alibabacloud",
    "aws",
    "azure",
    "digitalocean",
    "elastic",
    "firebase",
    "gcp",
    "generic",
    "gis",
    "ibm",
    "k8s",
    "oci",
    "onprem",
    "openstack",
    "outscale",
    "programming",
    "saas",
)

_diagram = ContextVar("d3blocks_architecture_diagram", default=None)


# %% Diagram
class Diagram:
    """Collects blocks and connections, and draws them when the ``with`` block ends.

    Parameters
    ----------
    title : str
        Title of the diagram.
    filepath : str, optional
        Output file; default is the title, such as 'order_service.html'. None: do not write a file.
    show : bool, (default: True)
        Open the diagram in the browser.
    support : str or None, optional
        Passed to D3Blocks; None removes the support text from the page.
    verbose : str, (default: 'info')
        Passed to D3Blocks; 'error' hides the progress messages.
    **options
        Any other argument of ``D3Blocks.architecture``: direction, subtitle, positions, dark_mode, animate, ...

    Attributes
    ----------
    d3 : D3Blocks
        The chart after drawing, with editable node_properties and edge_properties.
    html : str
        The generated HTML.

    """

    def __init__(
        self,
        title="Architecture",
        filepath="",
        show=True,
        support="text",
        verbose="info",
        **options,
    ):
        self.title = title
        self.filepath = (
            (re.sub(r"\W+", "_", title).strip("_").lower() or "architecture") + ".html"
            if filepath == ""
            else filepath
        )
        self.show = show
        self.support = support
        self.verbose = verbose
        self.options = options
        self.nodes, self.groups, self.edges = {}, {}, []
        self.d3 = self.html = None
        self._parents = []
        self._token = None

    def __enter__(self):
        self._token = _diagram.set(self)
        return self

    def __exit__(self, exc_type, exc, traceback):
        _diagram.reset(self._token)
        if exc_type is None:
            self.render()

    def tables(self):
        """The input of ``D3Blocks.architecture``: (connections, nodes, groups)."""
        return pd.DataFrame(self.edges, columns=EDGE_COLUMNS), self.nodes, self.groups

    def render(self):
        """Draw the diagram and return the HTML."""
        from ..d3blocks import D3Blocks

        df, nodes, groups = self.tables()
        self.d3 = D3Blocks(frame=False, support=self.support, verbose=self.verbose)
        self.html = self.d3.architecture(
            df,
            nodes=nodes,
            groups=groups,
            title=self.title,
            filepath=self.filepath,
            showfig=self.show,
            return_html=True,
            **self.options,
        )
        return self.html

    def _next_order(self):
        return len(self.nodes) + len(self.groups)

    def _unique(self, name):
        """Names identify saved positions, so they follow the label: 'Worker', 'Worker 2', ..."""
        candidate, i = name, 1
        while candidate in self.nodes or candidate in self.groups:
            i += 1
            candidate = "%s %d" % (name, i)
        return candidate


def _current(what):
    diagram = _diagram.get()
    if diagram is None:
        raise RuntimeError('%s must be created inside "with Diagram(...):".' % what)
    return diagram


# %% Connections
def _as_list(ends):
    return list(ends) if isinstance(ends, (list, tuple)) else [ends]


def _connect(sources, targets, edge=None):
    sources, targets = _as_list(sources), _as_list(targets)
    for end in sources + targets:
        if not isinstance(end, _Connectable):
            raise TypeError(
                "Only blocks and boundaries can be connected; got %r." % (end,)
            )
    attributes = edge.attributes if edge is not None else {}
    for source in sources:
        for target in targets:
            if source.diagram is not target.diagram:
                raise ValueError(
                    "[%s] and [%s] are in different diagrams."
                    % (source.name, target.name)
                )
            source.diagram.edges.append(
                {"source": source.name, "target": target.name, **attributes}
            )


class _Connectable:
    """Operators: ``a >> b``, ``a << b``, ``a >> [b, c]``, ``[a, b] >> c`` and ``a >> Edge(...) >> b``."""

    def __rshift__(self, other):
        if isinstance(other, Edge):
            return other._bind(self, forward=True)
        _connect(self, other)
        return other

    def __lshift__(self, other):
        if isinstance(other, Edge):
            return other._bind(self, forward=False)
        _connect(other, self)
        return other

    def __rrshift__(self, others):
        _connect(others, self)
        return self

    def __rlshift__(self, others):
        _connect(self, others)
        return self


class Edge:
    """Annotated connection, used as ``a >> Edge('Place order', protocol='HTTPS', step=1) >> b``.

    Parameters
    ----------
    label, protocol, step, color, bidirectional
        See the columns of ``D3Blocks.architecture``.
    kind : str, optional
        'sync', 'async', 'data', 'security', 'operations' or 'relation'. Default: 'relation'
        when an end is a Box or Area, otherwise 'sync'.

    """

    def __init__(
        self,
        label=None,
        protocol=None,
        step=None,
        kind=None,
        color=None,
        bidirectional=False,
    ):
        self.attributes = {
            "label": label,
            "protocol": protocol,
            "step": step,
            "kind": kind,
            "color": color,
            "bidirectional": bidirectional,
        }
        self._start, self._forward = None, True

    def _bind(self, start, forward):
        # A copy, so that one Edge can annotate several connections.
        bound = Edge(**self.attributes)
        bound._start, bound._forward = start, forward
        return bound

    def _finish(self, other, forward):
        if self._start is None or self._forward is not forward:
            raise TypeError(
                'Write a connection as "a >> Edge(...) >> b" or "a << Edge(...) << b".'
            )
        _connect(
            *((self._start, other) if forward else (other, self._start)), edge=self
        )
        return other

    def __rshift__(self, other):
        return self._finish(other, True)

    def __lshift__(self, other):
        return self._finish(other, False)

    def __rrshift__(self, others):
        return self._bind(others, forward=True)

    def __rlshift__(self, others):
        return self._bind(others, forward=False)


# %% Blocks and boundaries
class Block(_Connectable):
    """A component.

    Parameters
    ----------
    label : str
        Text below the icon.
    tech : str, optional
        Technology, shown below the label. Vendor blocks default to the name of the service.
    icon : str, optional
        Bundled icon, image file or vendor icon such as 'aws.compute.EC2'.
    name : str, optional
        Unique name (default: the label); used in positions and node_properties.
    **attributes
        color, tooltip, row, col, span and shape ('icon' or 'box').

    """

    icon = "generic"
    tech = None

    def __init__(self, label=None, tech=None, icon=None, name=None, **attributes):
        self.diagram = _current(type(self).__name__)
        label = type(self).__name__ if label is None else str(label)
        self.name = self.diagram._unique(str(name or label))
        if tech is None and self.tech != label:
            tech = self.tech
        parents = self.diagram._parents
        self.diagram.nodes[self.name] = {
            "label": label,
            "tech": tech,
            "icon": str(icon or self.icon),
            "group": parents[-1] if parents else None,
            "order": self.diagram._next_order(),
            **attributes,
        }

    def __repr__(self):
        return "<%s %s>" % (type(self).__name__, self.name)


class Box(Block):
    """Text in a coloured box, without an icon; takes the colour of its area by default.

    Same arguments as Block.

    """

    def __init__(self, label=None, tech=None, name=None, **attributes):
        super().__init__(label, tech=tech, name=name, **{"shape": "box", **attributes})


class Boundary(_Connectable):
    """An area around the blocks created inside ``with Boundary(...):``; may be nested and connected.

    Parameters
    ----------
    label : str
        Text in the header.
    type : str, optional
        Type of boundary, see ``D3Blocks.architecture``.
    color : str, optional
        Overrides the colour of the type.
    name : str, optional
        Unique name (default: the label).
    **attributes
        columns, span, row, col and fill, see ``D3Blocks.architecture``.

    """

    type = "system"

    def __init__(self, label=None, type=None, color=None, name=None, **attributes):
        class_name = self.__class__.__name__
        self.diagram = _current(class_name)
        label = class_name if label is None else str(label)
        self.name = self.diagram._unique(str(name or label))
        parents = self.diagram._parents
        self.diagram.groups[self.name] = {
            "label": label,
            "type": type or self.type,
            "color": color,
            "parent": parents[-1] if parents else None,
            "order": self.diagram._next_order(),
            **attributes,
        }

    def __enter__(self):
        self.diagram._parents.append(self.name)
        return self

    def __exit__(self, *_):
        self.diagram._parents.pop()

    def __repr__(self):
        return "<%s %s>" % (self.__class__.__name__, self.name)


def _block(name, icon, tech=None):
    return type(
        name,
        (Block,),
        {
            "icon": icon,
            "tech": tech,
            "__module__": __name__,
            "__doc__": "Block with the icon %r." % icon,
        },
    )


def _boundary(name, kind):
    return type(
        name,
        (Boundary,),
        {
            "type": kind,
            "__module__": __name__,
            "__doc__": "Boundary of type %r." % kind,
        },
    )


# Compute
Server = _block("Server", "server")
Container = _block("Container", "container")
ComputeCluster = _block("ComputeCluster", "cluster")
Function = _block("Function", "function")
Worker = _block("Worker", "worker")
Service = _block("Service", "service")
VirtualMachine = _block("VirtualMachine", "vm")
# Data
Database = _block("Database", "database")
Cache = _block("Cache", "cache")
Warehouse = _block("Warehouse", "warehouse")
Search = _block("Search", "search")
Analytics = _block("Analytics", "analytics")
ML = _block("ML", "ml")
# Storage
Storage = _block("Storage", "storage")
File = _block("File", "file")
Disk = _block("Disk", "disk")
SAN = _block("SAN", "san")
Backup = _block("Backup", "backup")
# Network
Gateway = _block("Gateway", "gateway")
LoadBalancer = _block("LoadBalancer", "loadbalancer")
CDN = _block("CDN", "cdn")
DNS = _block("DNS", "dns")
Router = _block("Router", "router")
Switch = _block("Switch", "switch")
VPN = _block("VPN", "vpn")
# Security
Firewall = _block("Firewall", "firewall")
Identity = _block("Identity", "identity")
Secret = _block("Secret", "secret")
Key = _block("Key", "key")
# Integration
Queue = _block("Queue", "queue")
EventBus = _block("EventBus", "eventbus")
Stream = _block("Stream", "stream")
Notification = _block("Notification", "notification")
Email = _block("Email", "email")
Scheduler = _block("Scheduler", "scheduler")
# Operations
Monitoring = _block("Monitoring", "monitoring")
Logs = _block("Logs", "logs")
Pipeline = _block("Pipeline", "pipeline")
Repository = _block("Repository", "repository")
# Clients
User = _block("User", "user")
Users = _block("Users", "users")
Browser = _block("Browser", "browser")
Workstation = _block("Workstation", "workstation")
Mobile = _block("Mobile", "mobile")
External = _block("External", "external")

# Boundaries
Cloud = _boundary("Cloud", "cloud")
Region = _boundary("Region", "region")
Zone = _boundary("Zone", "zone")
VPC = _boundary("VPC", "vpc")
PublicSubnet = _boundary("PublicSubnet", "public_subnet")
PrivateSubnet = _boundary("PrivateSubnet", "private_subnet")
Cluster = _boundary("Cluster", "cluster")
SecurityZone = _boundary("SecurityZone", "security")
OnPremises = _boundary("OnPremises", "onprem")
DMZ = _boundary("DMZ", "dmz")
VLAN = _boundary("VLAN", "vlan")
Rack = _boundary("Rack", "rack")
System = _boundary("System", "system")
Area = _boundary("Area", "area")


# %% Vendor blocks
class _Vendor:
    """Namespace such as ``aws`` or ``aws.compute``; its blocks are made on first use."""

    def __init__(self, path):
        self._path = path

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        full = "%s.%s" % (self._path, name)
        if "." in self._path:
            if name not in vendor_blocks(self._path):
                raise AttributeError(
                    "[%s] has no block [%s]; see dir(%s)."
                    % (self._path, name, self._path)
                )
            value = _block(name, full, tech=name)
        else:
            try:
                vendor_module(full)
            except ModuleNotFoundError as error:
                raise AttributeError(
                    "[%s] has no category [%s]; see dir(%s)."
                    % (self._path, name, self._path)
                ) from error
            value = _Vendor(full)
        setattr(self, name, value)
        return value

    def __dir__(self):
        if "." in self._path:
            return sorted(vendor_blocks(self._path))
        import pkgutil

        return sorted(
            m.name for m in pkgutil.iter_modules(vendor_module(self._path).__path__)
        )

    def __repr__(self):
        return "<vendor blocks %s>" % self._path


def __getattr__(name):
    if name in VENDORS:
        value = globals()[name] = _Vendor(name)
        return value
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


def __dir__():
    return sorted(set(globals()) | set(VENDORS))
