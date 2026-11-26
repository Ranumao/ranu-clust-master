#!/usr/bin/env python
"""REST API (/api/v1/...) used by the Angular frontend."""

import json
import logging
import numbers
import random

import networkx as nx
import numpy as np
from flask import Blueprint, request

import community
import generators
from errors import ApiError, error_response
import louvainPara
import storage

api = Blueprint("api", __name__, url_prefix="/api/v1")


def condensedGraph(G):
    """
    Graph using Louvain
    """
    dicmod = community.best_partition(G)

    dicmodnames = {}

    cG = nx.Graph()

    for nod in set(dicmod.values()):
        name = ""
        for node in dicmod:
            if dicmod[node] == nod:
                name = str(name) + str(node) + ","
        for nod2 in dicmod:
            if dicmod[nod2] == nod:
                dicmodnames[nod2] = name
        cG.add_node(name)
    # iterate edges
    for a, b, data in G.edges(data=True):
        ca, cb = dicmodnames[a], dicmodnames[b]
        w_prec = cG.get_edge_data(ca, cb, {"weight": 0}).get("weight", 0)
        cG.add_edge(ca, cb, weight=data.get("weight", 0) + w_prec)

    return cG


def basicGraph():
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
    # Same node attributes as main.testGraph(), used by 2-mod Louvain.
    nx.set_node_attributes(G, {n: 0. for n in G}, "attr")
    G.nodes["Coucou"]["attr"] = 1.
    return G


def _is_number(value):
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def _attribute_matrix(H):
    """Attribute vectors for 2-mod Louvain, one row per node of H (labelled 0..n-1).

    Uses every node attribute that is numeric on all nodes; falls back to the
    weighted degree when the graph has none. Returns (authorIndex, tfIdfTab, source).
    """
    nodes = list(H.nodes)
    keys = sorted({k for _, d in H.nodes(data=True) for k in d if k != "orig"})
    keys = [k for k in keys if all(_is_number(H.nodes[n].get(k)) for n in nodes)]
    if keys:
        table = [[float(H.nodes[n][k]) for k in keys] for n in nodes]
        source = ", ".join(keys)
    else:
        table = [[float(H.degree(n, weight="weight"))] for n in nodes]
        source = "degree"
    authorIndex = {n: i for i, n in enumerate(nodes)}
    return authorIndex, np.array(table, dtype=float), source


CLUSTERING_METHODS = {"louvain": "louvain", "2modLouvain": "2modLouvain", "2ml": "2modLouvain"}


def cluster(g, method):
    """Run a clustering method on g.

    Returns (partition, attributes) where partition maps each node of g to a
    community number and attributes names what 2-mod Louvain used (None for Louvain).
    """
    # Work on a simple undirected graph with integer labels: both implementations
    # sort nodes and need positive weights.
    H = nx.convert_node_labels_to_integers(nx.Graph(g.to_undirected()), label_attribute="orig")
    if H.number_of_edges() == 0:
        raise ApiError("no_edges", "the graph has no edges")

    attributes = None
    if method == "louvain":
        partition = community.best_partition(H)
    else:
        authorIndex, tfIdfTab, attributes = _attribute_matrix(H)
        if not np.any(tfIdfTab.var(axis=0) > 0):
            # Zero total inertia: the attribute part of the criterion is undefined.
            raise ApiError("constant_attributes",
                           "the attributes (%s) are identical on every node" % attributes,
                           attributes=attributes)
        # Debug traces of louvainPara go to stderr when LOUVAINPARA_DEBUG=1.
        partition = louvainPara.best_partition(H, authorIndex, tfIdfTab)

    # Renumber communities 0..k-1 and map back to the original node labels.
    renumber = {}
    result = {}
    for n in sorted(partition):
        com = renumber.setdefault(partition[n], len(renumber))
        result[H.nodes[n]["orig"]] = com
    return result, attributes


def d3_json(G, group=None):
    """Converts a NetworkX Graph to a D3.js JSON formatted dictionary.

    >>> d3_json(nx.path_graph(2))
    {'nodes': [{'name': '0', 'group': 0, 'label': 0}, {'name': '1', 'group': 0, 'label': 1}],
     'links': [{'source': 0, 'target': 1, 'value': 1}]}
    """
    ints_graph = nx.convert_node_labels_to_integers(G, label_attribute="old_label")

    nodes = []
    for n, data in sorted(ints_graph.nodes(data=True), key=lambda item: item[0]):
        if group is None:
            node_group = 0
        else:
            try:
                node_group = data[group]
            except KeyError:
                raise nx.NetworkXError("The graph had no node attribute for '" + group + "'")
        node = {'name': str(data['old_label']), 'group': node_group, 'label': data['old_label']}
        # Scalar node attributes (those 2-mod Louvain can use), shown in the node tooltip.
        attributes = {k: v for k, v in data.items()
                      if k not in ('old_label', 'group') and isinstance(v, (numbers.Number, str))
                      and not isinstance(v, bool)}
        if attributes:
            node['attributes'] = attributes
        nodes.append(node)

    links = [{'source': j, 'target': k, 'value': w.get('weight', 1)}
             for j, k, w in ints_graph.edges(data=True)]

    return {'nodes': nodes, 'links': links}


