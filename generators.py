"""Catalogue of the networkx generators offered in the graph library.

Each generator gets a set of example arguments that produce a small, readable
graph. Users can override them; values are validated to keep the server responsive.
"""

import inspect
import itertools
import numbers
import random
import threading

import networkx as nx

from errors import ApiError


def attributed_two_cities(n_per_group=10, p_same_age=0.7, p_other_age=0.5,
                          p_between_cities=0.01, spread=4.0, seed=42):
    """Demo graph for clustering on links + numeric node attributes.

    A small social network in two cities, Lyon and Brest. Each city has young
    people (age about 28, income about 24 k) and seniors (age about 58, income
    about 42 k): 4 groups of `n_per_group` people. Labels give the truth, e.g.
    "Lyon J3" (young) or "Brest S7" (senior); hover a node to see its attributes.

    * Links: dense inside a city (a bit denser between people of the same age,
      `p_same_age` vs `p_other_age`), almost none between cities.
    * Attributes `age` and `revenu`: depend only on the age group, with a
      standard deviation of `spread`.

    What the clustering methods see:

    * Louvain uses the links only: it finds the 2 cities.
    * 2-mod Louvain combines links and attributes (graph modularity + inertia
      modularity): it finds the 4 groups, city x age.

    Parameters
    ----------
    n_per_group : int
        People per (city, age) group; the graph has 4 * n_per_group nodes.
    p_same_age, p_other_age : float
        Link probability inside a city, between people of the same / another age group.
    p_between_cities : float
        Link probability between two people of different cities.
    spread : float
        Standard deviation of the attributes inside a group.
    seed : int
        Random seed (same seed = same graph).
    """
    if not 1 <= n_per_group <= MAX_NODES // 4:
        raise ValueError("n_per_group must be between 1 and %d" % (MAX_NODES // 4))
    rnd = random.Random(seed)
    profiles = (("J", 28.0, 24.0), ("S", 58.0, 42.0))  # (label, mean age, mean income in k)
    G = nx.Graph()
    people = []
    for city in ("Lyon", "Brest"):
        for tag, age, income in profiles:
            for i in range(1, n_per_group + 1):
                name = "%s %s%d" % (city, tag, i)
                G.add_node(name, age=round(rnd.gauss(age, spread), 1),
                           revenu=round(rnd.gauss(income, spread), 1))
                people.append((name, city, tag))
    for (a, city_a, tag_a), (b, city_b, tag_b) in itertools.combinations(people, 2):
        if city_a != city_b:
            p = p_between_cities
        else:
            p = p_same_age if tag_a == tag_b else p_other_age
        if rnd.random() < p:
            G.add_edge(a, b)
    return G


# Generators of this application, listed first in the library.
CUSTOM = {"attributed_two_cities": attributed_two_cities}

# Example arguments for generators whose parameters have no default.
# Random generators also get seed=42 automatically (see _defaults) so that the
# same graph is rebuilt when clustering is requested afterwards.
PRESETS = {
    "LCF_graph": {"n": 14, "shift_list": [5, -5], "repeats": 7},
    "LFR_benchmark_graph": {"n": 250, "tau1": 3, "tau2": 1.5, "mu": 0.1,
                            "average_degree": 5, "min_community": 20, "seed": 10},
    "barabasi_albert_graph": {"n": 50, "m": 2},
    "circulant_graph": {"n": 12, "offsets": [1, 3]},
    "configuration_model": {"deg_sequence": [3, 3, 3, 3, 2, 2, 2, 2, 1, 1]},
    "connected_watts_strogatz_graph": {"n": 30, "k": 4, "p": 0.1},
    "degree_sequence_tree": {"deg_sequence": [3, 3, 2, 2, 1, 1, 1, 1]},
    "directed_configuration_model": {"in_degree_sequence": [1, 2, 1, 0, 2],
                                     "out_degree_sequence": [2, 1, 1, 1, 1]},
    "directed_havel_hakimi_graph": {"in_deg_sequence": [1, 2, 1, 0, 2],
                                    "out_deg_sequence": [2, 1, 1, 1, 1]},
    "dual_barabasi_albert_graph": {"n": 50, "m1": 1, "m2": 3, "p": 0.5},
    "duplication_divergence_graph": {"n": 40, "p": 0.5},
    "expected_degree_graph": {"w": [3, 3, 3, 2, 2, 2, 1, 1, 1, 1]},
    "extended_barabasi_albert_graph": {"n": 50, "m": 2, "p": 0.2, "q": 0.2},
    "gaussian_random_partition_graph": {"n": 60, "s": 15, "v": 5, "p_in": 0.3, "p_out": 0.02},
    "general_random_intersection_graph": {"n": 20, "m": 10, "p": [0.2] * 10},
    "geometric_soft_configuration_graph": {"beta": 1.5, "n": 50, "gamma": 2.7, "mean_degree": 5},
    "grid_graph": {"dim": [4, 5]},
    "havel_hakimi_graph": {"deg_sequence": [3, 3, 2, 2, 2, 1, 1]},
    "interval_graph": {"intervals": [[1, 3], [2, 5], [4, 6], [5, 8], [7, 9]]},
    "k_random_intersection_graph": {"n": 20, "m": 10, "k": 3},
    "kneser_graph": {"n": 5, "k": 2},
    "maybe_regular_expander": {"n": 20, "d": 4},
    "newman_watts_strogatz_graph": {"n": 30, "k": 4, "p": 0.1},
    "partial_duplication_graph": {"N": 40, "n": 5, "p": 0.5, "q": 0.5},
    "planted_partition_graph": {"l": 4, "k": 10, "p_in": 0.5, "p_out": 0.02},
    "powerlaw_cluster_graph": {"n": 50, "m": 2, "p": 0.3},
    "prefix_tree": {"paths": [["a", "b", "c"], ["a", "b", "d"], ["a", "e"], ["f"]]},
    "prefix_tree_recursive": {"paths": [["a", "b", "c"], ["a", "b", "d"], ["a", "e"], ["f"]]},
    "random_clustered_graph": {"joint_degree_sequence": [[1, 0], [1, 0], [1, 0], [2, 0],
                                                         [1, 0], [2, 1], [0, 1], [0, 1]]},
    "random_degree_sequence_graph": {"sequence": [3, 3, 3, 3, 2, 2, 2, 2, 1, 1]},
    "random_k_out_graph": {"n": 20, "k": 3, "alpha": 0.5},
    "random_lobster": {"n": 20, "p1": 0.5, "p2": 0.3},
    "random_partition_graph": {"sizes": [15, 15, 15], "p_in": 0.4, "p_out": 0.02},
    "random_regular_expander_graph": {"n": 20, "d": 4},
    "random_regular_graph": {"d": 3, "n": 20},
    "random_shell_graph": {"constructor": [[10, 20, 0.8], [20, 40, 0.8]]},
    "relaxed_caveman_graph": {"l": 4, "k": 8, "p": 0.1},
    "stochastic_block_model": {"sizes": [15, 15, 15],
                               "p": [[0.4, 0.02, 0.02], [0.02, 0.4, 0.02], [0.02, 0.02, 0.4]]},
    "thresholded_random_geometric_graph": {"n": 40, "radius": 0.3, "theta": 0.1},
    "triad_graph": {"triad_name": "030T"},
    "turan_graph": {"n": 12, "r": 3},
    "uniform_random_intersection_graph": {"n": 20, "m": 10, "p": 0.2},
    "visibility_graph": {"series": [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]},
    "watts_strogatz_graph": {"n": 30, "k": 4, "p": 0.1},
}

HIDDEN_PARAMS = {"create_using", "backend", "backend_kwargs"}
MAX_INT = 1000     # largest number accepted in user parameters (n, sizes, ...)
MAX_NODES = 2000   # largest generated graph sent to the browser
MAX_EDGES = 20000


class GeneratorError(ApiError):
    pass


def _function(name):
    if name in CUSTOM:
        return CUSTOM[name]
    func = getattr(nx.generators, name, None)
    if name.startswith("_") or func is None or inspect.ismodule(func) \
            or inspect.isclass(func) or not callable(func):
        return None
    return func


def _signature(func):
    try:
        return inspect.signature(func)
    except (TypeError, ValueError):
        return None


def _is_scalar(value):
    return value is None or isinstance(value, (bool, numbers.Number, str))


def _defaults(name, func):
    """Example arguments for `name`, or None if no working example is known.

    Returns an ordered dict {param: value} covering the parameters shown to the user.
    """
    sig = _signature(func)
    if sig is None:
        return None
    preset = PRESETS.get(name, {})
    params = [p for p in sig.parameters.values()
              if p.name not in HIDDEN_PARAMS and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)]
    required = [p.name for p in params if p.default is p.empty and p.name not in preset]

    # Generators without a preset: legacy guesses (n=6, or 5 and 7 for two parameters).
    if required:
        guesses = {1: [6], 2: [5, 7]}.get(len(required))
        if guesses is None:
            return None
        preset = dict(preset, **dict(zip(required, guesses)))

    values = {}
    for p in params:
        if p.name in preset:
            values[p.name] = preset[p.name]
        elif p.name == "seed":
            values[p.name] = 42
        elif p.default is not p.empty and p.default is not None and _is_scalar(p.default):
            values[p.name] = p.default
    return values


def _check(value, path):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return
    if isinstance(value, numbers.Number):
        if abs(value) > MAX_INT:
            raise GeneratorError("value_too_large", "%s: value too large (max %d)" % (path, MAX_INT),
                                 param=path, max=MAX_INT)
        return
    if isinstance(value, list):
        if len(value) > MAX_INT:
            raise GeneratorError("list_too_long", "%s: list too long (max %d)" % (path, MAX_INT),
                                 param=path, max=MAX_INT)
        for v in value:
            _check(v, path)
        return
    raise GeneratorError("unsupported_type", "%s: unsupported value type" % path, param=path)


def build(name, overrides=None):
    """Build generator `name` with its example arguments updated by `overrides`."""
    func = _function(name)
    defaults = _defaults(name, func) if func else None
    if defaults is None:
        raise GeneratorError("not_a_generator", name + " is not an available generator", name=name)
    kwargs = dict(defaults)
    for key, value in (overrides or {}).items():
        if key not in kwargs:
            raise GeneratorError("unknown_param", "unknown parameter: " + key, param=key)
        _check(value, key)
        kwargs[key] = value
    try:
        g = func(**kwargs)
    except Exception as exc:
        # networkx messages are in English and too varied to translate: passed as detail.
        detail = str(exc) or type(exc).__name__
        args = _format_args(kwargs)
        raise GeneratorError("generator_failed", "%s%s: %s" % (name, args, detail),
                             name=name, args=args, detail=detail)
    if not isinstance(g, nx.Graph):
        raise GeneratorError("not_a_graph", name + " does not return a graph", name=name)
    if g.number_of_nodes() > MAX_NODES or g.number_of_edges() > MAX_EDGES:
        raise GeneratorError(
            "graph_too_large",
            "graph too large (%d nodes, %d edges; max %d nodes, %d edges)"
            % (g.number_of_nodes(), g.number_of_edges(), MAX_NODES, MAX_EDGES),
            nodes=g.number_of_nodes(), edges=g.number_of_edges(), maxNodes=MAX_NODES, maxEdges=MAX_EDGES)
    return g


def _format_args(kwargs):
    return "(" + ", ".join("%s=%r" % kv for kv in kwargs.items()) + ")"


_catalogue = None
_catalogue_lock = threading.Lock()


def catalogue():
    """Generators that build a graph with their example arguments (computed once)."""
    global _catalogue
    with _catalogue_lock:
        if _catalogue is None:
            result = []
            for name, func in list(CUSTOM.items()) + inspect.getmembers(nx.generators):
                if _function(name) is None:
                    continue
                defaults = _defaults(name, func)
                if defaults is None:
                    continue
                try:
                    build(name)
                except GeneratorError:
                    continue
                result.append({"name": name, "help": func.__doc__,
                               "params": [{"name": k, "value": v} for k, v in defaults.items()]})
            _catalogue = result
        return _catalogue


def info(name):
    for entry in catalogue():
        if entry["name"] == name:
            return entry
    return None
