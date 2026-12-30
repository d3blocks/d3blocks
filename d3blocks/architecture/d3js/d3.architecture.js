/*
 * d3.architecture.js - architecture diagram renderer for d3blocks.
 * Rendering and interaction: d3 v7. First layout: ELK. Once nodes are placed by
 * hand (dragged, positions or row/col), connectors use the router in this file.
 */
(function () {
  'use strict';

  var DATA = JSON.parse(document.getElementById('ar-data').textContent);
  var OPTS = JSON.parse(document.getElementById('ar-options').textContent);

  var state = {
    fontsize: OPTS.fontsize,
    direction: OPTS.direction,
    snap: OPTS.snap,
    showEdgeLabels: OPTS.showEdgeLabels,
    showGroups: OPTS.showGroups,
    showTitle: OPTS.showTitle,
    showLegend: OPTS.showLegend,
    animate: OPTS.animate,
    manual: false,   // true once positions are set by the user instead of ELK
    pinned: null
  };

  var FONT_FAMILY = '"Helvetica", Arial, sans-serif';
  var GRID = 20, LABEL_GAP = 7, END_GAP = 4, ARROW = 9;
  var PAD = { top: 46, side: 24, bottom: 22 }, AREA_PAD = { top: 38, side: 16, bottom: 16 };
  var BOX = { width: 116, height: 42, tallest: 96, pad: 11 };

  // ---------------------------------------------------------------- data
  var nodes = DATA.nodes.map(function (n, i) { return Object.assign({ idx: i }, n); });
  var edges = DATA.edges.map(function (e, i) { return Object.assign({ idx: i, id: 'e' + i }, e); });
  var groups = DATA.groups.map(function (g) { return Object.assign({}, g); });   // parents first
  var nodeById = new Map(nodes.map(function (n) { return [n.name, n]; }));
  var groupById = new Map(groups.map(function (g) { return [g.name, g]; }));
  var bounds = { x: 0, y: 0, w: 1, h: 1 };

  function inGroup(n, name) {
    for (var g = n.group; g; g = groupById.get(g).parent) if (g === name) return true;
    return false;
  }
  function membersOf(name) { return nodes.filter(function (n) { return inGroup(n, name); }); }
  function isHorizontal() { return state.direction === 'LR' || state.direction === 'RL'; }

  // ---------------------------------------------------------------- svg
  var svg = d3.select('#ar-svg');
  if (OPTS.width) d3.select('#ar-main').style('width', OPTS.width + 'px');
  if (OPTS.height) d3.select('#ar-main').style('height', OPTS.height + 'px');
  var viewport = svg.append('g').attr('class', 'ar-viewport');
  var gGroups = viewport.append('g');
  var gEdges = viewport.append('g');
  var gHeaders = viewport.append('g');
  var gNodes = viewport.append('g');
  var gLabels = viewport.append('g');
  var gChrome = viewport.append('g');
  var zoom = d3.zoom().scaleExtent([0.05, 8]).on('zoom', function (ev) { viewport.attr('transform', ev.transform); });
  svg.call(zoom).on('dblclick.zoom', null);

  var tooltip = d3.select('#ar-tooltip');
  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function showTooltip(ev, html) {
    tooltip.html(html).classed('open', true);
    tooltip.style('left', Math.min(ev.clientX + 14, window.innerWidth - 330) + 'px').style('top', (ev.clientY + 14) + 'px');
  }
  function hideTooltip() { tooltip.classed('open', false); }

  // ---------------------------------------------------------------- text
  var ctx = document.createElement('canvas').getContext('2d');
  function textWidth(text, size, weight) {
    if (!ctx) return String(text).length * size * 0.56;
    ctx.font = (weight || 'normal') + ' ' + size + 'px ' + FONT_FAMILY;
    return ctx.measureText(text).width;
  }
  function ellipsis(text, max, size, weight) {
    if (textWidth(text, size, weight) <= max) return text;
    while (text.length > 1 && textWidth(text + '…', size, weight) > max) text = text.slice(0, -1);
    return text.trim() + '…';
  }
  // At most `count` lines; the full text stays available in the tooltip.
  function wrap(text, max, size, weight, count) {
    var lines = [], line = '';
    String(text).split(/\s+/).forEach(function (word) {
      var next = line ? line + ' ' + word : word;
      if (line && textWidth(next, size, weight) > max) { lines.push(line); line = word; } else line = next;
    });
    if (line) lines.push(line);
    if (lines.length > count) lines = lines.slice(0, count - 1).concat(lines.slice(count - 1).join(' '));
    return lines.map(function (l) { return ellipsis(l, max, size, weight); });
  }

  function isArea(g) { return g.type === 'area'; }
  function padOf(g) { return isArea(g) ? AREA_PAD : PAD; }

  // n.iw, n.ih is the shape that connectors attach to: the icon, or the whole box.
  function sizeBox(n, width) {
    var fs = state.fontsize, room = width - 2 * BOX.pad;
    n.lines = wrap(n.label, room, fs, 'bold', 3);
    n.techLine = n.tech ? ellipsis(n.tech, room, fs - 2) : '';
    n.w = n.iw = n.lw = width;
    n.lh = n.lines.length * (fs + 3) + (n.techLine ? fs + 2 : 0);
    n.h = n.ih = Math.max(BOX.height, n.lh + 16);
  }

  function sizeNodes() {
    var fs = state.fontsize;
    nodes.forEach(function (n) {
      if (n.shape === 'box') {
        // A single long word makes the box wider instead of being cut off.
        var word = d3.max(n.label.split(/\s+/), function (w) { return textWidth(w, fs, 'bold'); }) || 0;
        sizeBox(n, Math.max(BOX.width, Math.min(220, Math.ceil(word) + 2 * BOX.pad + 2)));
        return;
      }
      n.s = OPTS.iconSize;
      n.lines = wrap(n.label, Math.max(130, n.s * 2), fs, 'bold', 2);
      n.techLine = n.tech ? ellipsis(n.tech, Math.max(150, n.s * 2.2), fs - 2) : '';
      n.lw = d3.max(n.lines, function (l) { return textWidth(l, fs, 'bold'); }) || 0;
      if (n.techLine) n.lw = Math.max(n.lw, textWidth(n.techLine, fs - 2));
      n.lw = Math.ceil(n.lw) + 4;
      n.lh = n.lines.length * (fs + 3) + (n.techLine ? fs + 2 : 0);
      n.w = Math.max(n.s, n.lw);
      n.h = n.s + LABEL_GAP + n.lh;
      n.iw = n.ih = n.s;
    });
  }

  // Size of the annotation on a connector; null when there is nothing to show.
  function labelSize(e) {
    var text = state.showEdgeLabels, fs = state.fontsize - 2;
    var label = text ? e.label : '', protocol = text ? e.protocol : '';
    if (!label && !protocol && !e.step) return null;
    var tw = Math.max(label ? textWidth(label, fs) : 0, protocol ? textWidth(protocol, fs - 1) : 0);
    var step = e.step ? Math.max(18, textWidth(e.step, fs, 'bold') + 10) : 0;
    var lines = (label ? 1 : 0) + (protocol ? 1 : 0);
    return { w: Math.ceil(step + (tw ? tw + 10 : 0) + (step && tw ? 1 : 0)), h: Math.max(step ? 20 : 0, lines * (fs + 3) + 4),
      step: step, label: label, protocol: protocol, fs: fs };
  }

  // ---------------------------------------------------------------- geometry
  // n.x, n.y is the centre of the icon or box; the name and technology hang below an icon.
  function nodeBox(n) { return { x0: n.x - n.w / 2, y0: n.y - n.ih / 2, x1: n.x + n.w / 2, y1: n.y - n.ih / 2 + n.h }; }
  function endBox(name) {
    var n = nodeById.get(name);
    if (n) return nodeBox(n);
    var b = groupById.get(name).box;
    return { x0: b.x, y0: b.y, x1: b.x + b.w, y1: b.y + b.h };
  }
  // Connection point on a side, shifted by `off` along that side.
  function portPoint(name, side, off) {
    var n = nodeById.get(name);
    if (n) {
      if (side === 'E') return { x: n.x + n.iw / 2, y: n.y + off };
      if (side === 'W') return { x: n.x - n.iw / 2, y: n.y + off };
      if (side === 'N') return { x: n.x + off, y: n.y - n.ih / 2 };
      return { x: n.x + off, y: n.y - n.ih / 2 + n.h };
    }
    var b = endBox(name), cx = (b.x0 + b.x1) / 2 + off, cy = (b.y0 + b.y1) / 2 + off;
    if (side === 'E') return { x: b.x1, y: cy };
    if (side === 'W') return { x: b.x0, y: cy };
    return side === 'N' ? { x: cx, y: b.y0 } : { x: cx, y: b.y1 };
  }
  // Range along a side in which connectors can attach.
  function sideRange(name, side) {
    var n = nodeById.get(name), b = endBox(name), vertical = side === 'E' || side === 'W';
    if (n) return vertical ? [n.y - n.ih / 2, n.y + n.ih / 2] : [n.x - n.iw / 2, n.x + n.iw / 2];
    return vertical ? [b.y0, b.y1] : [b.x0, b.x1];
  }
  // Offsets of k connections sharing one side, centred on the icon.
  function spread(i, k, size) {
    if (k < 2) return 0;
    return (i - (k - 1) / 2) * Math.min(16, (size - 14) / (k - 1));
  }

  function headerWidth(g) { return textWidth(g.label, state.fontsize, 'bold') + (isArea(g) ? 30 : 46); }

  // Boxes bottom-up from their members, so each contains its nodes, nested boundaries and header.
  function groupBoxes() {
    groups.slice().reverse().forEach(function (g) {
      var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      function add(b) { x0 = Math.min(x0, b.x0); y0 = Math.min(y0, b.y0); x1 = Math.max(x1, b.x1); y1 = Math.max(y1, b.y1); }
      nodes.forEach(function (n) { if (n.group === g.name) add(nodeBox(n)); });
      groups.forEach(function (c) { if (c.parent === g.name) add({ x0: c.box.x, y0: c.box.y, x1: c.box.x + c.box.w, y1: c.box.y + c.box.h }); });
      if (g.inset) {
        // In a grid, areas were stretched to line up: keep that room around the contents.
        g.box = { x: x0 - g.inset.left, y: y0 - g.inset.top, w: x1 - x0 + g.inset.left + g.inset.right, h: y1 - y0 + g.inset.top + g.inset.bottom };
        return;
      }
      var PAD = padOf(g);
      g.box = { x: x0 - PAD.side, y: y0 - PAD.top, w: Math.max(x1 - x0 + 2 * PAD.side, headerWidth(g)), h: y1 - y0 + PAD.top + PAD.bottom };
    });
  }

  // ---------------------------------------------------------------- layout: ELK
  var SIDES = { LR: ['E', 'W'], RL: ['W', 'E'], TB: ['S', 'N'], BT: ['N', 'S'] };
  var ELK_SIDE = { E: 'EAST', W: 'WEST', N: 'NORTH', S: 'SOUTH' };
  var elk = null;

  function elkOptions() {
    return {
      'elk.algorithm': 'layered',
      'elk.direction': { LR: 'RIGHT', TB: 'DOWN', RL: 'LEFT', BT: 'UP' }[state.direction],
      'elk.hierarchyHandling': 'INCLUDE_CHILDREN',
      'elk.edgeRouting': 'ORTHOGONAL',
      'elk.spacing.nodeNode': '34',
      'elk.layered.spacing.nodeNodeBetweenLayers': '56',
      'elk.spacing.edgeNode': '20',
      'elk.spacing.edgeEdge': '14',
      'elk.layered.spacing.edgeNodeBetweenLayers': '20',
      'elk.layered.spacing.edgeEdgeBetweenLayers': '14',
      'elk.layered.nodePlacement.strategy': 'NETWORK_SIMPLEX',
      'elk.layered.considerModelOrder.strategy': 'NODES_AND_EDGES',
      'elk.edgeLabels.placement': 'CENTER'
    };
  }

  // `offsets` fixes the connection points; without it ELK is free to order them per side.
  function elkGraph(offsets) {
    var out = SIDES[state.direction][0], into = SIDES[state.direction][1];
    var root = {
      id: 'root', children: [], edges: [], layoutOptions: elkOptions()
    };
    var containers = new Map([[null, root]]);
    groups.forEach(function (g) {
      var PAD = padOf(g), c = { id: 'g:' + g.name, children: [], layoutOptions: {
        'elk.padding': '[top=' + PAD.top + ',left=' + PAD.side + ',bottom=' + PAD.bottom + ',right=' + PAD.side + ']',
        'elk.nodeSize.constraints': 'MINIMUM_SIZE',
        'elk.nodeSize.minimum': '(' + Math.ceil(headerWidth(g)) + ',' + (PAD.top + PAD.bottom) + ')'
      } };
      containers.set(g.name, c);
      containers.get(g.parent || null).children.push(c);
    });
    nodes.forEach(function (n) {
      var ports = [];
      function port(e, end, side) {
        var id = e.id + end, p = { id: id, width: 0, height: 0, layoutOptions: { 'elk.port.side': ELK_SIDE[side] } };
        if (offsets) {
          var at = offsets.get(id), horizontal = side === 'E' || side === 'W';
          p.x = horizontal ? (side === 'E' ? n.w : 0) : n.w / 2 + at;
          p.y = horizontal ? n.ih / 2 + at : (side === 'S' ? n.h : 0);
        }
        ports.push(p);
      }
      edges.forEach(function (e) {
        if (e.source === n.name) port(e, 's', out);
        if (e.target === n.name) port(e, 't', into);
      });
      containers.get(n.group || null).children.push({ id: 'n:' + n.name, width: n.w, height: n.h, ports: ports,
        layoutOptions: { 'elk.portConstraints': offsets ? 'FIXED_POS' : 'FIXED_SIDE' } });
    });
    edges.forEach(function (e) {
      var size = labelSize(e);
      root.edges.push({
        id: e.id,
        sources: [nodeById.has(e.source) ? e.id + 's' : 'g:' + e.source],
        targets: [nodeById.has(e.target) ? e.id + 't' : 'g:' + e.target],
        labels: size ? [{ text: ' ', width: size.w + 12, height: size.h + 4, layoutOptions: { 'elk.edgeLabels.inline': 'true' } }] : []
      });
    });
    return root;
  }

  function layoutElk() {
    elk = elk || new ELK();
    return elk.layout(elkGraph(null)).then(function (first) {
      // Keep the order ELK found on each side, but centre the connection points on the icon.
      var offsets = new Map();
      (function walk(parent) {
        (parent.children || []).forEach(function (c) {
          if (c.id.slice(0, 2) === 'g:') return walk(c);
          var n = nodeById.get(c.id.slice(2)), size = isHorizontal() ? n.ih : n.iw;
          d3.group(c.ports || [], function (p) { return p.id.slice(-1); }).forEach(function (list) {
            list.sort(function (a, b) { return isHorizontal() ? a.y - b.y : a.x - b.x; })
              .forEach(function (p, i) { offsets.set(p.id, spread(i, list.length, size)); });
          });
        });
      })(first);
      return elk.layout(elkGraph(offsets));
    }).then(function (res) {
      var origin = new Map([['root', { x: 0, y: 0 }]]);
      (function walk(parent, ox, oy) {
        (parent.children || []).forEach(function (c) {
          var x = ox + c.x, y = oy + c.y, name = c.id.slice(2);
          if (c.id.slice(0, 2) === 'g:') {
            origin.set(c.id, { x: x, y: y });
            groupById.get(name).box = { x: x, y: y, w: c.width, h: c.height };
            walk(c, x, y);
          } else {
            var n = nodeById.get(name);
            n.x = x + n.w / 2; n.y = y + n.ih / 2;
          }
        });
      })(res, 0, 0);
      var byId = new Map(res.edges.map(function (e) { return [e.id, e]; }));
      edges.forEach(function (e) {
        var r = byId.get(e.id), off = origin.get(r.container) || { x: 0, y: 0 }, sec = r.sections[0];
        var pts = [sec.startPoint].concat(sec.bendPoints || [], [sec.endPoint]).map(function (p) {
          return { x: p.x + off.x, y: p.y + off.y };
        });
        // The ELK box includes the text, which can be wider than the icon: continue to the icon.
        var s = nodeById.get(e.source), t = nodeById.get(e.target);
        if (s && isHorizontal()) pts.unshift({ x: s.x + (state.direction === 'LR' ? 1 : -1) * s.iw / 2, y: pts[0].y });
        if (t && isHorizontal()) pts.push({ x: t.x - (state.direction === 'LR' ? 1 : -1) * t.iw / 2, y: pts[pts.length - 1].y });
        e.points = simplify(pts);
        var lab = r.labels && r.labels[0];
        e.at = lab ? { x: off.x + lab.x + lab.width / 2, y: off.y + lab.y + lab.height / 2 } : null;
      });
    });
  }

  // ---------------------------------------------------------------- layout: row / col
  function layoutCells() {
    var labelW = d3.max(edges, function (e) { var s = labelSize(e); return s ? s.w : 0; }) || 0;
    // How many boundaries start (side 0) or end (side 1) at a row or column.
    function nesting(key, value, side) {
      function depth(g) {
        var ext = d3.extent(membersOf(g.name), function (n) { return n[key]; });
        if (ext[side] !== value) return 0;
        return 1 + (d3.max(groups.filter(function (c) { return c.parent === g.name; }), depth) || 0);
      }
      return d3.max(groups, depth) || 0;
    }
    function axis(key, size, gap, padStart, padEnd) {
      var at = new Map(), pos = 0, previous = null;
      Array.from(new Set(nodes.map(function (n) { return n[key]; }))).sort(d3.ascending).forEach(function (v) {
        var extent = d3.max(nodes.filter(function (n) { return n[key] === v; }), size);
        if (previous !== null) pos += gap + nesting(key, previous, 1) * padEnd + nesting(key, v, 0) * padStart;
        at.set(v, { start: pos, size: extent });
        pos += extent; previous = v;
      });
      return at;
    }
    var cols = axis('col', function (n) { return n.w; }, Math.max(60, labelW + 50), PAD.side, PAD.side);
    var rows = axis('row', function (n) { return n.h; }, 44, PAD.top, PAD.bottom);
    nodes.forEach(function (n) {
      var c = cols.get(n.col);
      n.x = Math.round(c.start + c.size / 2); n.y = Math.round(rows.get(n.row).start + n.ih / 2);
    });
  }

  // ---------------------------------------------------------------- layout: nested grid
  // Every boundary arranges its own contents; sizes go up from the innermost one, places go down.
  function parentOf(name) { return (nodeById.has(name) ? nodeById.get(name).group : groupById.get(name).parent) || null; }
  // The direct member of `container` that is, or contains, `name`.
  function memberAround(name, container) {
    for (var x = name; x !== null; x = parentOf(x)) if (parentOf(x) === container) return x;
    return null;
  }

  function measure(container) {
    var g = container === null ? null : groupById.get(container);
    var items = nodes.filter(function (n) { return (n.group || null) === container; }).map(function (n) { return { node: n, of: n }; })
      .concat(groups.filter(function (c) { return (c.parent || null) === container; }).map(function (c) { return { group: c, of: c }; }));
    items.sort(function (a, b) { return a.of.order - b.of.order; });
    var index = new Map(items.map(function (it, i) { return [it.of.name, i]; }));
    var inner = [], busy = false;
    edges.forEach(function (e) {
      var a = memberAround(e.source, container), b = memberAround(e.target, container);
      if (a === b) return;
      busy = true;
      if (a !== null && b !== null) inner.push({ e: e, a: index.get(a), b: index.get(b) });
    });
    return Promise.all(items.map(function (it) {
      if (it.node) { it.w = it.node.w; it.h = it.node.h; return null; }
      return measure(it.group.name).then(function (content) {
        var pad = padOf(it.group);
        it.content = content;
        it.w = Math.max(content.w + 2 * pad.side, Math.ceil(headerWidth(it.group))); it.h = content.h + pad.top + pad.bottom;
      });
    })).then(function () {
      var columns = g ? g.columns : DATA.columns;
      var cells = items.every(function (it) { return it.of.row !== null && it.of.col !== null; });
      return columns || cells || !inner.length ? measureGrid(items, columns || 1, cells, inner, busy) : measureFlow(items, inner);
    });
  }

  function measureGrid(items, columns, cells, inner, busy) {
    function ranks(key) { return Array.from(new Set(items.map(function (it) { return it.of[key]; }))).sort(d3.ascending); }
    if (cells) {
      var rows = ranks('row'), cols = ranks('col'), last = cols[cols.length - 1];
      // Columns that are only covered by a span count too, up to the last one in use.
      items.forEach(function (it) {
        for (var i = 1; i < (it.of.span || 1) && it.of.col + i < last; i++) if (cols.indexOf(it.of.col + i) < 0) cols.push(it.of.col + i);
      });
      cols.sort(d3.ascending);
      items.forEach(function (it) {
        it.r = rows.indexOf(it.of.row); it.c = cols.indexOf(it.of.col);
        it.span = cols.filter(function (c) { return c >= it.of.col && c < it.of.col + (it.of.span || 1); }).length;
      });
    } else {
      var r = 0, c = 0;
      items.forEach(function (it) {
        it.span = Math.min(it.of.span || 1, columns);
        if (c + it.span > columns) { r++; c = 0; }
        it.r = r; it.c = c; c += it.span;
      });
    }
    // Room for connectors only where they pass.
    var labels = inner.map(function (l) { return labelSize(l.e); }).filter(Boolean);
    var out = { items: items, cells: cells, widths: [], heights: [] };
    out.gapX = busy ? Math.max(48, (d3.max(labels, function (s) { return s.w; }) || 0) + 34) : 16;
    out.gapY = busy ? Math.max(48, (d3.max(labels, function (s) { return s.h; }) || 0) + 34) : 16;
    d3.range(d3.max(items, function (it) { return it.c + it.span; })).forEach(function (i) {
      out.widths.push(d3.max(items, function (it) { return it.c === i && it.span === 1 ? it.w : 0; }));
    });
    d3.range(d3.max(items, function (it) { return it.r; }) + 1).forEach(function (i) {
      out.heights.push(d3.max(items, function (it) { return it.r === i ? it.h : 0; }));
    });
    if (items.every(function (it) { return it.node && it.node.shape === 'box'; })) {
      var widest = d3.max(out.widths);
      out.widths = out.widths.map(function () { return widest; });
    }
    items.forEach(function (it) {
      if (it.span < 2) return;
      var short = it.w - (d3.sum(out.widths.slice(it.c, it.c + it.span)) + (it.span - 1) * out.gapX);
      if (short > 0) for (var i = 0; i < it.span; i++) out.widths[it.c + i] += short / it.span;
    });
    out.w = d3.sum(out.widths) + (out.widths.length - 1) * out.gapX;
    out.h = d3.sum(out.heights) + (out.heights.length - 1) * out.gapY;
    return out;
  }

  // Connected contents without columns: ELK places them, with nested boundaries as blocks of a known size.
  function measureFlow(items, inner) {
    elk = elk || new ELK();
    var options = elkOptions();
    options['elk.padding'] = '[top=0,left=0,bottom=0,right=0]';
    return elk.layout({
      id: 'root', layoutOptions: options,
      children: items.map(function (it, i) { return { id: 'i' + i, width: it.w, height: it.h }; }),
      edges: inner.map(function (l) {
        var size = labelSize(l.e);
        return { id: l.e.id, sources: ['i' + l.a], targets: ['i' + l.b],
          labels: size ? [{ text: ' ', width: size.w + 12, height: size.h + 4, layoutOptions: { 'elk.edgeLabels.inline': 'true' } }] : [] };
      })
    }).then(function (res) {
      res.children.forEach(function (c, i) { items[i].x = c.x; items[i].y = c.y; });
      var x0 = d3.min(items, function (it) { return it.x; }), y0 = d3.min(items, function (it) { return it.y; });
      items.forEach(function (it) { it.x -= x0; it.y -= y0; });
      return { items: items, flow: true, w: d3.max(items, function (it) { return it.x + it.w; }), h: d3.max(items, function (it) { return it.y + it.h; }) };
    });
  }

  function placeItem(it, x, y, w, h) {
    if (it.group) {
      var pad = padOf(it.group);
      it.group.box = { x: x, y: y, w: w, h: h };
      placeContent(it.content, x + pad.side, y + pad.top, w - 2 * pad.side, h - pad.top - pad.bottom);
      return;
    }
    var n = it.node;
    if (n.shape === 'box') { sizeBox(n, w); n.h = n.ih = Math.max(n.h, Math.min(h, BOX.tallest)); }
    n.x = Math.round(x + w / 2); n.y = Math.round(y + (h - n.h) / 2 + n.ih / 2);
  }

  function placeContent(content, x, y, w, h) {
    var moreW = Math.max(0, w - content.w), moreH = Math.max(0, h - content.h);
    if (content.flow) {
      content.items.forEach(function (it) { placeItem(it, x + moreW / 2 + it.x, y + moreH / 2 + it.y, it.w, it.h); });
      return;
    }
    var widths = content.widths.slice(), heights = content.heights.slice(), gapX = content.gapX, gapY = content.gapY;
    // Extra room goes between connected cells, and otherwise into the columns and the rows with areas.
    if (content.cells && widths.length > 1) gapX += moreW / (widths.length - 1);
    else widths = widths.map(function (v) { return v + moreW / widths.length; });
    if (content.cells && heights.length > 1) gapY += moreH / (heights.length - 1);
    else {
      var areas = new Set(content.items.filter(function (it) { return it.group; }).map(function (it) { return it.r; }));
      heights = heights.map(function (v, i) { return areas.size ? v + (areas.has(i) ? moreH / areas.size : 0) : v + moreH / heights.length; });
    }
    content.items.forEach(function (it) {
      placeItem(it, x + d3.sum(widths.slice(0, it.c)) + it.c * gapX, y + d3.sum(heights.slice(0, it.r)) + it.r * gapY,
        d3.sum(widths.slice(it.c, it.c + it.span)) + (it.span - 1) * gapX, heights[it.r]);
    });
  }

  function layoutGrid() {
    return measure(null).then(function (content) {
      placeContent(content, 0, 0, content.w, content.h);
      // The room around the contents of each boundary, so that it stays when blocks are moved.
      groups.forEach(function (g) {
        var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, box = g.box;
        nodes.filter(function (n) { return n.group === g.name; }).map(nodeBox)
          .concat(groups.filter(function (c) { return c.parent === g.name; }).map(function (c) { return endBox(c.name); }))
          .forEach(function (b) { x0 = Math.min(x0, b.x0); y0 = Math.min(y0, b.y0); x1 = Math.max(x1, b.x1); y1 = Math.max(y1, b.y1); });
        g.inset = { left: x0 - box.x, top: y0 - box.y, right: box.x + box.w - x1, bottom: box.y + box.h - y1 };
      });
    });
  }

  // ---------------------------------------------------------------- connector routing
  var NORMAL = { E: [1, 0], W: [-1, 0], N: [0, -1], S: [0, 1] };
  var STUB = 20, CLEAR = 8;

  function chooseSides(e) {
    var a = endBox(e.source), b = endBox(e.target);
    var gx = Math.max(b.x0 - a.x1, a.x0 - b.x1), gy = Math.max(b.y0 - a.y1, a.y0 - b.y1);
    var need = 2 * STUB, horizontal = isHorizontal() ? (gx >= need || gy < need) : (gx >= need && gy < need);
    if (horizontal) return (a.x0 + a.x1 <= b.x0 + b.x1) ? ['E', 'W'] : ['W', 'E'];
    return (a.y0 + a.y1 <= b.y0 + b.y1) ? ['S', 'N'] : ['N', 'S'];
  }

  // On a wide side, attach opposite the other end instead of in the middle; at least 16 pixels apart.
  function facing(same, range) {
    var lowest = range[0] + 12, highest = range[1] - 12, gap = Math.min(16, (highest - lowest) / Math.max(1, same.length - 1));
    var at = same.map(function (d) {
      var other = sideRange(d.otherName, d.side);
      return Math.max(lowest, Math.min(highest, (Math.max(range[0], other[0]) + Math.min(range[1], other[1])) / 2));
    });
    for (var i = 1; i < at.length; i++) at[i] = Math.max(at[i], at[i - 1] + gap);
    for (i = at.length - 1; i >= 0; i--) at[i] = Math.min(at[i], highest - (at.length - 1 - i) * gap);
    return at;
  }

  // Boundaries that a connector has no business in: it goes around them when it can.
  function foreignAreas(e) {
    var around = new Set();
    [e.source, e.target].forEach(function (end) { for (var g = parentOf(end); g; g = parentOf(g)) around.add(g); });
    return groups.filter(function (g) { return !around.has(g.name) && (!g.parent || around.has(g.parent)); }).map(function (g) { return endBox(g.name); });
  }

  function routeEdges(list) {
    var ends = [];
    list.forEach(function (e) {
      if (e.source === e.target) return;
      var sides = chooseSides(e);
      ends.push({ e: e, key: 'start', name: e.source, side: sides[0], other: endBox(e.target), otherName: e.target });
      ends.push({ e: e, key: 'end', name: e.target, side: sides[1], other: endBox(e.source), otherName: e.source });
    });
    d3.group(ends, function (d) { return d.name + '\u0000' + d.side; }).forEach(function (same) {
      var axis = same[0].side === 'E' || same[0].side === 'W' ? 'y' : 'x';
      same.sort(function (a, b) { return (a.other[axis + '0'] + a.other[axis + '1']) - (b.other[axis + '0'] + b.other[axis + '1']) || a.e.idx - b.e.idx; });
      var range = sideRange(same[0].name, same[0].side), size = range[1] - range[0], middle = (range[0] + range[1]) / 2;
      var at = size < 110 ? same.map(function (d, i) { return spread(i, same.length, size); }) : facing(same, range).map(function (v) { return v - middle; });
      same.forEach(function (d, i) {
        d.e[d.key] = { p: portPoint(d.name, d.side, at[i]), side: d.side, name: d.name, range: range, alone: same.length === 1 };
      });
    });
    list.forEach(straighten);
    var obstacles = [];
    nodes.forEach(function (n) {
      var b = nodeBox(n);
      if (n.shape === 'box') { obstacles.push(b); return; }
      obstacles.push({ x0: n.x - n.s / 2, x1: n.x + n.s / 2, y0: b.y0, y1: b.y0 + n.s });
      obstacles.push({ x0: n.x - n.lw / 2, x1: n.x + n.lw / 2, y0: b.y0 + n.s + LABEL_GAP, y1: b.y1 });
    });
    var used = [], labels = [], headers = headerBoxes();
    edges.forEach(function (e) {
      if (list.indexOf(e) >= 0 || !e.points) return;
      addSegments(used, e.points);
      if (e.at) labels.push(labelBox(e));
    });
    list.forEach(function (e) {
      e.points = e.source === e.target ? selfLoop(e) : simplify(findRoute(e.start, e.end, obstacles, used, headers, foreignAreas(e)));
      addSegments(used, e.points);
    });
    // Short connectors have the fewest places for their label, so they choose first.
    list.slice().sort(function (a, b) { return longestStretch(a) - longestStretch(b) || a.idx - b.idx; })
      .forEach(function (e) { placeLabel(e, obstacles.concat(headers), labels); });
  }

  // A small offset between two facing ends would give a kink: slide an end that has its side to itself.
  function straighten(e) {
    if (e.source === e.target || NORMAL[e.start.side][0] !== -NORMAL[e.end.side][0]) return;
    var axis = NORMAL[e.start.side][0] ? 'y' : 'x', delta = e.start.p[axis] - e.end.p[axis];
    function reaches(end, value) { return end.alone && value >= end.range[0] + 8 && value <= end.range[1] - 8; }
    if (reaches(e.end, e.start.p[axis])) e.end.p[axis] += delta; else if (reaches(e.start, e.end.p[axis])) e.start.p[axis] -= delta;
  }

  function headerBoxes() {
    if (!state.showGroups) return [];
    return groups.map(function (g) { return { x0: g.box.x, y0: g.box.y, x1: g.box.x + headerWidth(g) - 8, y1: g.box.y + 26 }; });
  }

  // The title of a boundary moves along the top to a place without connectors. When there is none, the
  // connectors are interrupted behind it (g.gap), so that the text always stays readable.
  function titleBox(g, shift) {
    var area = isArea(g), x = g.box.x + shift + (area ? AREA_PAD.side : 0);
    return { x0: x - 4, x1: x + headerWidth(g) - (area ? 30 : 12) + 4, y0: g.box.y + (area ? 7 : 0), y1: g.box.y + (area ? 31 : 27) };
  }
  function placeTitles() {
    groups.forEach(function (g) {
      var base = titleBox(g, 0), room = Math.max(0, g.box.w - headerWidth(g)), lines = [], labels = [];
      function inBand(b) { return b.y1 > base.y0 && b.y0 < base.y1 && b.x1 > g.box.x && b.x0 < g.box.x + g.box.w; }
      edges.forEach(function (e) {
        for (var i = 1; i < e.points.length; i++) {
          var p = e.points[i - 1], q = e.points[i];
          var s = { x0: Math.min(p.x, q.x) - 2, x1: Math.max(p.x, q.x) + 2, y0: Math.min(p.y, q.y) - 2, y1: Math.max(p.y, q.y) + 2 };
          if (inBand(s)) lines.push(s);
        }
        if (e.at && inBand(labelBox(e))) labels.push(labelBox(e));
      });
      function clear(list) { return function (shift) { return !list.some(function (b) { return b.x1 > base.x0 + shift && b.x0 < base.x1 + shift; }); }; }
      var spots = [0].concat(lines.concat(labels).map(function (b) { return b.x1 + 1 - base.x0; }), room)
        .filter(function (v) { return v >= 0 && v <= room; }).sort(d3.ascending);
      var spot = spots.find(clear(lines.concat(labels)));
      g.gap = spot === undefined;
      g.shift = g.gap ? spots.find(clear(labels)) || 0 : spot;
    });
  }
  function headerAt(g) { return 'translate(' + (g.box.x + g.shift) + ',' + g.box.y + ')'; }

  function drawTitleGaps() {
    svg.select('#ar-title-mask').remove();
    var gaps = state.showGroups ? groups.filter(function (g) { return g.gap; }) : [];
    gEdges.attr('mask', gaps.length ? 'url(#ar-title-mask)' : null);
    if (!gaps.length) return;
    var x = d3.extent(d3.merge(edges.map(function (e) { return e.points; })), function (p) { return p.x; });
    var y = d3.extent(d3.merge(edges.map(function (e) { return e.points; })), function (p) { return p.y; });
    var mask = viewport.insert('mask', ':first-child').attr('id', 'ar-title-mask').attr('maskUnits', 'userSpaceOnUse');
    [mask, mask.append('rect').attr('fill', '#fff')].forEach(function (el) {
      el.attr('x', x[0] - 60).attr('y', y[0] - 60).attr('width', x[1] - x[0] + 120).attr('height', y[1] - y[0] + 120);
    });
    gaps.forEach(function (g) {
      var b = titleBox(g, g.shift);
      mask.append('rect').attr('class', 'ar-title-gap').attr('data-name', g.name).attr('fill', '#000')
        .attr('x', b.x0).attr('y', b.y0).attr('width', b.x1 - b.x0).attr('height', b.y1 - b.y0);
    });
  }

  function addSegments(used, pts) {
    for (var i = 1; i < pts.length; i++) used.push([pts[i - 1], pts[i]]);
  }

  function selfLoop(e) {
    var b = endBox(e.source), n = nodeById.get(e.source), y = n ? n.y : (b.y0 + b.y1) / 2, x = n ? n.x + n.iw / 2 : b.x1;
    var top = b.y0 - 22, cx = (b.x0 + b.x1) / 2;
    return [{ x: x, y: y }, { x: b.x1 + 22, y: y }, { x: b.x1 + 22, y: top }, { x: cx, y: top }, { x: cx, y: b.y0 }];
  }

  // Shortest right-angled path with few bends (A* over the lines next to the obstacles).
  function findRoute(from, to, obstacles, used, headers, foreign) {
    function stub(end, length) { var d = NORMAL[end.side]; return { x: end.p.x + d[0] * length, y: end.p.y + d[1] * length }; }
    var a = stub(from, STUB), b = stub(to, STUB);
    var fallback = [from.p, a, NORMAL[from.side][0] ? { x: (a.x + b.x) / 2, y: a.y } : { x: a.x, y: (a.y + b.y) / 2 },
      NORMAL[from.side][0] ? { x: (a.x + b.x) / 2, y: b.y } : { x: b.x, y: (a.y + b.y) / 2 }, b, to.p];
    if (nodes.length > 250) return orthogonal(fallback);
    // Where blocks or areas are close together: shorter ends, then also less distance to the blocks.
    function free(p, clear) {
      return !obstacles.some(function (o) { return p.x > o.x0 - clear && p.x < o.x1 + clear && p.y > o.y0 - clear && p.y < o.y1 + clear; }) &&
        !foreign.some(function (o) { return p.x > o.x0 && p.x < o.x1 && p.y > o.y0 && p.y < o.y1; });
    }
    function shortest(end, clear) {
      var length = [STUB, 15, 11, clear + 0.5].find(function (l) { return free(stub(end, l), clear); });
      return stub(end, length || clear + 0.5);
    }
    return searchRoute(from, to, shortest(from, CLEAR), shortest(to, CLEAR), CLEAR, obstacles, used, headers, foreign) ||
      searchRoute(from, to, shortest(from, 3), shortest(to, 3), 3, obstacles, used, headers, foreign) || otherSides() || orthogonal(fallback);
    // The preferred sides are boxed in: the shortest route between any other two.
    function otherSides() {
      var found = null, shortestLength = Infinity;
      ['E', 'W', 'S', 'N'].forEach(function (s) {
        ['E', 'W', 'S', 'N'].forEach(function (t) {
          var p = { side: s, p: portPoint(from.name, s, 0) }, q = { side: t, p: portPoint(to.name, t, 0) };
          var route = searchRoute(p, q, shortest(p, 3), shortest(q, 3), 3, obstacles, used, headers, foreign);
          var length = route ? d3.sum(d3.pairs(route), function (d) { return Math.abs(d[1].x - d[0].x) + Math.abs(d[1].y - d[0].y); }) : Infinity;
          if (length < shortestLength) { found = route; shortestLength = length; }
        });
      });
      return found;
    }
  }

  function searchRoute(from, to, a, b, clear, obstacles, used, headers, foreign) {
    var xs = [a.x, b.x, (a.x + b.x) / 2], ys = [a.y, b.y, (a.y + b.y) / 2];
    obstacles.forEach(function (o) { xs.push(o.x0 - STUB, o.x1 + STUB); ys.push(o.y0 - STUB, o.y1 + STUB); });
    if (clear < CLEAR) obstacles.forEach(function (o) { xs.push(o.x0 - clear - 1, o.x1 + clear + 1); ys.push(o.y0 - clear - 1, o.y1 + clear + 1); });
    foreign.forEach(function (o) { xs.push(o.x0 - 12, o.x1 + 12); ys.push(o.y0 - 12, o.y1 + 12); });
    used.forEach(function (s) {
      if (Math.abs(s[0].x - s[1].x) < 0.5) xs.push(s[0].x - 12, s[0].x + 12); else ys.push(s[0].y - 12, s[0].y + 12);
    });
    function lines(v) {
      v.sort(d3.ascending);
      return v.filter(function (q, i) { return !i || q - v[i - 1] > 0.01; });
    }
    xs = lines(xs); ys = lines(ys);
    var nx = xs.length, DX = [1, 0, -1, 0], DY = [0, 1, 0, -1];
    var near = obstacles.map(function (o) { return { x0: o.x0 - clear, x1: o.x1 + clear, y0: o.y0 - clear, y1: o.y1 + clear }; });

    function stepCost(x0, y0, x1, y1) {
      var lx = Math.min(x0, x1), hx = Math.max(x0, x1), ly = Math.min(y0, y1), hy = Math.max(y0, y1), i;
      for (i = 0; i < near.length; i++) {
        var o = near[i];
        if (hx > o.x0 && lx < o.x1 && hy > o.y0 && ly < o.y1) return Infinity;
      }
      var length = hx - lx + hy - ly, cost = length, vertical = hx - lx < 0.01;
      // Crossing a boundary header is possible, but a detour is preferred.
      for (i = 0; i < headers.length; i++) {
        var h = headers[i];
        if (hx > h.x0 && lx < h.x1 && hy > h.y0 && ly < h.y1) cost += 80;
      }
      for (i = 0; i < foreign.length; i++) {
        var f = foreign[i];
        if (hx > f.x0 && lx < f.x1 && hy > f.y0 && ly < f.y1) cost += 40 * (Math.min(hx, f.x1) - Math.max(lx, f.x0) + Math.min(hy, f.y1) - Math.max(ly, f.y0));
      }
      for (i = 0; i < used.length; i++) {
        var p = used[i][0], q = used[i][1];
        if ((Math.abs(p.x - q.x) < 0.5) !== vertical) continue;
        var shared = vertical
          ? (Math.abs(p.x - lx) < 6 ? Math.min(hy, Math.max(p.y, q.y)) - Math.max(ly, Math.min(p.y, q.y)) : 0)
          : (Math.abs(p.y - ly) < 6 ? Math.min(hx, Math.max(p.x, q.x)) - Math.max(lx, Math.min(p.x, q.x)) : 0);
        if (shared > 1) cost += 4 * shared;
      }
      return cost;
    }
    function direction(d) { return d[0] === 1 ? 0 : d[1] === 1 ? 1 : d[0] === -1 ? 2 : 3; }
    var firstDir = direction(NORMAL[from.side]), lastDir = (direction(NORMAL[to.side]) + 2) % 4;
    var goalX = xs.findIndex(function (v) { return Math.abs(v - b.x) <= 0.011; });
    var goalY = ys.findIndex(function (v) { return Math.abs(v - b.y) <= 0.011; });
    var startX = xs.findIndex(function (v) { return Math.abs(v - a.x) <= 0.011; });
    var startY = ys.findIndex(function (v) { return Math.abs(v - a.y) <= 0.011; });
    var BEND = 45, best = new Map(), came = new Map(), heap = [];
    function push(item) {
      var i = heap.push(item) - 1;
      while (i > 0) { var up = (i - 1) >> 1; if (heap[up][0] <= item[0]) break; heap[i] = heap[up]; i = up; }
      heap[i] = item;
    }
    function pop() {
      var top = heap[0], last = heap.pop(), i = 0;
      if (heap.length) {
        for (;;) {
          var c = 2 * i + 1;
          if (c >= heap.length) break;
          if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++;
          if (heap[c][0] >= last[0]) break;
          heap[i] = heap[c]; i = c;
        }
        heap[i] = last;
      }
      return top;
    }
    function rest(ix, iy) { return Math.abs(xs[ix] - b.x) + Math.abs(ys[iy] - b.y); }
    var startKey = (startY * nx + startX) * 4 + firstDir;
    best.set(startKey, 0);
    push([rest(startX, startY), startKey, 0]);
    while (heap.length) {
      var item = pop(), key = item[1], g = item[2];
      if (g > best.get(key)) continue;
      var dir = key % 4, cell = (key - dir) / 4, ix = cell % nx, iy = (cell - ix) / nx;
      if (ix === goalX && iy === goalY && dir === lastDir) {
        var path = [];
        for (var k = key; k !== undefined; k = came.get(k)) {
          var c = (k - k % 4) / 4;
          path.push({ x: xs[c % nx], y: ys[Math.floor(c / nx)] });
        }
        return [from.p].concat(path.reverse(), [to.p]);
      }
      for (var d = 0; d < 4; d++) {
        if (d === (dir + 2) % 4) continue;
        var jx = ix, jy = iy, cost = 0;
        // Turning on the spot is a move of its own, so the last bend is counted as well.
        if (d !== dir) cost = BEND;
        else {
          jx += DX[d]; jy += DY[d];
          if (jx < 0 || jy < 0 || jx >= nx || jy >= ys.length) continue;
          cost = stepCost(xs[ix], ys[iy], xs[jx], ys[jy]);
          if (cost === Infinity) continue;
        }
        var next = (jy * nx + jx) * 4 + d, total = g + cost;
        if (best.has(next) && best.get(next) <= total) continue;
        best.set(next, total); came.set(next, key);
        push([total + rest(jx, jy), next, total]);
      }
    }
    return null;
  }

  // Insert corners where two consecutive points are not on one horizontal or vertical line.
  function orthogonal(pts) {
    var out = [pts[0]];
    for (var i = 1; i < pts.length; i++) {
      var p = out[out.length - 1], q = pts[i];
      if (Math.abs(p.x - q.x) > 0.5 && Math.abs(p.y - q.y) > 0.5) out.push({ x: q.x, y: p.y });
      out.push(q);
    }
    return out;
  }
  function simplify(pts) {
    var out = [];
    pts.forEach(function (p) {
      var a = out[out.length - 2], b = out[out.length - 1];
      if (b && Math.abs(b.x - p.x) < 0.01 && Math.abs(b.y - p.y) < 0.01) return;
      if (a && ((Math.abs(a.x - b.x) < 0.01 && Math.abs(b.x - p.x) < 0.01) || (Math.abs(a.y - b.y) < 0.01 && Math.abs(b.y - p.y) < 0.01))) out.pop();
      out.push(p);
    });
    return out;
  }

  function longestStretch(e) {
    return d3.max(d3.pairs(e.points), function (s) { return Math.hypot(s[1].x - s[0].x, s[1].y - s[0].y); });
  }
  function labelBox(e) {
    var s = labelSize(e) || { w: 0, h: 0 };
    return { x0: e.at.x - s.w / 2 - 3, x1: e.at.x + s.w / 2 + 3, y0: e.at.y - s.h / 2 - 2, y1: e.at.y + s.h / 2 + 2 };
  }
  // On the longest free stretch, away from nodes and other annotations.
  function placeLabel(e, obstacles, labels) {
    var size = labelSize(e);
    e.at = null;
    if (!size) return;
    var spots = [];
    for (var i = 1; i < e.points.length; i++) {
      var p = e.points[i - 1], q = e.points[i], length = Math.hypot(q.x - p.x, q.y - p.y);
      var room = length - (Math.abs(p.y - q.y) < 0.5 ? size.w : size.h);
      [0.5, 0.35, 0.65, 0.2, 0.8].forEach(function (t, j) {
        spots.push({ x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t, score: room - j * 15 });
      });
    }
    spots.sort(function (a, b) { return b.score - a.score; });
    function free(spot) {
      e.at = spot;
      var b = labelBox(e);
      return !obstacles.concat(labels).some(function (o) { return b.x1 > o.x0 && b.x0 < o.x1 && b.y1 > o.y0 && b.y0 < o.y1; });
    }
    e.at = spots.find(free) || spots[0];
    labels.push(labelBox(e));
  }

  // ---------------------------------------------------------------- packets
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SPEED = 75, SPACING = 240;   // pixels per second, pixels between packets

  // Packets follow the document clock, so redrawing (while dragging) does not restart them.
  function drawPackets(g, e, color) {
    if (reduceMotion) return;
    var length = 0;
    for (var i = 1; i < e.points.length; i++) length += Math.hypot(e.points[i].x - e.points[i - 1].x, e.points[i].y - e.points[i - 1].y);
    if (length < 1) return;
    (e.bidirectional ? [e.points, e.points.slice().reverse()] : [e.points]).forEach(function (pts) {
      var d = roundedPath(shorten(pts, END_GAP)), count = Math.max(1, Math.round(length / SPACING)), seconds = length / SPEED;
      d3.range(count).forEach(function (k) {
        g.append('circle').attr('class', 'ar-packet').attr('r', 3.6).style('fill', color)
          .append('animateMotion').attr('path', d).attr('dur', seconds.toFixed(2) + 's').attr('repeatCount', 'indefinite')
          .attr('begin', (-seconds * k / count).toFixed(2) + 's');
      });
    });
  }
  function applyAnimate() { document.body.classList.toggle('ar-animate', !!state.animate); }

  // ---------------------------------------------------------------- draw
  function kindOf(e) { return DATA.kinds[e.kind]; }
  function edgeColor(e) { return e.color || kindOf(e).color || 'var(--ar-edge)'; }

  // Pull an end back from what it touches; `by` includes the arrow head.
  function shorten(pts, by) {
    var a = pts[pts.length - 2], b = pts[pts.length - 1], d = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    by = Math.min(by, d * 0.9);
    return pts.slice(0, -1).concat({ x: b.x - (b.x - a.x) / d * by, y: b.y - (b.y - a.y) / d * by });
  }
  function roundedPath(pts) {
    var d = 'M' + pts[0].x + ',' + pts[0].y;
    for (var i = 1; i < pts.length - 1; i++) {
      var p = pts[i - 1], c = pts[i], q = pts[i + 1];
      var l1 = Math.hypot(c.x - p.x, c.y - p.y) || 1, l2 = Math.hypot(q.x - c.x, q.y - c.y) || 1, r = Math.min(9, l1 / 2, l2 / 2);
      d += 'L' + (c.x + (p.x - c.x) / l1 * r) + ',' + (c.y + (p.y - c.y) / l1 * r) +
        'Q' + c.x + ',' + c.y + ' ' + (c.x + (q.x - c.x) / l2 * r) + ',' + (c.y + (q.y - c.y) / l2 * r);
    }
    var last = pts[pts.length - 1];
    return d + 'L' + last.x + ',' + last.y;
  }
  function arrowPath(pts) {
    var tip = shorten(pts, END_GAP).pop(), a = pts[pts.length - 2], d = Math.hypot(tip.x - a.x, tip.y - a.y) || 1;
    var ux = (tip.x - a.x) / d, uy = (tip.y - a.y) / d, bx = tip.x - ux * ARROW, by = tip.y - uy * ARROW;
    return 'M' + tip.x + ',' + tip.y + 'L' + (bx - uy * 4.5) + ',' + (by + ux * 4.5) + 'L' + (bx + uy * 4.5) + ',' + (by - ux * 4.5) + 'Z';
  }

  function drawGlyph(g, glyph, size, x, y) {
    g.append('g').attr('class', 'ar-glyph').attr('transform', 'translate(' + x + ',' + y + ') scale(' + size / 24 + ')').html(glyph);
  }

  function drawGroups() {
    placeTitles();
    gGroups.selectAll('*').remove(); gHeaders.selectAll('*').remove();
    if (!state.showGroups) return;
    groups.forEach(function (g) {
      gGroups.append('rect').attr('x', g.box.x).attr('y', g.box.y).attr('width', g.box.w).attr('height', g.box.h).attr('rx', 3)
        .attr('fill', g.color).attr('fill-opacity', g.fill).attr('stroke', g.color).attr('stroke-width', isArea(g) ? 1 : 1.5)
        .attr('stroke-opacity', isArea(g) ? 0.5 : null)
        .attr('stroke-dasharray', g.dash || null);
      var h = gHeaders.append('g').datum(g).attr('class', 'ar-header').attr('transform', headerAt(g));
      if (isArea(g)) {
        h.append('rect').attr('width', headerWidth(g)).attr('height', 30).attr('fill', 'transparent');
        h.append('text').attr('class', 'ar-label').attr('x', AREA_PAD.side).attr('y', 24)
          .attr('font-size', state.fontsize + (g.depth ? 0 : 2)).attr('font-weight', 'bold').text(g.label);
        return;
      }
      h.append('rect').attr('width', 26).attr('height', 26).attr('rx', 3).attr('fill', g.color);
      drawGlyph(h, g.glyph, 18, 4, 4);
      h.append('text').attr('class', 'ar-header-label').attr('x', 34).attr('y', 18).attr('fill', g.color)
        .attr('font-size', state.fontsize).attr('font-weight', 'bold').text(g.label);
    });
    gHeaders.selectAll('.ar-header').call(d3.drag().on('start', dragStart).on('drag', dragMove).on('end', dragEnd));
  }

  function drawEdges() {
    drawTitleGaps();
    gEdges.selectAll('*').remove(); gLabels.selectAll('*').remove();
    edges.forEach(function (e) {
      var color = edgeColor(e), pts = shorten(e.points, END_GAP + ARROW - 1);
      if (e.bidirectional) pts = shorten(pts.slice().reverse(), END_GAP + ARROW - 1).reverse();
      var g = gEdges.append('g').datum(e).attr('class', 'ar-edge');
      var d = roundedPath(pts);
      g.append('path').attr('class', 'ar-edge-line').attr('d', d).attr('fill', 'none').attr('stroke-width', 1.7)
        .attr('stroke-dasharray', kindOf(e).dash || null).style('stroke', color);
      g.append('path').attr('d', arrowPath(e.points)).style('fill', color);
      if (e.bidirectional) g.append('path').attr('d', arrowPath(e.points.slice().reverse())).style('fill', color);
      g.append('path').attr('class', 'ar-edge-hit').attr('d', d).attr('fill', 'none').attr('stroke', 'transparent').attr('stroke-width', 14);
      drawPackets(g, e, color);
      var size = labelSize(e);
      if (size && e.at) drawLabel(gLabels.append('g').datum(e).attr('class', 'ar-edge-label'), e, size, color);
    });
    d3.selectAll('.ar-edge, .ar-edge-label')
      .on('mouseenter', function (ev, e) { highlight({ edge: e }); })
      .on('mousemove', function (ev, e) { showTooltip(ev, edgeTooltip(e)); })
      .on('mouseleave', function () { hideTooltip(); restoreHighlight(); });
  }

  function drawLabel(g, e, size, color) {
    g.attr('transform', 'translate(' + (e.at.x - size.w / 2) + ',' + (e.at.y - size.h / 2) + ')');
    if (size.label || size.protocol) g.append('rect').attr('class', 'ar-label-bg').attr('width', size.w).attr('height', size.h).attr('rx', 4);
    if (size.step) {
      g.append('rect').attr('y', size.h / 2 - 9).attr('width', size.step).attr('height', 18).attr('rx', 9).style('fill', color);
      g.append('text').attr('class', 'ar-step').attr('x', size.step / 2).attr('y', size.h / 2 + size.fs * 0.35).attr('text-anchor', 'middle')
        .attr('font-size', size.fs).attr('font-weight', 'bold').text(e.step);
    }
    var x = size.step + (size.w - size.step) / 2, y = 2 + size.fs;
    if (!size.label || !size.protocol) y = size.h / 2 + size.fs * 0.35;
    if (size.label) { g.append('text').attr('class', 'ar-label').attr('x', x).attr('y', y).attr('text-anchor', 'middle').attr('font-size', size.fs).text(size.label); y += size.fs + 2; }
    if (size.protocol) g.append('text').attr('class', 'ar-label ar-muted').attr('x', x).attr('y', y).attr('text-anchor', 'middle').attr('font-size', size.fs - 1).text(size.protocol);
  }

  // Black or white, whichever is easier to read on `color`.
  function textOn(color) {
    var c = d3.rgb(color);
    if (isNaN(c.r)) return '#fff';
    var l = [c.r, c.g, c.b].map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2] > 0.3 ? '#16202b' : '#fff';
  }

  function drawBox(g, n) {
    var fs = state.fontsize, ink = textOn(n.color), y = -n.lh / 2 + fs;
    g.append('rect').attr('class', 'ar-tile').attr('x', -n.w / 2).attr('y', -n.h / 2).attr('width', n.w).attr('height', n.h).attr('rx', 5).attr('fill', n.color);
    g.append('rect').attr('class', 'ar-focus').attr('x', -n.w / 2 - 4).attr('y', -n.h / 2 - 4).attr('width', n.w + 8).attr('height', n.h + 8)
      .attr('rx', 9).attr('fill', 'none').attr('stroke-width', 2);
    n.lines.concat(n.techLine || []).forEach(function (l, i) {
      var tech = i === n.lines.length;
      g.append('text').attr('class', 'ar-box-label').attr('y', y).attr('text-anchor', 'middle').attr('fill', ink).attr('fill-opacity', tech ? 0.8 : 1)
        .attr('font-size', tech ? fs - 2 : fs).attr('font-weight', tech ? 'normal' : 'bold').text(l);
      y += fs + 3;
    });
  }

  function drawNodes() {
    gNodes.selectAll('*').remove();
    var fs = state.fontsize;
    nodes.forEach(function (n) {
      var icon = DATA.icons[n.icon], g = gNodes.append('g').datum(n).attr('class', 'ar-node');
      if (n.shape === 'box') { drawBox(g, n); return; }
      if (icon.image) {
        g.append('rect').attr('x', -n.s / 2).attr('y', -n.s / 2).attr('width', n.s).attr('height', n.s).attr('rx', n.s * 0.16)
          .attr('class', icon.plate ? 'ar-plate' : null).attr('fill', 'transparent');
        g.append('image').attr('x', -n.s / 2).attr('y', -n.s / 2).attr('width', n.s).attr('height', n.s).attr('href', icon.image);
      } else {
        g.append('rect').attr('class', 'ar-tile').attr('x', -n.s / 2).attr('y', -n.s / 2).attr('width', n.s).attr('height', n.s).attr('rx', n.s * 0.16).attr('fill', n.color);
        drawGlyph(g, icon.glyph, n.s * 0.64, -n.s * 0.32, -n.s * 0.32);
      }
      g.append('rect').attr('class', 'ar-focus').attr('x', -n.s / 2 - 4).attr('y', -n.s / 2 - 4).attr('width', n.s + 8).attr('height', n.s + 8)
        .attr('rx', n.s * 0.16 + 4).attr('fill', 'none').attr('stroke-width', 2);
      var y = n.s / 2 + LABEL_GAP + fs - 2;
      n.lines.forEach(function (l) {
        g.append('text').attr('class', 'ar-label').attr('y', y).attr('text-anchor', 'middle').attr('font-size', fs).attr('font-weight', 'bold').text(l);
        y += fs + 3;
      });
      if (n.techLine) g.append('text').attr('class', 'ar-label ar-muted').attr('y', y - 1).attr('text-anchor', 'middle').attr('font-size', fs - 2).text(n.techLine);
    });
    gNodes.selectAll('.ar-node')
      .on('mouseenter', function (ev, n) { highlight({ node: n }); })
      .on('mousemove', function (ev, n) { showTooltip(ev, nodeTooltip(n)); })
      .on('mouseleave', function () { hideTooltip(); restoreHighlight(); })
      .on('click', function (ev, n) {
        ev.stopPropagation();
        state.pinned = state.pinned && state.pinned.node === n ? null : { node: n };
        restoreHighlight();
      })
      .call(d3.drag().on('start', dragStart).on('drag', dragMove).on('end', dragEnd));
    placeNodes();
  }
  function placeNodes() { gNodes.selectAll('.ar-node').attr('transform', function (n) { return 'translate(' + n.x + ',' + n.y + ')'; }); }

  // Title above and legend below the drawing; both are part of the exported image.
  function drawChrome() {
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    function add(b) { x0 = Math.min(x0, b.x0); y0 = Math.min(y0, b.y0); x1 = Math.max(x1, b.x1); y1 = Math.max(y1, b.y1); }
    nodes.forEach(function (n) { add(nodeBox(n)); });
    if (state.showGroups) groups.forEach(function (g) { add(endBox(g.name)); });
    edges.forEach(function (e) {
      e.points.forEach(function (p) { add({ x0: p.x, x1: p.x, y0: p.y, y1: p.y }); });
      if (e.at) add(labelBox(e));
    });
    gChrome.selectAll('*').remove();
    var fs = state.fontsize, left = x0;
    if (state.showTitle && OPTS.title) {
      var base = y0 - 26;
      if (OPTS.subtitle) {
        gChrome.append('text').attr('class', 'ar-label ar-muted').attr('x', left).attr('y', base).attr('font-size', fs).text(OPTS.subtitle);
        x1 = Math.max(x1, left + textWidth(OPTS.subtitle, fs));
        base -= fs + 9;
      }
      gChrome.append('text').attr('class', 'ar-label').attr('x', left).attr('y', base).attr('font-size', fs + 9).attr('font-weight', 'bold').text(OPTS.title);
      x1 = Math.max(x1, left + textWidth(OPTS.title, fs + 9, 'bold'));
      y0 = base - fs - 9;
    }
    var kinds = Object.keys(DATA.kinds).filter(function (k) { return edges.some(function (e) { return e.kind === k && !e.color; }); });
    // One plain line for every relationship needs no explanation, unless it was given a text.
    if (kinds.length === 1 && kinds[0] === 'relation' && !DATA.kinds.relation.named) kinds = [];
    if (state.showLegend && kinds.length) {
      var x = left, y = y1 + 36, limit = Math.max(x1, left + 300);
      kinds.forEach(function (k) {
        var kind = DATA.kinds[k], color = kind.color || 'var(--ar-edge)', w = textWidth(kind.label, fs - 1);
        if (x > left && x + 44 + w > limit) { x = left; y += 22; }
        gChrome.append('path').attr('d', 'M' + x + ',' + y + 'h26').attr('stroke-width', 1.7).attr('stroke-dasharray', kind.dash || null).style('stroke', color);
        gChrome.append('path').attr('d', 'M' + (x + 35) + ',' + y + 'l-9,-4.5v9Z').style('fill', color);
        gChrome.append('text').attr('class', 'ar-label ar-muted').attr('x', x + 43).attr('y', y + (fs - 1) * 0.35).attr('font-size', fs - 1).text(kind.label);
        x1 = Math.max(x1, x + 43 + w);
        x += 43 + w + 26;
      });
      y1 = y + 10;
    }
    bounds = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
  }

  // ---------------------------------------------------------------- render
  var renderToken = 0;
  function render() {
    var token = ++renderToken;
    sizeNodes();
    var placed = nodes.some(function (n) { return n.pos; }), cells = nodes.every(function (n) { return n.row !== null && n.col !== null; });
    function draw() {
      if (token !== renderToken) return;
      drawGroups(); drawEdges(); drawNodes(); drawChrome(); restoreHighlight();
    }
    function byHand() {
      nodes.forEach(function (n) { if (n.pos) { n.x = n.pos[0]; n.y = n.pos[1]; } });
      state.manual = !DATA.grid || placed;
      groupBoxes(); edges.forEach(function (e) { e.points = null; }); routeEdges(edges); draw();
    }
    if (DATA.grid) return layoutGrid().then(function () { if (token === renderToken) byHand(); });
    if (nodes.every(function (n) { return n.pos; })) { byHand(); return Promise.resolve(); }
    if (cells) { layoutCells(); byHand(); return Promise.resolve(); }
    return layoutElk().then(function () {
      if (token !== renderToken) return;
      if (placed) byHand(); else { state.manual = false; draw(); }
    });
  }
  // Text or label visibility changed: keep positions that were set by hand.
  function refresh() {
    if (!state.manual) return render();
    nodes.forEach(function (n) { n.pos = [n.x, n.y]; });
    return render();
  }

  // ---------------------------------------------------------------- drag
  var dragged = null;
  function dragStart(ev, d) {
    var members = nodeById.get(d.name) === d ? [d] : membersOf(d.name);
    dragged = { moved: false, x: ev.x, y: ev.y, from: members.map(function (n) { return { n: n, x: n.x, y: n.y }; }) };
    // The boundaries around a moved node change size, so connectors ending on them move too.
    dragged.edges = edges.filter(function (e) {
      return [e.source, e.target].some(function (end) {
        return members.some(function (n) { return n.name === end || inGroup(n, end); });
      });
    });
  }
  function dragMove(ev) {
    var dx = ev.x - dragged.x, dy = ev.y - dragged.y;
    if (!dragged.moved && Math.hypot(dx, dy) < 3) return;
    dragged.moved = true;
    hideTooltip();
    var lead = dragged.from[0];
    if (state.snap) {
      dx = Math.round((lead.x + dx) / GRID) * GRID - lead.x;
      dy = Math.round((lead.y + dy) / GRID) * GRID - lead.y;
    }
    dragged.from.forEach(function (f) { f.n.x = f.x + dx; f.n.y = f.y + dy; });
    groupBoxes(); routeEdges(dragged.edges); placeTitles(); placeNodes(); drawEdges();
    // Headers are moved, not redrawn: replacing the element would end its drag.
    gHeaders.selectAll('.ar-header').attr('transform', headerAt);
    gGroups.selectAll('rect').data(groups).attr('x', function (g) { return g.box.x; }).attr('y', function (g) { return g.box.y; })
      .attr('width', function (g) { return g.box.w; }).attr('height', function (g) { return g.box.h; });
  }
  function dragEnd() {
    if (dragged && dragged.moved) {
      state.manual = true;
      // Rounded like the saved positions, so those reproduce exactly this drawing.
      var at = currentPositions();
      nodes.forEach(function (n) { n.pos = at[n.name]; n.x = n.pos[0]; n.y = n.pos[1]; });
      groupBoxes(); placeNodes();
      // One router for all connectors, instead of a mix with the ELK routes.
      edges.forEach(function (e) { e.points = null; });
      routeEdges(edges); drawGroups(); drawEdges(); drawChrome(); restoreHighlight();
    }
    dragged = null;
  }

  // ---------------------------------------------------------------- highlight, tooltips
  var walkthrough = null, walkTarget = null;
  function restoreHighlight() { highlight(walkTarget || state.pinned); }
  function highlight(what) {
    var on = null, names = new Set(), lines = new Set();
    if (what && what.edges) { on = what; what.edges.forEach(function (e) { lines.add(e); names.add(e.source); names.add(e.target); }); }
    if (what && what.edge) { on = what.edge; lines.add(on); [on.source, on.target].forEach(function (x) { names.add(x); }); }
    if (what && what.node) {
      on = what.node; names.add(on.name);
      edges.forEach(function (e) {
        if (e.source === on.name || e.target === on.name) { lines.add(e); names.add(e.source); names.add(e.target); }
      });
    }
    function lit(n) { return names.has(n.name) || groups.some(function (g) { return names.has(g.name) && inGroup(n, g.name); }); }
    gNodes.selectAll('.ar-node').classed('ar-dim', function (n) { return on && !lit(n); }).classed('ar-on', function (n) { return on === n; });
    viewport.selectAll('.ar-edge, .ar-edge-label').classed('ar-dim', function (e) { return on && !lines.has(e); });
    gEdges.selectAll('.ar-edge').classed('ar-active', function (e) { return !!what && !!what.edges && lines.has(e); });
  }
  svg.on('click', function () { state.pinned = null; restoreHighlight(); });

  function nameOf(end) { return (nodeById.get(end) || groupById.get(end)).label; }
  function nodeTooltip(n) {
    if (n.tooltip) return escapeHtml(n.tooltip).replace(/\n/g, '<br>');
    var path = [];
    for (var g = n.group; g; g = groupById.get(g).parent) path.unshift(groupById.get(g).label);
    return '<b>' + escapeHtml(n.label) + '</b>' + (n.tech ? '<br>' + escapeHtml(n.tech) : '') +
      (path.length ? '<br><span style="opacity:.7">' + escapeHtml(path.join(' › ')) + '</span>' : '');
  }
  function edgeTooltip(e) {
    return '<b>' + escapeHtml(nameOf(e.source)) + (e.bidirectional ? ' ↔ ' : ' → ') + escapeHtml(nameOf(e.target)) + '</b>' +
      [e.label, e.protocol, kindOf(e).label].filter(Boolean).map(function (t) { return '<br>' + escapeHtml(t); }).join('');
  }

  // ---------------------------------------------------------------- view
  // The top bar is optional (show_top_panel=False): its height is then 0, never an early return.
  function viewportInsets() {
    var bar = document.querySelector('.top-panel');
    var top = bar ? bar.getBoundingClientRect().bottom + 12 : 16;
    var left = 16;
    document.querySelectorAll('.stats-panel').forEach(function (p) {
      if (p.style.display !== 'none') left = Math.max(left, p.getBoundingClientRect().right + 16);
    });
    return { top: top, left: left, right: 16, bottom: 16 + (walkthrough ? walkthrough.height() : 0) };
  }

  function fit(animated, box) {
    box = box || bounds;
    var rect = svg.node().getBoundingClientRect();
    var ins = viewportInsets();
    var availW = Math.max(50, rect.width - ins.left - ins.right);
    var availH = Math.max(50, rect.height - ins.top - ins.bottom);
    var k = Math.min(availW / Math.max(1, box.w), availH / Math.max(1, box.h), 1.5);
    var tx = ins.left + (availW - box.w * k) / 2 - box.x * k;
    var ty = ins.top + (availH - box.h * k) / 2 - box.y * k;
    var t = d3.zoomIdentity.translate(tx, ty).scale(k);
    (animated ? svg.transition().duration(400) : svg).call(zoom.transform, t);
  }

  // ---------------------------------------------------------------- export
  var STYLE_PROPS = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-opacity',
    'opacity', 'font-family', 'font-size', 'font-weight', 'text-anchor', 'dominant-baseline', 'paint-order',
    'stroke-linejoin', 'stroke-linecap', 'visibility'];

  function serializeSvg() {
    var src = svg.node();
    var clone = src.cloneNode(true);
    var a = src.querySelectorAll('*'), b = clone.querySelectorAll('*');
    for (var i = 0; i < a.length; i++) {
      var cs = window.getComputedStyle(a[i]), style = '';
      STYLE_PROPS.forEach(function (p) {
        var v = cs.getPropertyValue(p);
        if (v) style += p + ':' + v + ';';
      });
      b[i].setAttribute('style', style);
    }
    clone.querySelectorAll('.ar-packet').forEach(function (p) { p.remove(); });
    clone.querySelector('.ar-viewport').removeAttribute('transform');
    var pad = 24, x = bounds.x - pad, y = bounds.y - pad, w = bounds.w + 2 * pad, h = bounds.h + 2 * pad;
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    clone.setAttribute('viewBox', [x, y, w, h].join(' '));
    clone.setAttribute('width', w);
    clone.setAttribute('height', h);
    clone.removeAttribute('class');
    var bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    bg.setAttribute('x', x); bg.setAttribute('y', y); bg.setAttribute('width', w); bg.setAttribute('height', h);
    bg.setAttribute('fill', window.getComputedStyle(document.body).backgroundColor);
    clone.insertBefore(bg, clone.querySelector('.ar-viewport'));
    return { text: new XMLSerializer().serializeToString(clone), width: w, height: h };
  }

  function download(blob, filename) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 0);
  }

  function fileStem() { return (OPTS.title || 'architecture').replace(/[^\w.-]+/g, '_'); }

  function saveSvg() {
    var s = serializeSvg();
    download(new Blob([s.text], { type: 'image/svg+xml;charset=utf-8' }), fileStem() + '.svg');
  }

  function savePng() {
    var s = serializeSvg(), scale = 2;
    var img = new Image();
    var url = URL.createObjectURL(new Blob([s.text], { type: 'image/svg+xml;charset=utf-8' }));
    img.onload = function () {
      var canvas = document.createElement('canvas');
      canvas.width = Math.ceil(s.width * scale); canvas.height = Math.ceil(s.height * scale);
      var c = canvas.getContext('2d');
      c.scale(scale, scale);
      c.drawImage(img, 0, 0);
      URL.revokeObjectURL(url);
      canvas.toBlob(function (blob) { download(blob, fileStem() + '.png'); }, 'image/png');
    };
    img.src = url;
  }

  function saveJson(data, suffix) {
    download(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }), fileStem() + suffix + '.json');
  }
  function exportJson() { saveJson({ nodes: DATA.nodes, edges: DATA.edges, groups: DATA.groups }, ''); }
  function currentPositions() {
    var out = {};
    nodes.forEach(function (n) { out[n.name] = [Math.round(n.x * 10) / 10, Math.round(n.y * 10) / 10]; });
    return out;
  }
  function savePositions() { saveJson(currentPositions(), '_positions'); }
  // Back to the placement given in Python.
  function restorePositions() {
    nodes.forEach(function (n, i) { n.pos = DATA.nodes[i].pos; n.row = DATA.nodes[i].row; n.col = DATA.nodes[i].col; });
  }

  // ---------------------------------------------------------------- controls
  // Every control may live in a panel that is not rendered: bind through on() / querySelectorAll, never getElementById(...).addEventListener.
  function on(id, ev, fn) { var el = document.getElementById(id); if (el) el.addEventListener(ev, fn); return el; }

  on('saveSvgButton', 'click', saveSvg);
  on('savePngButton', 'click', savePng);
  on('exportButton', 'click', exportJson);
  on('positionsButton', 'click', savePositions);
  on('fitButton', 'click', function () { fit(true); });
  on('resetButton', 'click', function () { restorePositions(); render().then(function () { fit(true); }); });
  document.querySelectorAll('[data-direction]').forEach(function (button) {
    button.addEventListener('click', function () {
      state.direction = button.getAttribute('data-direction');
      document.querySelectorAll('[data-direction]').forEach(function (b) { b.classList.toggle('active', b === button); });
      // A new direction is a new automatic layout.
      nodes.forEach(function (n) { n.pos = null; if (!DATA.grid) n.row = n.col = null; });
      render().then(function () { fit(true); });
    });
  });
  [['snapToggle', 'snap', null], ['labelsToggle', 'showEdgeLabels', refresh], ['groupsToggle', 'showGroups', drawGroupsAndFrame],
    ['titleToggle', 'showTitle', drawChrome], ['legendToggle', 'showLegend', drawChrome],
    ['animateToggle', 'animate', applyAnimate]].forEach(function (c) {
    var box = on(c[0], 'change', function () { state[c[1]] = box.checked; if (c[2]) c[2](); });
    if (box) box.checked = state[c[1]];
  });
  applyAnimate();

  // The numbered connections as a captioned request flow; equal numbers are shown together.
  (function setupWalkthrough() {
    var steps = Array.from(d3.group(edges.filter(function (e) { return e.step; }), function (e) { return e.step; }));
    if (!steps.length) return;
    steps.sort(function (a, b) { return a[0].localeCompare(b[0], undefined, { numeric: true }); });
    walkthrough = D3BlocksWalkthrough({
      steps: steps.map(function (s) {
        return {
          edges: s[1],
          title: s[1].map(function (e) { return nameOf(e.source) + ' → ' + nameOf(e.target); }).join(', '),
          caption: s[1].map(function (e) { return [e.label, e.protocol].filter(Boolean).join(' · '); }).filter(Boolean).join(', ')
        };
      }),
      triggers: ['walkButton'],
      onOpen: function () { fit(true); },
      onStep: function (step) { walkTarget = { edges: step.edges }; restoreHighlight(); },
      onClose: function () { walkTarget = null; restoreHighlight(); fit(true); }
    });
    // Runs after the walkthrough's own handler: one click opens and plays.
    on('walkButton', 'click', function () {
      if (walkthrough.isOpen()) document.querySelector('.d3b-walk-play').click();
    });
  })();

  function drawGroupsAndFrame() { drawGroups(); drawTitleGaps(); drawChrome(); }

  // Theme (theme.js: runtime toggle; dark_mode='auto' follows the OS until toggled). bind() ignores a missing button.
  D3BlocksTheme.bind('themeBtn');

  // Search.
  (function setupSearch() {
    var input = document.getElementById('searchInput');
    var results = document.getElementById('searchResults');
    if (!input || !results) return;
    function close() { results.classList.remove('open'); results.innerHTML = ''; }
    function select(n) {
      close(); input.blur();
      state.pinned = { node: n };
      restoreHighlight();
      fit(true, { x: n.x - 260, y: n.y - 180, w: 520, h: 360 });
    }
    input.addEventListener('input', function () {
      var q = input.value.trim().toLowerCase();
      if (!q) { close(); return; }
      var hits = nodes.filter(function (n) {
        return (n.label + ' ' + n.tech).toLowerCase().indexOf(q) >= 0;
      }).slice(0, 30);
      results.innerHTML = hits.length ? '' : '<div class="search-item" style="opacity:0.6">No matches</div>';
      hits.forEach(function (n) {
        var item = document.createElement('div');
        item.className = 'search-item';
        item.textContent = String(n.label || n.name);
        item.addEventListener('click', function () { select(n); });
        results.appendChild(item);
      });
      results.classList.add('open');
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { var first = results.querySelector('.search-item'); if (first) first.click(); }
      if (e.key === 'Escape') { close(); input.blur(); }
    });
    document.addEventListener('click', function (e) {
      if (!results.contains(e.target) && e.target !== input) close();
    });
  })();

  // Side panels: stack below the top bar and collapse on title click (no panels -> no-op).
  (function setupPanels() {
    var panels = Array.prototype.slice.call(document.querySelectorAll('.stats-panel'));
    function position() {
      var bar = document.querySelector('.top-panel');
      var y = (bar ? bar.getBoundingClientRect().bottom : 0) + 8;
      panels.forEach(function (p) {
        if (p.style.display === 'none') return;
        p.style.top = y + 'px';
        p.style.maxHeight = Math.max(80, window.innerHeight - y - 12) + 'px';
        y += p.getBoundingClientRect().height + 10;
      });
    }
    panels.forEach(function (p) {
      var title = p.querySelector('.stats-panel-title');
      if (title) title.addEventListener('click', function () { p.classList.toggle('collapsed'); setTimeout(position, 0); });
      if (typeof ResizeObserver !== 'undefined') new ResizeObserver(position).observe(p);
    });
    window.addEventListener('resize', position);
    position();
  })();

  // ---------------------------------------------------------------- go
  if (!nodes.length) {
    d3.select('#ar-main').append('div').attr('class', 'ar-empty').text('Nothing to draw.');
    return;
  }
  window.__d3blocks_chart = { state: state, nodes: nodes, edges: edges, groups: groups, fit: fit, render: render,
    positions: currentPositions, svg: function () { return serializeSvg().text; } };
  window.__d3blocks_chart.ready = render().then(function () { fit(false); }, function (error) {
    console.error(error);
    d3.select('#ar-main').append('div').attr('class', 'ar-empty')
      .text('The automatic layout failed. Set row and col for every node, or positions, to place the nodes yourself.');
  });
})();
