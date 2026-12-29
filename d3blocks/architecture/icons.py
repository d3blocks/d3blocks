"""Bundled service icons and boundary styles of the Architecture block.

The glyphs are original, vendor-neutral line drawings on a 24 x 24 grid. Vendor
icon packs (AWS, Azure, GCP, ...) are not redistributed: pass the path of an
SVG or PNG file as ``icon`` instead.

Library     : d3blocks
Github      : https://github.com/d3blocks/d3blocks
License     : GPL3
"""

# Tile colour per icon category.
CATEGORIES = {
    "compute": "#e07a2f",
    "data": "#3f6fd8",
    "storage": "#3f9650",
    "network": "#7c55d6",
    "security": "#d0444f",
    "integration": "#cf4488",
    "operations": "#1f8f96",
    "client": "#5d6b80",
}

_CYLINDER = (
    '<ellipse cx="12" cy="5.5" rx="7" ry="2.5"/>'
    '<path d="M5 5.5v13c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-13"/>'
)

# name: (category, inner SVG drawn with a white stroke)
ICONS = {
    # Compute
    "server": (
        "compute",
        '<rect x="4" y="4" width="16" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="16" height="6.5" rx="1.5"/><path d="M7.5 7.25h.01M7.5 16.75h.01M11 7.25h6M11 16.75h6"/>',
    ),
    "container": (
        "compute",
        '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
    ),
    "cluster": (
        "compute",
        '<circle cx="12" cy="12" r="2.6"/><path d="M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z"/><path d="M12 9.4V3M14.3 13.3l5.5 3.2M9.7 13.3l-5.5 3.2"/>',
    ),
    "function": ("compute", '<path d="M6 4h3.2l6.8 16h3M11.6 10.2L6 20"/>'),
    "worker": (
        "compute",
        '<circle cx="12" cy="12" r="3.2"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    ),
    "service": (
        "compute",
        '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M4 9.5h16M7 7.3h.01M9.5 7.3h.01M9 12.5l-2 2 2 2M15 12.5l2 2-2 2"/>',
    ),
    "vm": (
        "compute",
        '<rect x="3.5" y="4" width="17" height="12" rx="1.5"/><path d="M12 6.500l3.500 1.800v3.400L12 13.500l-3.500-1.800V8.300z"/><path d="M8.500 8.300l3.500 1.800 3.500-1.800M12 10.100v3.400M8 20h8M12 16v4"/>',
    ),
    # Data
    "database": (
        "data",
        _CYLINDER + '<path d="M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5"/>',
    ),
    "cache": ("data", _CYLINDER + '<path d="M13 9.5l-3 4h4l-3 4"/>'),
    "warehouse": (
        "data",
        '<path d="M3.5 9.5L12 4l8.5 5.5V20h-17z"/><path d="M8 20v-4M12 20v-8M16 20v-6"/>',
    ),
    "search": (
        "data",
        '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5M8 10.5h5"/>',
    ),
    "analytics": (
        "data",
        '<path d="M4 4v16h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    ),
    "ml": (
        "data",
        '<circle cx="6" cy="7" r="2"/><circle cx="6" cy="17" r="2"/><circle cx="18" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><path d="M7.6 8.3l2.9 2.4M7.6 15.7l2.9-2.4M14 12h2"/>',
    ),
    # Storage
    "storage": (
        "storage",
        '<ellipse cx="12" cy="6" rx="8" ry="2.6"/><path d="M4 6l2.2 12.6C6.5 20 9 21 12 21s5.500-1 5.800-2.400L20 6"/>',
    ),
    "file": (
        "storage",
        '<path d="M6 3h8l4.500 4.500V21H6z"/><path d="M14 3v4.500h4.500M9 12.500h6M9 16h6"/>',
    ),
    "disk": (
        "storage",
        '<rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="12" cy="10.500" r="3.500"/><path d="M7.500 17h.01M11 17h5.500"/>',
    ),
    "san": (
        "storage",
        '<rect x="3.5" y="4" width="17" height="16" rx="1.5"/><path d="M3.500 9.300h17M3.500 14.700h17M7 6.700h6M7 12h6M7 17.300h6M17 6.700h.01M17 12h.01M17 17.300h.01"/>',
    ),
    "backup": (
        "storage",
        '<path d="M4.500 12a7.500 7.500 0 107.500-7.500c-2.600 0-4.800 1.200-6.200 3.200"/><path d="M5.500 3.500v4.500H10M12 8v4.300l3 1.700"/>',
    ),
    # Network
    "gateway": (
        "network",
        '<path d="M4 20V9a8 6 0 0116 0v11"/><path d="M4 20h4V11M20 20h-4V11M10 15h4M12.500 13l2 2-2 2"/>',
    ),
    "loadbalancer": (
        "network",
        '<circle cx="12" cy="5.500" r="2.500"/><circle cx="5" cy="18.500" r="2"/><circle cx="12" cy="18.500" r="2"/><circle cx="19" cy="18.500" r="2"/><path d="M12 8v8.500M12 12H5v4.500M12 12h7v4.500"/>',
    ),
    "cdn": (
        "network",
        '<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17"/>',
    ),
    "dns": (
        "network",
        '<path d="M12 3v18M12 5h6l2.500 2.500L18 10h-6M12 12H6l-2.500 2.500L6 17h6"/>',
    ),
    "router": (
        "network",
        '<circle cx="12" cy="12" r="8.500"/><path d="M7 10h7M12 8l2 2-2 2M17 14.500h-7M12 12.500l-2 2 2 2"/>',
    ),
    "switch": (
        "network",
        '<rect x="2.500" y="8" width="19" height="8.500" rx="1.500"/><path d="M6 13v.01M9 13v.01M12 13v.01M15 13v.01M18 13v.01M6 10.700h3"/><path d="M7 5h10M15 3l2 2-2 2M17 19.500H7M9 17.700l-2 1.800 2 1.800"/>',
    ),
    "vpn": (
        "network",
        '<path d="M2.500 9.500h6M2.500 14.500h6M15.500 9.500h6M15.500 14.500h6"/><rect x="8.500" y="10.500" width="7" height="6" rx="1"/><path d="M10 10.500V9a2 2 0 014 0v1.500"/>',
    ),
    # Security
    "firewall": (
        "security",
        '<rect x="3.500" y="5" width="17" height="14" rx="1"/><path d="M3.500 9.700h17M3.500 14.300h17M9 5v4.700M15 5v4.700M12 9.700v4.600M9 14.300V19M15 14.300V19"/>',
    ),
    "identity": (
        "security",
        '<path d="M12 3l7.500 3v5.500c0 4.500-3 7.700-7.500 9.500-4.500-1.800-7.500-5-7.500-9.500V6z"/><circle cx="12" cy="10" r="2.200"/><path d="M8.300 16c.6-2 2-3 3.700-3s3.100 1 3.700 3"/>',
    ),
    "secret": (
        "security",
        '<rect x="5" y="11" width="14" height="9.500" rx="2"/><path d="M8 11V8a4 4 0 018 0v3M12 14.700v2.300"/>',
    ),
    "key": (
        "security",
        '<circle cx="8" cy="15" r="4"/><path d="M11 12l8.500-8.500M16 7l3 3M13.500 9.500l2 2"/>',
    ),
    # Integration
    "queue": (
        "integration",
        '<path d="M3 7h18M3 17h18"/><rect x="5" y="9.500" width="3.600" height="5"/><rect x="10.200" y="9.500" width="3.600" height="5"/><rect x="15.400" y="9.500" width="3.600" height="5"/>',
    ),
    "eventbus": (
        "integration",
        '<path d="M3 12h18M7 12V6M12 12v6M17 12V6"/><circle cx="7" cy="4.700" r="1.500"/><circle cx="12" cy="19.300" r="1.500"/><circle cx="17" cy="4.700" r="1.500"/>',
    ),
    "stream": (
        "integration",
        '<path d="M3 7.500c3-3 6 3 9 0s6 3 9 0M3 12.500c3-3 6 3 9 0s6 3 9 0M3 17.500c3-3 6 3 9 0s6 3 9 0"/>',
    ),
    "notification": (
        "integration",
        '<path d="M6 16.500V11a6 6 0 0112 0v5.500l1.500 1.500h-15zM10 20.500h4"/>',
    ),
    "email": (
        "integration",
        '<rect x="3.500" y="5.500" width="17" height="13" rx="1.500"/><path d="M4 7l8 6.500L20 7"/>',
    ),
    "scheduler": (
        "integration",
        '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>',
    ),
    # Operations
    "monitoring": (
        "operations",
        '<rect x="3.500" y="4" width="17" height="12.500" rx="1.500"/><path d="M6.500 11h2.500l1.500-3.500 2.500 6 1.500-2.500h3M9 20h6"/>',
    ),
    "logs": ("operations", '<path d="M5 5h14M5 9.700h14M5 14.300h9M5 19h11"/>'),
    "pipeline": (
        "operations",
        '<circle cx="5.500" cy="12" r="2.300"/><circle cx="18.500" cy="6" r="2.300"/><circle cx="18.500" cy="18" r="2.300"/><path d="M7.800 12H12M12 12c2.500 0 1.500-6 4.200-6M12 12c2.500 0 1.500 6 4.200 6"/>',
    ),
    "repository": (
        "operations",
        '<circle cx="7" cy="5.500" r="2"/><circle cx="7" cy="18.500" r="2"/><circle cx="17" cy="8.500" r="2"/><path d="M7 7.500v9M17 10.500c0 4-10 2-10 6"/>',
    ),
    # Clients and everything outside the system
    "user": (
        "client",
        '<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.7-4.500 3.500-6.500 7.500-6.500s6.800 2 7.500 6.500"/>',
    ),
    "users": (
        "client",
        '<circle cx="9" cy="8.500" r="3.500"/><path d="M2.500 19.500c.6-3.900 3-5.500 6.500-5.500s5.900 1.600 6.500 5.500M15.500 5.300a3.500 3.500 0 010 6.400M17.500 14.300c2.300.6 3.600 2.200 4 5.200"/>',
    ),
    "browser": (
        "client",
        '<rect x="3" y="4.500" width="18" height="15" rx="2"/><path d="M3 9h18M6 6.800h.01M8.500 6.800h.01"/>',
    ),
    "workstation": (
        "client",
        '<rect x="3" y="4.500" width="13" height="10" rx="1.500"/><path d="M9.500 14.500V18M6.500 18h6"/><rect x="18" y="4.500" width="3.500" height="13.500" rx="1"/><path d="M19.700 7.500h.01"/>',
    ),
    "mobile": (
        "client",
        '<rect x="7" y="2.500" width="10" height="19" rx="2"/><path d="M11 18.500h2"/>',
    ),
    "external": (
        "client",
        '<path d="M4 21V6l8-3v18M12 9h8v12M2.500 21h19M7 9h2M7 13h2M7 17h2M15 13h2M15 17h2"/>',
    ),
    "generic": (
        "client",
        '<rect x="4.500" y="4.500" width="15" height="15" rx="3"/><path d="M9 12h6"/>',
    ),
}

# Boundary types: border colour, dash pattern, fill strength and the badge glyph.
BOUNDARIES = {
    # A tinted area with a title and no badge, for enterprise and capability maps.
    "area": {
        "color": "#4a7f86",
        "dash": "",
        "fill": 0.2,
        "glyph": '<rect x="3.500" y="5" width="17" height="14" rx="2"/><path d="M6.500 8.500h6"/>',
    },
    "cloud": {
        "color": "#64748b",
        "dash": "",
        "fill": 0.03,
        "glyph": '<path d="M7 18.500a4.500 4.500 0 01-.5-9 6 6 0 0111.500 1 4 4 0 01-.5 8z"/>',
    },
    "region": {
        "color": "#1f8f96",
        "dash": "3 4",
        "fill": 0.0,
        "glyph": ICONS["cdn"][1],
    },
    "zone": {
        "color": "#3f7fd0",
        "dash": "8 5",
        "fill": 0.0,
        "glyph": '<path d="M12 21s7-6.500 7-11.500a7 7 0 00-14 0C5 14.500 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',
    },
    "vpc": {"color": "#7c55d6", "dash": "", "fill": 0.04, "glyph": ICONS["router"][1]},
    "public_subnet": {
        "color": "#4d9a3a",
        "dash": "",
        "fill": 0.09,
        "glyph": '<rect x="5" y="11" width="14" height="9.500" rx="2"/><path d="M8 11V8a4 4 0 017.500-2"/>',
    },
    "private_subnet": {
        "color": "#2f87b8",
        "dash": "",
        "fill": 0.09,
        "glyph": ICONS["secret"][1],
    },
    "cluster": {
        "color": "#e07a2f",
        "dash": "",
        "fill": 0.05,
        "glyph": ICONS["cluster"][1],
    },
    "security": {
        "color": "#d0444f",
        "dash": "6 4",
        "fill": 0.03,
        "glyph": ICONS["identity"][1],
    },
    "onprem": {
        "color": "#8a6d4b",
        "dash": "",
        "fill": 0.05,
        "glyph": ICONS["external"][1],
    },
    "dmz": {
        "color": "#d9822b",
        "dash": "6 4",
        "fill": 0.06,
        "glyph": ICONS["firewall"][1],
    },
    "vlan": {
        "color": "#3f7fd0",
        "dash": "",
        "fill": 0.06,
        "glyph": ICONS["switch"][1],
    },
    "rack": {
        "color": "#5d6b80",
        "dash": "",
        "fill": 0.08,
        "glyph": ICONS["server"][1],
    },
    "system": {
        "color": "#7a8699",
        "dash": "6 4",
        "fill": 0.03,
        "glyph": ICONS["generic"][1],
    },
}

# Connection kinds: legend text, colour (None = theme colour) and dash pattern.
KINDS = {
    "sync": {"label": "Synchronous request", "color": None, "dash": ""},
    "relation": {"label": "Relationship", "color": None, "dash": ""},
    "async": {"label": "Asynchronous / event", "color": "#cf4488", "dash": "7 5"},
    "data": {"label": "Data access", "color": "#3f6fd8", "dash": ""},
    "security": {"label": "Authentication", "color": "#d0444f", "dash": "2 4"},
    "operations": {
        "label": "Telemetry / deployment",
        "color": "#1f8f96",
        "dash": "4 4",
    },
}