@api.route('/graph')
def getFromId():
    """Graph as D3 JSON.

    graph_key: stored graph key or networkx generator name.
    params:    optional JSON object overriding the generator's example arguments.
    method:    optional clustering method (louvain, 2modLouvain).
    """
    key = request.args.get('graph_key', '')
    logging.info(key)
    if key == "":
        return error_response(400, "empty_key", "graph_key is empty")

    if generators.info(key) is not None:
        graphName = key
        try:
            overrides = json.loads(request.args.get('params') or '{}')
            if not isinstance(overrides, dict):
                raise ValueError
        except ValueError:
            return error_response(400, "params_not_json", "params must be a JSON object")
        try:
            g = generators.build(key, overrides)
        except generators.GeneratorError as exc:
            return json.dumps(exc.to_json(), default=str), 400
    else:
        try:
            graphName, g = storage.get_graph(key)
        except storage.GraphNotFound:
            return error_response(404, "graph_not_found", "graph not found: " + key, key=key)

    method = request.args.get('method', '')
    clustering = None
    if method:
        if method not in CLUSTERING_METHODS:
            return error_response(400, "unknown_method", "unknown method: " + method, method=method)
        method = CLUSTERING_METHODS[method]
        try:
            partition, attributes = cluster(g, method)
        except ApiError as exc:
            body = exc.to_json()
            body["params"]["method"] = method
            return json.dumps(body, default=str), 400
        except Exception as exc:
            logging.exception("clustering failed")
            detail = str(exc) or type(exc).__name__
            return error_response(500, "clustering_failed", "%s failed: %s" % (method, detail),
                                  method=method, detail=detail)
        g = g.copy()
        nx.set_node_attributes(g, partition, 'group')
        clustering = {'method': method,
                      'communities': len(set(partition.values())),
                      'attributes': attributes}

    d3Graph = d3_json(g, group='group' if clustering else None)
    d3Graph['name'] = graphName
    if clustering:
        d3Graph['clustering'] = clustering
    return json.dumps(d3Graph, indent=4, default=str)


@api.route('/graph/addTestGraph')
def addTestGraph():
    storage.save_graph(str(random.randint(100, 500)), basicGraph())
    return "Added!"


def _endpoint_label(endpoint, labels):
    """Link endpoints come back from the frontend as node indices (or node objects)."""
    if isinstance(endpoint, dict):
        endpoint = endpoint.get("index", endpoint.get("label"))
    if labels is not None and isinstance(endpoint, int) and 0 <= endpoint < len(labels):
        return labels[endpoint]
    return endpoint


def _hashable(label):
    return tuple(label) if isinstance(label, list) else label


@api.route('/restgraph/<graphname>', methods=['POST'])
def saveGraph(graphname):
    """Save a graph under `graphname`.

    If the body carries the `key` of a stored graph, that graph is updated
    (renamed) in place; otherwise a new graph is created. Returns its keyUrl.
    """
    reqJson = request.get_json()
    nodes = reqJson.get("nodes")
    labels = None
    if nodes:
        labels = [_hashable(n.get("label", n.get("name", i))) for i, n in enumerate(nodes)]

    G = nx.Graph()
    if labels:
        G.add_nodes_from(labels)
        # Node attributes sent back by the frontend (as received from GET /graph).
        for label, n in zip(labels, nodes):
            if isinstance(n.get("attributes"), dict):
                G.nodes[label].update(n["attributes"])
    for link in reqJson["links"]:
        G.add_edge(_endpoint_label(link["source"], labels),
                   _endpoint_label(link["target"], labels),
                   weight=float(link.get("value", 1)))

    key = reqJson.get("key")
    keyUrl = None
    if key:
        try:
            _, previous = storage.get_graph(key)
        except storage.GraphNotFound:
            previous = None
        if previous is not None:
            # Keep node attributes (e.g. those used by 2-mod Louvain) of nodes still present.
            for n, data in previous.nodes(data=True):
                if n in G:
                    for k, v in data.items():
                        G.nodes[n].setdefault(k, v)
            keyUrl = storage.update_graph(key, graphname, G)
    if keyUrl is None:
        keyUrl = storage.save_graph(graphname, G)

    return json.dumps({"message": graphname + " saved", "name": graphname, "keyUrl": keyUrl}), 200


@api.route('/restgraph/<keyUrl>', methods=['DELETE'])
def deleteGraph(keyUrl):
    try:
        storage.delete_graph(keyUrl)
    except storage.GraphNotFound:
        return error_response(404, "graph_not_found", "graph not found: " + keyUrl, key=keyUrl)
    return json.dumps({"message": keyUrl + " deleted"}), 200


@api.route('/restgraph')
def getAll():
    return json.dumps(storage.list_graphs())


@api.route('/libraryGraph')
def getAllGraphsInLibrary():
    """Generators that work, each with its example parameters."""
    return json.dumps(generators.catalogue(), default=str)


@api.route('/libraryGraph/<name>')
def getGeneratorInfo(name):
    entry = generators.info(name)
    if entry is None:
        return error_response(404, "not_a_generator", name + " is not an available generator", name=name)
    return json.dumps(entry, default=str)
