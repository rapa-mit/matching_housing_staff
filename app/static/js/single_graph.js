function render_single_graph(data) {

    //console.log(data);
    window.dicti = JSON.parse(data.node2var);
    window.dicti_str = data.var2str;
    window.n = JSON.parse(data.n);
    window.node_map = data.graph.nodes
    window.newSrc = `
    digraph {
    graph [label="" labelloc="t", fontsize="20.0" tooltip=" "]
    node [shape=circle, style="filled" , fixedsize=true, height=0.5, fontsize=0.5]
    edge [arrowsize=.5]
    0 [id="0"label="N{n}:11"]
    }
    `;
    window.dotSrc = ``;
    window.dotSrcLines = new Array();

    window.parents = new Array();
    window.children = new Array();
    for (i = 0; i < n; i++) {
        parents.push(new Array());
        children.push(new Array());
    }
    window.visible = new Array();
    window.expanded = new Array(n).fill(false);
    window.stateStack = new Array();
    window.redoStack = new Array();
    window.adj = new Array(n).fill(0).map(row => new Array(n).fill(0));

    window.chosenNodes = new Set();
    window.actualVisible = new Array(n).fill(false);
    actualVisible[0] = true;
    window.actualVisibleStack = new Array();

    window.tooltip = d3.select("body")
        .append("div")
        .attr("class", "tooltip")
        .style("opacity", 0);

    stateStack.push(expanded.slice());
    actualVisibleStack.push(actualVisible.slice());

    //console.log("dotSrcLines = ", dotSrcLines);

    var s, t;
    for (k in data.graph.links) {
      s = data.graph.links[k].source;
      t = data.graph.links[k].target;
      // console.log(s)
      // console.log(t)
      children[s].push(t);
      parents[t].push(s);
      adj[s][t]++;
    }


    window.out_degree = adj.map(i => i.reduce((x, y) => x + y));
    window.graphviz = d3.select("#graph").graphviz();
    window.undoButton = d3.select("#undoButton");
    window.redoButton = d3.select("#redoButton");

    render(newSrc);

    setTimeout(reset, 123);
}




function render(dotSrc) {

    //setting button status
    //console.log("stateStack.length = ", stateStack.length);
    //console.log("redoStack.length = ", redoStack.length);
    d3.select("#undo").property("disabled", stateStack.length < 2);
    d3.select("#redo").property("disabled", redoStack.length == 0);
    var overallStatus = expanded.reduce((p, c) => p === c ? p : "x");
    //console.log("overallStatus!!!! = ", overallStatus);
    d3.select("#collapseAll").property("disabled", overallStatus == false);
    d3.select("#expandAll").property("disabled", overallStatus == true);


    buildGraph();
    dotSrc = dotSrcLines.join('\n');
    transition1 = d3.transition()
        .delay(0)
        .duration(200);
    graphviz
        .transition(transition1)
        .renderDot(dotSrc);

    edges = d3.selectAll('.edge');
    nodes = d3.selectAll('.node');
    nodes
        .on("click", function() {

            var id = d3.select(this).attr('id');

            // Skip in case this is a leaf
            if ("LEAF" !== node_map[id].type) {
              var title = d3.select(this).selectAll('title').text().trim();
              var text = d3.select(this).selectAll('text').text();
              var class1 = d3.select(this).attr('class');

              dotElement = title.replace('->', ' -> ');
              if (!(expanded[dotElement])) {
                  console.log("EXPAND!!!!!");
                  expanded[dotElement] = true;
              } else {
                  console.log("COLLAPSE!!!!!");
                  expanded[dotElement] = false;
              }

              stateStack.push(expanded.slice());
              //empty redo stack as a new action has been initiated
              redoStack = new Array();
              render(dotSrc);
            }
        })
        .on('mouseover', function() {
          var id = d3.select(this).attr('id');
          if ("LEAF" === node_map[id].type) {
            var neg_str = (node_map[id].value < 0) ? 'neg-' : '';
            var condition_id = Math.abs(node_map[id].value);
            if (condition_id in window.fluent_map)
              $('#toggle-fluent-'+neg_str+condition_id).parent().parent().addClass('active');
            else
              $('#toggle-action-'+neg_str+condition_id).parent().parent().addClass('active');
          }
        })
        .on('mouseout', function() {
          var id = d3.select(this).attr('id');
          if ("LEAF" === node_map[id].type) {
            var neg_str = (node_map[id].value < 0) ? 'neg-' : '';
            var condition_id = Math.abs(node_map[id].value);
            if (condition_id in window.fluent_map)
              $('#toggle-fluent-'+neg_str+condition_id).parent().parent().removeClass('active');
            else
              $('#toggle-action-'+neg_str+condition_id).parent().parent().removeClass('active');
          }
        })
        .on('dblclick', function() {
          var id = d3.select(this).attr('id');
          if ("LEAF" === node_map[id].type) {

            var neg_str = (node_map[id].value < 0) ? 'neg-' : '';
            var condition_id = Math.abs(node_map[id].value);

            if (condition_id in window.fluent_map)
              $('#toggle-fluent-'+neg_str+condition_id).click();
            else
              $('#toggle-action-'+neg_str+condition_id).click();
          }
        })
        .on('mouseover.tooltip', function(d) {
            tooltip.transition()
                .duration(300)
                .style("opacity", .8);
            tooltip.html(dicti_str[dicti[node_map[parseInt(d.key)].id]])
                .style("left", (d3.event.pageX) + "px")
                .style("top", (d3.event.pageY + 10) + "px");
        })
        .on("mouseout.tooltip", function() {
            tooltip.transition()
                .duration(100)
                .style("opacity", 0);
        })
        .on("mousemove", function() {
            tooltip.style("left", (d3.event.pageX) + "px")
                .style("top", (d3.event.pageY + 10) + "px");
        });
}


