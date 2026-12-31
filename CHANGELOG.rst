Changelog
#########

Release notes for d3blocks. Earlier releases are listed on the GitHub releases page:
https://github.com/d3blocks/d3blocks/releases


Unreleased
**********

New blocks
==========

* ``d3.architecture()``: system, cloud and enterprise architecture diagrams from DataFrames or as code
  (``d3blocks.architecture.blocks``, in the style of the diagrams package). Bundled icons, optional vendor icons
  (``pip install diagrams``), nested boundaries, protocols, numbered steps, animation, dragging and saved positions.
* Text boxes, tinted areas and ``columns`` for enterprise and capability maps.
* ``python -m d3blocks.architecture.playground``: a local editor with a live diagram.

Side panels
===========

* All charts with left side panels have a tab next to them that hides all panels at once, and brings them back.
  Timeseries and violin use the free space; the other charts are no longer covered.


2.3.0 (unreleased)
******************

New blocks
==========

* ``d3.sequence()``: sequence diagrams from a Mermaid ``sequenceDiagram`` or a DataFrame of
  messages (participants and actors, calls and replies, ``rect`` regions, message variants).
* ``d3.erd()``: entity-relationship diagrams from a Mermaid ``erDiagram`` or a DataFrame of
  relationships (PK/FK/UK columns, crow's-foot cardinality, an all/keys/none columns toggle).

Flowgraph
=========

* Reads Mermaid ``stateDiagram`` / ``stateDiagram-v2``: start/end dots, labelled transitions,
  notes as tooltips, ``classDef`` colours and ``direction``.
* Flowgraph: links to and from subgraphs (Mermaid and DataFrame ``groups=``), drawn to the group
  box with dagre and ELK.
* Mermaid ``linkStyle``: edge colour and dashes.

All diagram blocks (flowgraph, sequence, erd)
==============================================

* Captioned walkthrough (``steps``): a caption bar with Prev / Play / Next, keyboard control and a
  camera that follows each step.
* ``dark_mode='auto'``: follows the operating system theme until the theme button is used.
* One rule for every Mermaid reader: each statement is understood, ignored (comments, init
  directives, ``accTitle`` / ``accDescr``) or raises a ``ValueError`` naming its line.

Tree
====

* New Physics panel controls: edge width multiplier (0 gives all edges the same width, up to 10x),
  node size multiplier, link opacity, animation duration and a Fit to screen button.
* Colour palettes: depth gradients (Viridis, Warm, Cool, Sunset) or by branch, with edges taking
  the colour of the node they lead into. Optionally colour edges by weight (blue to red).
* Layouts: horizontal, vertical and radial, switchable from the panel.
* Visible levels slider: opens the tree down to a chosen depth.
* Highlight path on hover: the route to the root stays bright while the rest fades.
* Vertical layout: angled labels (``Label angle`` slider) and automatic sibling spacing, so
  neighbouring labels do not overlap.
* Edge width and edge colour by weight only differ between edges when edge weights differ
  (``unique_nodes=True``).

Behaviour changes
=================

* Flowgraph: a name passed in ``groups=`` that has member nodes and is used as an edge end, with no
  ``nodes=`` entry, is now a group endpoint instead of a node.
* Flowgraph: Mermaid flowchart statements that do not parse, ``click`` and a ``direction`` inside a
  subgraph now raise a ``ValueError`` instead of being skipped with a warning.
* Flowgraph: ``dark_mode`` accepts only ``True``, ``False`` or ``'auto'``.
* Tree: horizontal labels now switch sides when a node gains or loses children, instead of keeping
  the side they had when first drawn.
