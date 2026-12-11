<script>HTMLWidgets.widget({

  name: 'collapsibleTree',
  type: 'output',

  factory: function(el, width, height) {

    var i = 0,
    duration = 750,
    root = {},
    options = {},
    dims = {w: 0, h: 0},   // margin-corrected viewport
    layoutSpan = 1,        // extent of the sibling axis of the tree layout
    edgeStats = {mean: 1.5, min: 1, max: 1},
    treemap;

    // Optionally enable zooming, and limit to 1/5x or 5x of the original viewport
    var zoom = d3.zoom()
    .scaleExtent([1/5, 5])
    .on('zoom', function () {
      svg.attr('transform', d3.event.transform)
    })

    // create our tree object and bind it to the element
    // appends a 'group' element to 'svg'
    // moves the 'group' element to the top left margin
    var svg = d3.select(el).append('svg')
    .attr('width', width)
    .attr('height', height)
    .append('g');

    // Define the div for the tooltip
    var tooltip = d3.select(el).append('div')
    .attr('class', 'tooltip')
    .style('opacity', 0);

    // Map tree-layout coordinates (x = sibling axis, y = depth) to screen
    // coordinates for the active layout: horizontal, vertical or radial.
    function angleOf(x) {
      return (x / Math.max(layoutSpan, 1)) * (2 * Math.PI - 0.35);  // 0 = up, clockwise
    }
    function toXY(x, y) {
      var L = options.layout || 'horizontal';
      if (L === 'vertical') return [x, y];
      if (L === 'radial') {
        var a = angleOf(x);
        return [y * Math.sin(a), -y * Math.cos(a)];
      }
      return [y, x];
    }

    // Translate (and optionally scale) so the visible tree bbox is centered
    // in the svg viewport. fit = true also zooms out to make it all visible.
    function centerTree(fit) {
      if (!root || typeof root.descendants !== 'function') return;
      var nodes = root.descendants();
      if (!nodes.length) return;
      var L = options.layout || 'horizontal';

      var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      nodes.forEach(function(d) {
        var p = toXY(d.x, d.y);
        if (p[0] < minX) minX = p[0];
        if (p[0] > maxX) maxX = p[0];
        if (p[1] < minY) minY = p[1];
        if (p[1] > maxY) maxY = p[1];
      });

      // Padding for node radius + labels (labels sit right of / below nodes)
      var pad = (L === 'radial') ? 90 : 40;
      minX -= pad; maxX += pad; minY -= pad; maxY += pad;
      if (L === 'horizontal') maxX += 80;
      if (L === 'vertical') maxY += 30;

      var treeW = Math.max(maxX - minX, 1);
      var treeH = Math.max(maxY - minY, 1);
      var svgEl = d3.select(el).select('svg');
      var w = +svgEl.attr('width') || width;
      var h = +svgEl.attr('height') || height;
      var k = fit === true ? Math.min(w / treeW, h / treeH, 1.5) : 1;
      var tx = w / 2 - k * (minX + maxX) / 2;
      var ty = h / 2 - k * (minY + maxY) / 2;

      if (options.zoomable) {
        svgEl.call(zoom.transform, d3.zoomIdentity.translate(tx, ty).scale(k));
      } else {
        svg.attr('transform', 'translate(' + tx + ',' + ty + ') scale(' + k + ')');
      }
    }

    // Edge width with a user-controlled multiplier (Physics panel slider).
    // scale = 1 -> original widths; scale = 0 -> every edge gets the same
    // width (the mean of all edge widths); scale > 1 exaggerates differences.
    function edgeWidth(d) {
      var w = (d.data && d.data.edge_size != null) ? d.data.edge_size : 1.5;
      var m = (options.edgeWidthScale == null) ? 1 : +options.edgeWidthScale;
      return Math.max(0.5, edgeStats.mean + (w - edgeStats.mean) * m);
    }

    // ---- Styling helpers driven by the Physics panel -------------------
    var PALETTES = {
      viridis: ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'],
      warm:    ['#7f0000', '#d7301f', '#fc8d59', '#fdcc8a', '#fff7bc'],
      cool:    ['#08306b', '#2171b5', '#41b6c4', '#a1dab4', '#ffffcc'],
      sunset:  ['#2d1e5f', '#8e2c8a', '#d3436e', '#f98e52', '#fed976'],
      branch:  ['#1ABC9C', '#E74C3C', '#3498DB', '#F39C12', '#9B59B6',
                '#2ECC71', '#E67E22', '#1F77B4', '#D33F6A', '#7F8C8D']
    };

    function depthScale() {
      var maxDepth = 1;
      root.each(function(d) { if (d.depth > maxDepth) maxDepth = d.depth; });
      var cols = PALETTES[options.palette] || PALETTES.viridis;
      var step = maxDepth / (cols.length - 1);
      return d3.scaleLinear()
        .domain(cols.map(function(c, i) { return i * step; }))
        .range(cols).clamp(true);
    }

    // Returns a colour for a node, or null to keep the original colour.
    function paletteColor(d) {
      var p = options.palette;
      if (!p || p === 'original') return null;
      if (p === 'branch') {
        var a = d;
        while (a.parent && a.parent.parent) a = a.parent;   // top-level branch
        var idx = a.parent ? a.parent.children
          ? a.parent.children.indexOf(a)
          : (a.parent._children || []).indexOf(a) : 0;
        return PALETTES.branch[Math.max(idx, 0) % PALETTES.branch.length];
      }
      return depthScale()(d.depth);
    }

    function nodeFill(d) {
      return paletteColor(d) || d.data.node_color || (d._children ? options.fill : '#fff');
    }

    function nodeRadius(d) {
      var m = (options.nodeScale == null) ? 1 : +options.nodeScale;
      return (d.data.node_size || 10) * m;
    }

    function labelX(d) {
      var padding = nodeRadius(d) + 3;
      return d.children || d._children ? -1 * padding : padding;
    }

    function linkStroke(d) {   // null = CSS default
      return options.edgeColorByWeight ? weightColor(d) : paletteColor(d);
    }

    function linkOpacity() {
      return (options.linkOpacity == null) ? 1 : +options.linkOpacity;
    }

    // Highlight the path from a node up to the root, dim everything else.
    function highlightPath(d) {
      var ids = {};
      d.ancestors().forEach(function(a) { ids[a.id] = true; });
      svg.selectAll('g.node').classed('dimmed', function(n) { return !ids[n.id]; });
      svg.selectAll('path.link').classed('dimmed', function(n) { return !ids[n.id]; });
    }
    function clearHighlight() {
      svg.selectAll('.dimmed').classed('dimmed', false);
    }

    function dur() { return options.duration == null ? duration : +options.duration; }

    // Every node of the hierarchy, including collapsed ones.
    function allNodes() {
      var out = [];
      (function walk(n) {
        out.push(n);
        (n.children || n._children || []).forEach(walk);
      })(root);
      return out;
    }
    function computeEdgeStats() {
      var vals = allNodes().slice(1).map(function(k) {
        return (k.data && k.data.edge_size != null) ? k.data.edge_size : 1.5;
      });
      if (!vals.length) return;
      edgeStats = {
        mean: vals.reduce(function(a, b) { return a + b; }, 0) / vals.length,
        min: Math.min.apply(null, vals),
        max: Math.max.apply(null, vals)
      };
    }

    var WEIGHT_SCALE = d3.scaleLinear()
      .domain([0, 0.5, 1]).range(['#4575b4', '#fee08b', '#d73027']).clamp(true);
    function weightColor(d) {
      var w = (d.data && d.data.edge_size != null) ? d.data.edge_size : 1.5;
      var t = edgeStats.max > edgeStats.min ? (w - edgeStats.min) / (edgeStats.max - edgeStats.min) : 0.5;
      return WEIGHT_SCALE(t);
    }

    // Label placement for the active layout. 'tf' is the SVG transform.
    function labelAngle() {
      return options.labelAngle == null ? 45 : +options.labelAngle;
    }
    function labelPlace(d) {
      var L = options.layout || 'horizontal';
      var kids = !!(d.children || d._children);
      var r = nodeRadius(d), fs = +options.fontSize || 10;
      if (L === 'vertical') {
        var ang = labelAngle();
        var off = (kids ? -1 : 1) * (r + 4);
        if (ang < 5) {   // flat labels, centered above / below the node
          return { x: 0, y: (kids ? -1 : 1) * (r + fs * 0.8 + 2), anchor: 'middle', tf: null };
        }
        // Angled labels: leaves read downward, parents read upward.
        return { x: 0, y: 0, anchor: 'start',
                 tf: 'translate(0,' + off + ') rotate(' + (kids ? -ang : ang) + ')' };
      }
      if (L === 'radial') {
        var a = angleOf(d.x), deg = a * 180 / Math.PI - 90, pad = r + 3;
        if (Math.sin(a) < 0) return { x: -pad, y: 0, anchor: 'end', tf: 'rotate(' + (deg + 180) + ')' };
        return { x: pad, y: 0, anchor: 'start', tf: 'rotate(' + deg + ')' };
      }
      return { x: labelX(d), y: 0, anchor: kids ? 'end' : 'start', tf: null };
    }
    function placeLabel(d) {
      var p = labelPlace(d);
      d3.select(this)
        .attr('x', p.x).attr('y', p.y)
        .attr('text-anchor', p.anchor)
        .attr('transform', p.tf);
    }

    // Vertical layout: widen the sibling axis so neighbouring labels never
    // collide, whatever the number of visible leaves or the label angle.
    function verticalSpan() {
      var fs = +options.fontSize || 10, ang = labelAngle(), foot;
      var leaves = root.leaves();
      if (ang < 20) {   // nearly flat labels: footprint is the text width
        var maxLen = 0;
        leaves.forEach(function(l) { maxLen = Math.max(maxLen, String(l.data.name || '').length); });
        foot = maxLen * fs * 0.6 + 10;
      } else {          // angled labels: footprint is the line height / sin(angle)
        foot = fs * 1.5 / Math.sin(ang * Math.PI / 180);
      }
      var units = 1;
      for (var k = 1; k < leaves.length; k++) units += separationFun(leaves[k - 1], leaves[k]);
      return Math.max(dims.w, units * foot);
    }

    function makeTreemap() {
      var sib = (options.layout === 'vertical') ? dims.w : dims.h;
      layoutSpan = sib;
      treemap = d3.tree().size([sib, dims.w]).separation(separationFun);
    }

    function setLayout(name) {
      options.layout = name;
      makeTreemap();
      update(root);
      centerTree(true);
    }

    function update(source) {

      // Assigns the x and y position for the nodes
      if (options.layout === 'vertical') {
        layoutSpan = verticalSpan();
        treemap.size([layoutSpan, dims.w]);
      }
      var treeData = treemap(root);

      // Compute the new tree layout.
      var nodes = treeData.descendants(),
      links = treeData.descendants().slice(1);

      // Normalize for fixed-depth.
      nodes.forEach(function(d) {d.y = d.depth * options.linkLength});
      computeEdgeStats();

      // ****************** Nodes section ***************************

      // Update the nodes...
      var node = svg.selectAll('g.node')
      .data(nodes, function(d) {return d.id || (d.id = ++i); });

      // Enter any new modes at the parent's previous position.
      var nodeEnter = node.enter().append('g')
      .attr('class', 'node')
      .attr('transform', function(d) {
        return 'translate(' + toXY(source.x0, source.y0) + ')';
      })
      .on('click', click);

      // Tooltips and hover path highlight share one pair of handlers
      nodeEnter = nodeEnter
      .on('mouseover', function(d) {
        if (options.tooltip) mouseover(d);
        if (options.hoverPath) highlightPath(d);
      })
      .on('mouseout', function(d) {
        if (options.tooltip) mouseout(d);
        clearHighlight();
      });

      // Enable zooming, if specified
      if (options.zoomable) d3.select(el).select('svg').call(zoom)

      // Add Circle for the nodes
      nodeEnter.append('circle')
      .attr('class', 'node')
      .attr('r', 1e-6)
      .style('fill', nodeFill)
      .style('stroke-width', function(d) { return d.data.edge_size || (d._children ? 3 : 1) ;} )
      .style('stroke', function(d) { return d.data.edge_color ;} )
      .style('opacity', function(d) { return d.data.node_opacity ;} )
      ;
        
      // Add labels for the nodes
      nodeEnter.append('text')
      .attr('dy', '.35em')
      .style('font-size', options.fontSize + 'px')
      .text(function(d) { return d.data.name; });

      // UPDATE
      var nodeUpdate = nodeEnter.merge(node);

      // Transition to the proper position for the node
      nodeUpdate.transition()
      .duration(dur())
      .attr('transform', function(d) {
        return 'translate(' + toXY(d.x, d.y) + ')';
      });

      // Update the node attributes and style
      nodeUpdate.select('circle.node')
      .attr('r', nodeRadius) // default radius is 10, times the size multiplier
      .style('fill', nodeFill)
      .style('stroke-width', function(d) { return d.data.edge_size || (d._children ? 3 : 1) ;} )
      .style('stroke', function(d) { return d.data.edge_color ;} )
      .style('opacity', function(d) { return d.data.node_opacity ;} )
      .attr('cursor', 'pointer');

      // Re-apply font size so the slider (and any option change) takes effect
      // on existing labels, not only on newly entered nodes.
      nodeUpdate.select('text')
      .each(placeLabel)
      .style('font-size', options.fontSize + 'px');


      // Remove any exiting nodes
      var nodeExit = node.exit().transition()
      .duration(dur())
      .attr('transform', function(d) {
        return 'translate(' + toXY(source.x, source.y) + ')';
      })
      .remove();

      // On exit reduce the node circles size to 0
      nodeExit.select('circle')
      .attr('r', 1e-6);

      // On exit reduce the opacity of text labels
      nodeExit.select('text')
      .style('fill-opacity', 1e-6);

      // ****************** links section ***************************

      // Update the links...
      var link = svg.selectAll('path.link')
      .data(links, function(d) { return d.id; });

      // Enter any new links at the parent's previous position.
      var linkEnter = link.enter().insert('path', 'g')
      .attr('class', 'link')
      .style('stroke-width', edgeWidth)
      .attr('d', function(d){
        var o = { x: source.x0, y: source.y0 }
        return diagonal(o, o)
      });

      // UPDATE
      var linkUpdate = linkEnter.merge(link);

      // Transition back to the parent element position
      linkUpdate.transition()
      .duration(dur())
      .attr('d', function(d){ return diagonal(d, d.parent) })
      .style('stroke-width', edgeWidth)
      .style('stroke', linkStroke)
      .style('stroke-opacity', linkOpacity());

      // Remove any exiting links
      var linkExit = link.exit().transition()
      .duration(dur())
      .attr('d', function(d) {
        var o = {x: source.x, y: source.y}
        return diagonal(o, o)
      })
      .remove();

      // Store the old positions for transition.
      nodes.forEach(function(d){
        d.x0 = d.x;
        d.y0 = d.y;
      });

      // Creates a curved (diagonal) path from parent to the child nodes
      function diagonal(s, d) {
        var my = (s.y + d.y) / 2,
        p0 = toXY(s.x, s.y), p1 = toXY(s.x, my),
        p2 = toXY(d.x, my),  p3 = toXY(d.x, d.y);
        return 'M ' + p0[0] + ' ' + p0[1] + ' C ' +
        p1[0] + ' ' + p1[1] + ', ' +
        p2[0] + ' ' + p2[1] + ', ' +
        p3[0] + ' ' + p3[1];
      }

      // Toggle children on click.
      function click(d) {
        if (d.children) {
          d._children = d.children;
          d.children = null;
        } else {
          d.children = d._children;
          d._children = null;
        }
        update(d);
        // Hide the tooltip after clicking
        tooltip.transition()
        .duration(100)
        .style('opacity', 0)
        // Update inputs, if applicable
        if (options.input) {
          var nest = {},
          obj = d;
          // Navigate up the list and recursively find parental nodes
          for (var n = d.depth; n > 0; n--) {
            nest[options.hierarchy[n-1]] = obj.data.name
            obj = obj.parent
          }
          Shiny.onInputChange(options.input, nest)
        }
      }

      // Show tooltip on mouseover
      function mouseover(d) {
        tooltip.transition()
        .duration(200)
        .style('opacity', .9);

        // Show either a constructed tooltip, or override with one from the data
        //tooltip.html( d.data.tooltip || d.data.name + '<br>' +  options.attribute + ': ' + d.data.WeightOfNode )
        tooltip.html( d.data.tooltip )
        // Make the tooltip font size just a little bit bigger
        .style('font-size', (options.fontSize + 1) + 'px')
        .style('left', (d3.event.layerX) + 'px')
        .style('top', (d3.event.layerY - 30) + 'px');
      }
      // Hide tooltip on mouseout
      function mouseout(d) {
        tooltip.transition()
        .duration(500)
        .style('opacity', 0);
      }
    }

    return {
      renderValue: function(x) {
        // Assigns parent, children, height, depth
        root = d3.hierarchy(x.data, function(d) { return d.children; });
        root.x0 = height / 2;
        root.y0 = 0;

        // Attach options as a property of the instance
        options = x.options;

        // Update the canvas with the new dimensions
        svg = svg.attr('transform', 'translate('
        + options.margin.left + ',' + options.margin.top + ')')

        // width and height, corrected for margins
        var heightMargin = height - options.margin.top - options.margin.bottom,
        widthMargin = width - options.margin.left - options.margin.right;
        // declares a tree layout and assigns the size
        dims = {w: widthMargin, h: heightMargin};
        makeTreemap();

        // Calculate a reasonable link length, if not otherwise specified
        if (!options.linkLength) {
          options.linkResponsive = true
          options.linkLength = widthMargin / options.hierarchy.length
          if (options.linkLength < 10) {
            options.linkLength = 10 // Offscreen or too short
          }
        }

        // Optionally collapse after the second level
        if (options.collapsed) root.children.forEach(collapse);
        update(root);

        // Center the tree in the viewport on first render
        centerTree();

        // Collapse the node and all it's children
        function collapse(d) {
          if(d.children) {
            d._children = d.children
            d._children.forEach(collapse)
            d.children = null
          }
        }

        // Expose controls for the GUI panels
        window.__d3treeInstance = {
          root: root,
          options: options,
          update: update,
          svg: svg,
          centerTree: centerTree,
          setLayout: setLayout
        };
      },


      resize: function(width, height) {
        // Resize the canvas
        d3.select(el).select('svg')
        .attr('width', width)
        .attr('height', height);

        // width and height, corrected for margins
        var heightMargin = height - options.margin.top - options.margin.bottom,
        widthMargin = width - options.margin.left - options.margin.right;

        // Calculate a reasonable link length, if not originally specified
        if (options.linkResponsive) {
          options.linkLength = widthMargin / options.hierarchy.length
          if (options.linkLength < 10) {
            options.linkLength = 10 // Offscreen or too short
          }
        }
        // Update the treemap to fit the new canvas size
        dims = {w: widthMargin, h: heightMargin};
        makeTreemap();
        update(root)
      },
      // Make the instance properties available as a property of the widget
      svg: svg,
      root: root,
      options: options
    };
  }
});

function separationFun(a, b) {
  var height = a.data.node_size + b.data.node_size,
  // Scale distance to node_size, if defined
  distance = (height || 20) / 10;
  return (a.parent === b.parent ? 1 : distance);
};
</script>
