"""Vendor blocks (AWS, Azure, GCP, Kubernetes, ...) read from the optional ``diagrams`` package.

The icons are not part of d3blocks. They are looked up in an installed copy of
https://github.com/mingrammer/diagrams and embedded in the chart. Graphviz is
not used.

Library     : d3blocks
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""

import importlib
import inspect
from pathlib import Path

INSTALL_HINT = (
    "Vendor blocks need the icons of the 'diagrams' package: pip install diagrams"
)


def vendor_module(path):
    """Module ``diagrams.<path>``; ImportError with a hint when diagrams is missing."""
    try:
        importlib.import_module("diagrams")
    except ImportError as error:
        raise ImportError(INSTALL_HINT) from error
    return importlib.import_module("diagrams." + path)


def vendor_blocks(path):
    """Block classes with an icon in a module such as 'aws.compute', as {name: class}."""
    return {
        name: cls
        for name, cls in vars(vendor_module(path)).items()
        if inspect.isclass(cls)
        and not name.startswith("_")
        and getattr(cls, "_icon", None)
    }


def vendor_icon(name):
    """Icon file of a block such as 'aws.compute.EC2'; ValueError when it does not exist."""
    path, _, block = name.rpartition(".")
    try:
        blocks = vendor_blocks(path)
    except ModuleNotFoundError as error:
        raise ValueError(
            "architecture: vendor module [%s] does not exist." % path
        ) from error
    except ImportError as error:
        raise ValueError(
            "architecture: icon [%s] is not available. %s" % (name, INSTALL_HINT)
        ) from error
    if block not in blocks:
        raise ValueError(
            "architecture: vendor module [%s] has no block [%s]. Choose from %s."
            % (path, block, sorted(blocks))
        )
    root = Path(importlib.import_module("diagrams").__file__).parent.parent
    return root / blocks[block]._icon_dir / blocks[block]._icon
