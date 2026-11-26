#!/usr/bin/env python


from flask import Flask
from flask import send_from_directory
from flask import request
from flask import render_template

import networkx as nx
from pprint import pformat, pprint
import json
import os

import community
import storage
from graph import api
import louvainPara
import numpy as np
from networkx.readwrite import json_graph

# from community import best_partition
# from louvainPara import best_partition

# from networkx.readwrite import d3_js


# def d3_json(G, group=None):
# """Converts a NetworkX Graph to a properly D3.js JSON formatted dictionary

# Parameters
# ----------
# G : graph
# a NetworkX graph
# group : string, optional
# The name 'group' key for each node in the graph. This is used to
# assign nodes to exclusive partitions, and for node coloring if visualizing.

# Examples
# --------
# >>> from networkx.readwrite import d3_js
# >>> G = nx.path_graph(4)
# >>> G.add_nodes_from(map(lambda i: (i, {'group': i}), G.nodes()))
# >>> d3_js.d3_json(G)
# {'links': [{'source': 0, 'target': 1, 'value': 1},
# {'source': 1, 'target': 2, 'value': 1},
# {'source': 2, 'target': 3, 'value': 1}],
# 'nodes': [{'group': 0, 'nodeName': 0},
# {'group': 1, 'nodeName': 1},
# {'group': 2, 'nodeName': 2},
# {'group': 3, 'nodeName': 3}]}
# """
# ints_graph = nx.convert_node_labels_to_integers(G,label_attribute="old_label")
# graph_nodes = ints_graph.nodes(data=True)
# graph_edges = ints_graph.edges(data=True)

# node_labels2 = nx.get_node_attributes(ints_graph,"old_label")  #[(b,a) for (a,b) in ints_graph.node_labels.items()]
# node_labels = [(b,a) for (a,b) in node_labels2.items()]

# #node_labels = [(b,a) for (a,b) in ints_graph.node_labels().items()] #nodes_iter().items()] #node_labels
# node_labels.sort()

# # Build up node dictionary in JSON format
# if group is None:
# graph_json = {'nodes': map(lambda n: {'name': str(node_labels[n][1]), 'group' : 0}, xrange(len(node_labels)))}
# else:
# try:
# graph_json = {'nodes' : map(lambda n: {'name': str(node_labels[n][1]), 'group' : graph_nodes[n][1][group]}, xrange(len(node_labels)))}
# except KeyError:
# raise nx.NetworkXError("The graph had no node attribute for '"+group+"'")

# # Build up edge dictionary in JSON format
# json_edges = list()
# for j, k, w in graph_edges:
# e = {'source' : j, 'target' : k}
# if any(map(lambda k: k=='weight', w.keys())):
# e['value'] = w['weight']
# else:
# e['value'] = 1
# json_edges.append(e)

# graph_json['links'] = json_edges
# return graph_json

app = Flask(__name__)
app.register_blueprint(api)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Output of `ng build` (Angular application builder: dist/<project>/browser).
FRONTEND_DIST = os.path.join(BASE_DIR, 'frontend', 'dist', 'frontend', 'browser')
LEGACY_APP_DIR = os.path.join(BASE_DIR, 'app')


def testGraph():
    G = nx.Graph()
    G.add_node("Coucou")
    G.add_node("Salut")
    G.add_node("Salut2")
    G.add_node("Salut3")
    G.add_node("Salut4")
    G.add_node("Bonjour")
    G.add_edge("Coucou", "Bonjour", weight=1)
    G.add_edge("Salut2", "Salut3", weight=1)
    G.add_edge("Salut", "Salut3", weight=5)
    G.add_edge("Salut2", "Salut4", weight=1)
    G.add_edge("Salut2", "Bonjour", weight=1)
    G.add_edge("Coucou", "Salut4", weight=1)

    dico = {"Salut": 0, "Salut2": 1, "Salut3": 2, "Salut4": 3, "Bonjour": 4, "Coucou": 5}

    attrs = np.array([[0.], [0.], [0.], [0.], [0.], [1.]])

    return G, dico, attrs

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(BASE_DIR, 'favicon.ico')


@app.route('/canvas.html')
@app.route('/testJSON.html')
def legacy_pages():
    return send_from_directory(LEGACY_APP_DIR, request.path.lstrip('/'))


@app.route('/<path:path>', methods=['GET'])
def static_proxy(path):
    # Built files (js, css, fonts...) are served as is; any other path is an
    # Angular route (/viewGraph/..., /about) handled by the app's index.html.
    if os.path.isfile(os.path.join(FRONTEND_DIST, path)):
        return send_from_directory(FRONTEND_DIST, path)
    return send_from_directory(FRONTEND_DIST, 'index.html')