function buildGraph() {
    visible = new Array();
    expand(0);
    createDotFile();
}

function expand(node) {
    if (node < n && !visible.includes(node)) {
        visible.push(node);
        if (expanded[node]) {
            for (var i = 0; i < children[node].length; i++) {
                if (children[node][i] == node)
                    continue;
                expand(children[node][i]);
            }
        }
    }
    return;
}

function createDotFile() {
    var a, b;
    var x = out_degree.slice(0);
    dotSrcLines = newSrc.split('\n');
    var lastNode = 0;
    for (i = 0; i < visible.length; i++) {
        for (j = 0; j < visible.length; j++) {
            a = visible[i];
            b = visible[j];
            if (adj[a][b] > 0) {
                x[a] -= adj[a][b];
                for (k = 0; k < adj[a][b]; k++) {

                    dotSrcLines.splice(dotSrcLines.length - 2, 0,
                        a + " -> " + b + " [id=\"EId" +
                        a + b + "\" color=lightgrey]");

                }
            }
        }

        var new_edge = a + " [id=\"" + a + "\", label=\"";
        var node_ind = dicti[node_map[a].id];

        if (dicti_str[node_ind] == "or")
            new_edge += "&or;\", fillcolor=blue, color=none, fontcolor=white, style=filled]";
        else if (dicti_str[node_ind] == "and")
            new_edge += "&and;\", fillcolor=red, color=none, fontcolor=white, style=filled]";
        else {
            var col = "black";
            if (node_ind < 0)
              col = "grey";

            var shape = "oval";
            var h = "0.3";
            var w = "0.3";
            if (Math.abs(node_ind) in fluent_map) {
              shape = "box";
              h = "0.2";
              w = "0.2";
            }

            new_edge += "\", shape="+shape+", fillcolor="+col+", color="+col+", fontcolor=lightgrey, style=filled, height="+h+", width="+w+", fontsize=1.5]";
          }

        dotSrcLines.splice(dotSrcLines.length - 2, 0, new_edge);

    }
}

function undo() {
    console.log("UNDO!!!");
    if (stateStack.length > 1) {
        var poppedState = stateStack.pop();
        redoStack.push(poppedState);
        expanded = stateStack[stateStack.length - 1].slice();
        render(dotSrc);
    }
}

function redo() {
    console.log("REDO!!!");
    if (redoStack.length > 0) {
        var poppedState = redoStack.pop();
        stateStack.push(poppedState);
        expanded = stateStack[stateStack.length - 1].slice();
        render(dotSrc);
    }
}

function collapseAll() {
    expanded = new Array(n).fill(false);
    stateStack.push(expanded.slice());
    redoStack = new Array();
    render(dotSrc);
}

function expandAll() {
    expanded = new Array(n).fill(true);
    stateStack.push(expanded.slice());
    redoStack = new Array();
    render(dotSrc);
}

function reset() {
    graphviz.resetZoom();
    d3.select("svg").on("dblclick.zoom", null);
}