@app.route('/')
def root():
    return send_from_directory(FRONTEND_DIST, 'index.html')

#@app.route('/', methods=['GET', 'POST'])
#def index():
#    return render_template('index.html')


# @app.route('/')
def get():
    response = ""
    g = nx.Graph()
    g.add_node("Coucou")
    g.add_node("Salut")
    g.add_node("Salut2")
    g.add_node("Salut3")
    g.add_node("Salut4")
    g.add_node("Bonjour")
    g.add_edge("Coucou", "Bonjour", weight=1)
    g.add_edge("Salut2", "Salut3", weight=1)
    g.add_edge("Salut", "Salut3", weight=5)
    g.add_edge("Salut2", "Salut4", weight=1)
    g.add_edge("Salut2", "Bonjour", weight=1)
    g.add_edge("Coucou", "Salut4", weight=1)

    dico = {"Salut": 0, "Salut2": 1, "Salut3": 2, "Salut4": 3, "Bonjour": 4, "Coucou": 5}

    attrs = np.array([[0.], [0.], [0.], [0.], [0.], [1.]])

    tfIdfTab = np.zeros([5, 1])

    # response += (louvainPara.modularity(G))
    response += str(g.nodes())

    # best_partition(G)
    response += ("<br>")
    response += ("Louvain graph ")
    # response += (pformat(community.best_partition(G)))

    response += ("<br>2ModLouvain graph + attributes ")

    # response += (pformat(louvainPara.best_partition(G, dico, attrs)))

    response += ("\n")
    # data = json_graph.node_link_data(G)

    graph_key = request.args['graph_key']

    response += ("""<html ng-app="graphApp"><head><title>Graphs</title>
    <script src="http://d3js.org/d3.v3.min.js"></script>
    <!--<script src="d3.v3.min.js"></script>-->
    <!--<script src="//ajax.googleapis.com/ajax/libs/angularjs/1.2.15/angular.min.js"></script>-->
    <style>
    
    .node {
        stroke: #fff;
        stroke-width: 1.5px;
    }
    
    .link {
        stroke: #999;
        stroke-opacity: .6;
    }
    
    </style>
    </head>
    <body> """ + headerGraph(graph_key) +
                 """<br><a href="modifyAreas?graph_key=""" + graph_key + """">Modify graph</a> <a href="graph.json?graph_key=""" + graph_key + """">JSON</a> <a href="canvas.html">Only attributes clustering</a>
    <!--<form target="/" method="post">
    <input type="text"></input>
    <input type="submit"></input>
    </form>-->
    
    <script>
    
    var width = 960,
        height = 500;
    
    var color = d3.scale.category20();
    
    var force = d3.layout.force()
        .charge(-120)
        .linkDistance(30)
        .size([width, height]);
    
    var svg = d3.select("body").append("svg")
        .attr("width", width)
        .attr("height", height);
    
    var graph;
    var req = new XMLHttpRequest;  
    req.overrideMimeType("application/json");  
    req.open('GET', "graph.json?graph_key=""" + graph_key + """", true);  
    var target = this;  
    req.onload  = function() {parseJSON(req, "graph.json?graph_key=""" + graph_key + """")};  
    req.send(null);

    function parseJSON(req, url){  
        if (req.status == 200) {  
            //var jsonResponse = req.responseJSON;  
            
            graph = JSON.parse(req.responseText);

            //graph = req.responseJSON; //res.data;                
            
                //d3.json("miserables.json", function(error, graph) {
                force
                    .nodes(graph.nodes)
                    .links(graph.links)
                    .start();

                var link = svg.selectAll(".link")
                    .data(graph.links)
                .enter().append("line")
                    .attr("class", "link")
                    .style("stroke-width", function(d) { return d.value; /*Math.sqrt(d.value);*/ });

                var node = svg.selectAll(".node")
                    .data(graph.nodes)
                .enter().append("circle")
                    .attr("class", "node")
                    .attr("r", 5)
                    .style("fill", function(d) { return color(d.group); })
                    .call(force.drag)
                //var node = svg.selectAll(".node").data(graph.nodes).enter().append("rect").attr("weight", 5).attr("height", 5);;
                
                //var node = svg.selectAll(".node").data(graph.nodes)
                //  .enter()
                
                node.append("title")
                    .text(function(d) { return d.label; });
                    
                node.append("text")
                    .text(function(d) { return d.label; });
                
                
                var texts = svg.selectAll("text.label")
                    .data(graph.nodes)
                    .enter().append("text")
                    .attr("class", "label")
                    .attr("fill", "black")
                    .text(function(d) {  return d.label;  });
                
                /*
                function tick() {
                    link.attr("d", function(d) {
                        var x1 = d.source.x,
                            y1 = d.source.y,
                            x2 = d.target.x,
                            y2 = d.target.y,
                            dx = x2 - x1,
                            dy = y2 - y1,
                            dr = Math.sqrt(dx * dx + dy * dy),

                            // Defaults for normal edge.
                            drx = dr,
                            dry = dr,
                            xRotation = 0, // degrees
                            largeArc = 0, // 1 or 0
                            sweep = 1; // 1 or 0

                            // Self edge.
                            if ( x1 === x2 && y1 === y2 ) {
                            // Fiddle with this angle to get loop oriented.
                            xRotation = -45;

                            // Needs to be 1.
                            largeArc = 1;

                            // Change sweep to change orientation of loop. 
                            //sweep = 0;

                            // Make drx and dry different to get an ellipse
                            // instead of a circle.
                            drx = 30;
                            dry = 20;
                            
                            // For whatever reason the arc collapses to a point if the beginning
                            // and ending points of the arc are the same, so kludge it.
                            x2 = x2 + 1;
                            y2 = y2 + 1;
                            } 

                        return "M" + x1 + "," + y1 + "A" + drx + "," + dry + " " + xRotation + "," + largeArc + "," + sweep + " " + x2 + "," + y2;
                    });

                    node.attr("transform", function(d) { return "translate(" + d.x + "," + d.y + ")"; });
                }*/
                
                
                //force.on("tick", tick);
                
                
                force.on("tick", function() {
                    link.attr("x1", function(d) { return d.source.x; })
                        .attr("y1", function(d) { return d.source.y; })
                        .attr("x2", function(d) { return d.target.x; })
                        .attr("y2", function(d) { return d.target.y; });

                    node.attr("cx", function(d) { return d.x; })
                        .attr("cy", function(d) { return d.y; });

                    texts.attr("transform", function(d) {
                        return "translate(" + d.x + "," + d.y + ")";
                    });
                });


                /*force.on("tick", function() {
                link.attr("x1", function(d) { return d.source.x; })
                    .attr("y1", function(d) { return d.source.y; })
                    .attr("x2", function(d) { return d.target.x; })
                    .attr("y2", function(d) { return d.target.y; });

                node.attr("cx", function(d) { return d.x; })
                    .attr("cy", function(d) { return d.y; });
                });*/
            //});
            
            
            
        }
    }
    
    
    /*function MyController($scope, $http) {
        
        $scope.add = function(){
        $http.get('graph.json')
        .then(function(res){
    });
    };
    }*/
    //var graph="+json.dumps(d3_json(G))+";"
    
    </script></body>""")
    return response


@app.route('/old')
def getOld():
    G, dico, attrs = testGraph()

    bestPartition2modLouvain = louvainPara.best_partition(G, dico, attrs)
    bestPartitionLouvain = community.best_partition(G)

    response = ""
    response += str(G.nodes())

    response += str(pformat(bestPartitionLouvain))
    response += str(pformat(bestPartition2modLouvain))

    response += "\n"
    graph_key = request.args.get('graph_key', 0)

    response += """<html ng-app="graphApp">
    <script src="http://d3js.org/d3.v3.min.js"></script>
    <!--<script src="d3.v3.min.js"></script>-->
    <!--<script src="//ajax.googleapis.com/ajax/libs/angularjs/1.2.15/angular.min.js"></script>-->
    <style>

    .node {
      stroke: #fff;
      stroke-width: 1.5px;
    }

    .link {
      stroke: #999;
      stroke-opacity: .6;
    }

    </style>
    <body> 
    <a href="graph.json">JSON</a>
    <form target="">
    <input type="text"></input>
    <input type="submit"></input>
    </form>
    </body>
    <script>
    
    var width = 960,
        height = 500;

    var color = d3.scale.category20();

    var force = d3.layout.force()
        .charge(-120)
        .linkDistance(30)
        .size([width, height]);
    
    var svg = d3.select("body").append("svg")
        .attr("width", width)
        .attr("height", height);
    
    
    var graph;
    var req = new XMLHttpRequest;  
    req.overrideMimeType("application/json");  
    req.open('GET', "graph.json", true);  
    var target = this;  
    req.onload  = function() {parseJSON(req, "graph.json")};  
    req.send(null);

    function parseJSON(req, url){  
        if (req.status == 200) {  
            //var jsonResponse = req.responseJSON;  
            
            
            graph = JSON.parse(req.responseText);

            //graph = req.responseJSON; //res.data;                
            
                //d3.json("miserables.json", function(error, graph) {
              force
                  .nodes(graph.nodes)
                  .links(graph.links)
                  .start();

              var link = svg.selectAll(".link")
                  .data(graph.links)
                .enter().append("line")
                  .attr("class", "link")
                  .style("stroke-width", function(d) { return d.value; /*Math.sqrt(d.value);*/ });

              var node = svg.selectAll(".node")
                  .data(graph.nodes)
                .enter().append("circle")
                  .attr("class", "node")
                  .attr("r", 5)
                  .style("fill", function(d) { return color(d.group); })
                  .call(force.drag);

              node.append("title")
                  .text(function(d) { return d.label; });
                  
              node.append("text")
                  .text(function(d) { return d.label; });
                
                
              var texts = svg.selectAll("text.label")
                    .data(graph.nodes)
                    .enter().append("text")
                    .attr("class", "label")
                    .attr("fill", "black")
                    .text(function(d) {  return d.label;  });

                force.on("tick", function() {
                    link.attr("x1", function(d) { return d.source.x; })
                        .attr("y1", function(d) { return d.source.y; })
                        .attr("x2", function(d) { return d.target.x; })
                        .attr("y2", function(d) { return d.target.y; });

                    node.attr("cx", function(d) { return d.x; })
                        .attr("cy", function(d) { return d.y; });

                    texts.attr("transform", function(d) {
                        return "translate(" + d.x + "," + d.y + ")";
                    });
                });


              /*force.on("tick", function() {
                link.attr("x1", function(d) { return d.source.x; })
                    .attr("y1", function(d) { return d.source.y; })
                    .attr("x2", function(d) { return d.target.x; })
                    .attr("y2", function(d) { return d.target.y; });

                node.attr("cx", function(d) { return d.x; })
                    .attr("cy", function(d) { return d.y; });
              });*/
            //});
            
        }
    }
    
    
    /*function MyController($scope, $http) {
        
        $scope.add = function(){
        $http.get('graph.json')
        .then(function(res){
    });
    };
    }*/
    
    
    //var graph="+json.dumps(d3_json(G))+";"
    
    //response += (
    
    </script>"""

    return response


@app.route('/graph.json')
def graphh():
    G, dico, attrs = testGraph()
    data = json_graph.node_link_data(G)
    response = json.dumps(data, indent=4)
    return response


def getDefaultGraphIfUndefined(graphKey):
    if graphKey is None:
        return testGraph()[0]
    try:
        return storage.get_graph(graphKey)[1]
    except storage.GraphNotFound:
        return testGraph()[0]


def graph2string(graph):
    """One edge per line: "source target weight"."""
    return "\n".join("%s %s %s" % (a, b, d.get("weight", 1)) for a, b, d in graph.edges(data=True))


def string2Graph(text):
    """Inverse of graph2string."""
    G = nx.Graph()
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            G.add_edge(parts[0], parts[1], weight=float(parts[2]) if len(parts) > 2 else 1)
    return G


@app.route('/modifyAreas')  # , methods=['GET'])
def modifyAreas():
    key = request.args.get('graph_key')
    theGraph = getDefaultGraphIfUndefined(key)
    response = ""
    response += ("""<a href="/?graph_key=""" + key + """">Back</a><br><h1>Modifying the graph</h1>
<form method="post" target="modifyAreas.html">
Links / weight<br>

<input type="text" name="graphkey" value=\"""" + key + """\"><br>
<textarea name="links">""" + graph2string(theGraph) +
                 """</textarea>

<p>
<input type="submit">
</form>

<p>
<form method="post" target="modifyAreas.html">

Attributes<br>

<input type="text" name="graphkey" value=\"""" + key + """\"><br>

<textarea name="attribs">



</textarea>
<p>
<input type="submit">


</form>
""")
    return response


@app.route('/modifyAreaS2', methods=['POST'])
def post():
    key = request.form["graphkey"]
    response = ""
    if request.form.get("attribs"):
        response += "attribs updated.<br>"
    else:
        response += key
        storage.save_graph(key, string2Graph(request.form.get("links", "")))
    response += "It should be updated now.<br>"
    response += "<p><a href=\"/?graph_key=" + key + "\">See that</p>"
    return response


def headerGraph(graph_key):
    out = '<a href="/?graph_key=' + graph_key + '&method=2ml">2modLouvain</a> - <a href="/?graph_key=' + graph_key + '&method=louvain">Louvain</a><br>'
    for stored in storage.list_graphs(limit=10, newest_first=True):
        out = out + ('<a href="/?graph_key=' + stored['keyUrl'] + '"><b> >' + stored['name'] + '<</b></a>\n')
    # else:
    #    self.response.out.write('An anonymous person wrote:')
    out = out + "<p><a href=\"/\">Defaut</a> <a href=\"/?graph_key=David\">David</a></p>"
    return out


# @app.route('/.*', methods=['GET'])
# def modifyAreas():
#    return "Lapin compris"


@app.errorhandler(404)
def page_not_found(error):
    return "bad 404", 404


@app.errorhandler(400)
def fourHundreds(error):
    # return request
    return "bad", 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
