

from pprint import pprint

import numpy as np
import scipy
#from scipy import six
#from scipy.spatial.distance import pdist, squareform
#import modAttrEsp as ma

#!/usr/bin/python
# -*- coding: utf-8 -*-
"""
This module implements community detection.
"""
__all__ = ["partition_at_level", "modularity", "best_partition", "generate_dendogram", "induced_graph"]
__author__ = """Thomas Aynaud (thomas.aynaud@lip6.fr)"""
#    Copyright (C) 2009 by
#    Thomas Aynaud <thomas.aynaud@lip6.fr>
#    All rights reserved.
#    BSD license.

LOGOPERATIONS = False

import os
from pprint import pformat

# Debug traces (very verbose: whole matrices and statuses at every step), off by
# default because formatting them costs far more than the algorithm itself.
# Enable with the environment variable LOUVAINPARA_DEBUG=1, or louvainPara.DEBUG = True.
DEBUG = os.environ.get("LOUVAINPARA_DEBUG", "") not in ("", "0")


def _log(*args):
    if DEBUG:
        print(*args, file=sys.stderr)


def _plog(obj):
    if DEBUG:
        print(pformat(obj), file=sys.stderr)

__PASS_MAX = -1
__MIN = 0.000001

import networkx as nx
import sys
import types
import array

def _validate_vector(u, dtype=None):
    # XXX Is order='c' really necessary?
    u = np.asarray(u, dtype=dtype, order='c').squeeze()
    # Ensure values such as u=1 and u=[1] still return 1-D arrays.
    u = np.atleast_1d(u)
    if u.ndim > 1:
        raise ValueError("Input vector should be 1-D.")
    return u

def partition_at_level(dendogram, level) :
    """Return the partition of the nodes at the given level

    A dendogram is a tree and each level is a partition of the graph nodes.
    Level 0 is the first partition, which contains the smallest communities, and the best is len(dendogram) - 1.
    The higher the level is, the bigger are the communities

    Parameters
    ----------
    dendogram : list of dict
       a list of partitions, ie dictionnaries where keys of the i+1 are the values of the i.
    level : int
       the level which belongs to [0..len(dendogram)-1]

    Returns
    -------
    partition : dictionnary
       A dictionary where keys are the nodes and the values are the set it belongs to

    Raises
    ------
    KeyError
       If the dendogram is not well formed or the level is too high

    See Also
    --------
    best_partition which directly combines partition_at_level and generate_dendogram to obtain the partition of highest modularity

    Examples
    --------
    >>> G=nx.erdos_renyi_graph(100, 0.01)
    >>> dendo = generate_dendogram(G)
    >>> for level in range(len(dendo) - 1) :
    >>>     print "partition at level", level, "is", partition_at_level(dendo, level)
    """
    partition = dendogram[0].copy()
    for index in range(1, level + 1) :
        for node, community in list(partition.items()) :
            partition[node] = dendogram[index][community]
    return partition
    

def modularity(partition, graph) :
    """Compute the modularity of a partition of a graph

    Parameters
    ----------
    partition : dict
       the partition of the nodes, i.e a dictionary where keys are their nodes and values the communities
    graph : networkx.Graph
       the networkx graph which is decomposed

    Returns
    -------
    modularity : float
       The modularity

    Raises
    ------
    KeyError
       If the partition is not a partition of all graph nodes
    ValueError
        If the graph has no link
    TypeError
        If graph is not a networkx.Graph

    References
    ----------
    .. 1. Newman, M.E.J. & Girvan, M. Finding and evaluating community structure in networks. Physical Review E 69, 26113(2004).

    Examples
    --------
    >>> G=nx.erdos_renyi_graph(100, 0.01)
    >>> part = best_partition(G)
    >>> modularity(part, G)
    """
    if type(graph) != nx.Graph :
        raise TypeError("Bad graph type, use only non directed graph")

    inc = dict([])
    deg = dict([])
    links = graph.size(weight='weight')
    if links == 0 :
        raise ValueError("A graph without link has an undefined modularity")
    
    for node in graph :
        com = partition[node]
        deg[com] = deg.get(com, 0.) + graph.degree(node, weight = 'weight')
        for neighbor, datas in list(graph[node].items()) :
            weight = datas.get("weight", 1)
            if partition[neighbor] == com :
                if neighbor == node :
                    inc[com] = inc.get(com, 0.) + float(weight)
                else :
                    inc[com] = inc.get(com, 0.) + float(weight) / 2.

    res = 0.
    for com in set(partition.values()) :
        res += (inc.get(com, 0.) / links) - (deg.get(com, 0.) / (2.*links))**2
    return res


def best_partition(graph, authorIndex, tfIdfTab, partition = None, onlyAttrib1=False) :
    """Compute the partition of the graph nodes which maximises the modularity
    (or try..) using the Louvain heuristices

    This is the partition of highest modularity, i.e. the highest partition of the dendogram
    generated by the Louvain algorithm.
    
    Parameters
    ----------
    graph : networkx.Graph
       the networkx graph which is decomposed
    partition : dict, optionnal
       the algorithm will start using this partition of the nodes. It's a dictionary where keys are their nodes and values the communities

    Returns
    -------
    partition : dictionnary
       The partition, with communities numbered from 0 to number of communities

    Raises
    ------
    NetworkXError
       If the graph is not Eulerian.

    See Also
    --------
    generate_dendogram to obtain all the decompositions levels

    Notes
    -----
    Uses Louvain algorithm

    References
    ----------
    .. 1. Blondel, V.D. et al. Fast unfolding of communities in large networks. J. Stat. Mech 10008, 1-12(2008).

    Examples
    --------
    >>>  #Basic usage
    >>> G=nx.erdos_renyi_graph(100, 0.01)
    >>> part = best_partition(G)
    
    >>> #other example to display a graph with its community :
    >>> #better with karate_graph() as defined in networkx examples
    >>> #erdos renyi don't have true community structure
    >>> G = nx.erdos_renyi_graph(30, 0.05)
    >>> #first compute the best partition
    >>> partition = community.best_partition(G)
    >>>  #drawing
    >>> size = float(len(set(partition.values())))
    >>> pos = nx.spring_layout(G)
    >>> count = 0.
    >>> for com in set(partition.values()) :
    >>>     count = count + 1.
    >>>     list_nodes = [nodes for nodes in partition.keys()
    >>>                                 if partition[nodes] == com]
    >>>     nx.draw_networkx_nodes(G, pos, list_nodes, node_size = 20,
                                    node_color = str(count / size))
    >>> nx.draw_networkx_edges(G,pos, alpha=0.5)
    >>> plt.show()
    """
    
    #onlyAttrib1=True
    if onlyAttrib1:
        graph = nx.complete_graph(len(tfIdfTab))
    
    dendo = generate_dendogram(graph, authorIndex, tfIdfTab, partition)
    return partition_at_level(dendo, len(dendo) - 1 )
    
    
def critereCombinaison(statusTab):
    """
    Doit etre en accord avec calculateIncr
    """
    theSum=0
    for st in statusTab:
        theSum=theSum+__modularity(st)
    #theSum = __modularity(statusTab[1])
    #raw_input("att")
    #return __modularity(statusTab[1]) 
    return theSum/float(len(statusTab))
    
    
def calculateIncr(cur_mod, incrTab): 
    """
    Doit etre en accord avec critereCombinaison
    """
    theSum=0
    #incrTab[1] = 0.0-incrTab[1]
    for i in incrTab:
        theSum=theSum+i
    #assert(abs(incrTab[0]-incrTab[1]<0.01) )
    #theSum = incrTab[1]
    #return incrTab[1] #theSum/float(len(incrTab))
    return theSum/float(len(incrTab))
    
    
def generate_dendogram(graph, authorIndex, tfIdfTab, part_init = None) :
    """Find communities in the graph and return the associated dendogram

    A dendogram is a tree and each level is a partition of the graph nodes.  Level 0 is the first partition, which contains the smallest communities, and the best is len(dendogram) - 1. The higher the level is, the bigger are the communities
    
    
    Parameters
    ----------
    graph : networkx.Graph
        the networkx graph which will be decomposed
    part_init : dict, optionnal
        the algorithm will start using this partition of the nodes. It's a dictionary where keys are their nodes and values the communities

    Returns
    -------
    dendogram : list of dictionaries
        a list of partitions, ie dictionnaries where keys of the i+1 are the values of the i. and where keys of the first are the nodes of graph
    
    Raises
    ------
    TypeError
        If the graph is not a networkx.Graph

    See Also
    --------
    best_partition

    Notes
    -----
    Uses Louvain algorithm

    References
    ----------
    .. 1. Blondel, V.D. et al. Fast unfolding of communities in large networks. J. Stat. Mech 10008, 1-12(2008).

    Examples
    --------
    >>> G=nx.erdos_renyi_graph(100, 0.01)
    >>> dendo = generate_dendogram(G)
    >>> for level in range(len(dendo) - 1) :
    >>>     print "partition at level", level, "is", partition_at_level(dendo, level)
    """
    if type(graph) != nx.Graph :
        raise TypeError("Bad graph type, use only non directed graph")

    #special case, when there is no link 
    #the best partition is everyone in its community
    if graph.number_of_edges() == 0 :
        part = dict([])
        for node in graph.nodes() :
            part[node] = node
        return part
    
    current_graph = graph.copy()
    
    statusTab = []
    
    status = Status()
    status.init(current_graph, part_init)
    statusTab.append(status)
    
    #for numAttr in range(0,len(tfIdfTab[0])):
    statusA = Status()
    varTotFois2 = statusA.initAttribStatus(graph, authorIndex, tfIdfTab, part_init)
    statusTab.append(statusA)
    tfIdfTabTemp = tfIdfTab
    
    mod = critereCombinaison(statusTab)   #     __modularity(status)
    status_list = list()
    
    giniMatrix = None
    giniMatrix = calculateGiniMatrixInitial(None, tfIdfTab, authorIndex, None)
    __one_level(current_graph, statusTab, authorIndex, tfIdfTabTemp, giniMatrix=None)
    new_mod = critereCombinaison(statusTab)   #__modularity(status)
    
    partition, bijection = __renumber(statusTab[0].node2com)
    
    status_list.append(partition)
    mod = new_mod
    current_graph, authorIndexBis = induced_graph(partition, current_graph, statusTab)
    statusTab[0].init(current_graph)
    _log("Inducing attrib status")
    
    if statusTab[1] != None :
        #for st in statusTab[1:]:
        #print "@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@"
        statusTab[1].inducedAttribStatusTab(partition, tfIdfTabTemp, bijection)
        #tfIdfTabTemp = induced_tfIdfTab(tfIdfTab, statusTab, partition) #induced_tfIdfTab(partition, tfIdfTab, statusTab, bij)
        
        # LA IL FAUT CALCULER LA MATRICE DE GINI DU RESEAU
        #giniMatrix = calculateGiniMatrix(partition, tfIdfTab, authorIndex, varTotFois2)
        giniMatrix = firstInducedGiniMatrix(partition, giniMatrix, authorIndex)
    
        # ON LE FAIT A PARTIR DE partition ET DE tfIdfTab EN SE SERVANT DES VARIANCES "INTRA-CLASSES"
    
    #for i in range(1,len(statusTab)):
    #    newTfIdfTab, newAuthorIndex = statusTab[i].inducedAttribStatusTab(partition, tfIdfTab)
    
    while True :
        authorIndex = authorIndexBis
        __one_level(current_graph, statusTab, authorIndex, tfIdfTab, giniMatrix=giniMatrix)
        new_mod = critereCombinaison(statusTab)  #__modularity(status)
        if new_mod - mod < __MIN :
            _log("modularities")
            _log(__modularity(statusTab[0]))
            _log(__modularity(statusTab[1]))
            break
        partition, bijection  = __renumber(statusTab[0].node2com)
        
        status_list.append(partition)
        
        mod = new_mod
        current_graph, authorIndexBis = induced_graph(partition, current_graph, statusTab)
        giniMatrix = inducedGiniMatrix(partition, giniMatrix)
        
        statusTab[0].init(current_graph)
        
        if statusTab[1] != None :
        #for i in range(1,len(statusTab)):
        
            statusTab[1].inducedAttribStatusTab(partition, tfIdfTab, bijection)
            #statusTab[i].initAttribStatus(current_graph, authorIndex, tfIdfTab, numAttr, part_init)
    
    return status_list[:]


def _aggregate(out, coms, rows, giniMatrix, cols):
    """out[coms[r], coms[c]] += giniMatrix[rows[r], cols[c]] for every r, c.

    Row by row with np.add.at, which adds in index order: each cell receives its
    terms in the same order as the original double Python loop.
    """
    for r in range(len(rows)):
        np.add.at(out[coms[r]], coms, giniMatrix[rows[r], cols])
    return out


def firstInducedGiniMatrix(partition, giniMatrix, authorIndex):
    """
    Phase de fusion (la premiere fois)
    """
    k = len(set(partition.values()))
    keys = list(partition)
    coms = np.array([partition[i] for i in keys], dtype=np.int64)
    rows = np.array([authorIndex[i] for i in keys], dtype=np.int64)
    return _aggregate(np.zeros([k, k]), coms, rows, np.asarray(giniMatrix), rows)


def inducedGiniMatrix(partition, giniMatrix):
    """
    Phase de fusion
    """
    k = len(set(partition.values()))
    keys = np.array(list(partition), dtype=np.int64)
    coms = np.array([partition[i] for i in partition], dtype=np.int64)
    return _aggregate(np.zeros([k, k]), coms, keys, np.asarray(giniMatrix), keys)

def sqeuclidean(u, v):
    """
    Computes the squared Euclidean distance between two 1-D arrays.

    The squared Euclidean distance between `u` and `v` is defined as

    .. math::

       {||u-v||}_2^2.


    Parameters
    ----------
    u : (N,) array_like
        Input array.
    v : (N,) array_like
        Input array.

    Returns
    -------
    sqeuclidean : double
        The squared Euclidean distance between vectors `u` and `v`.

    """
    # Preserve float dtypes, but convert everything else to np.float64
    # for stability.
    utype, vtype = None, None
    if not (hasattr(u, "dtype") and np.issubdtype(u.dtype, np.inexact)):
        utype = np.float64
    if not (hasattr(v, "dtype") and np.issubdtype(v.dtype, np.inexact)):
        vtype = np.float64

    u = _validate_vector(u, dtype=utype)
    v = _validate_vector(v, dtype=vtype)
    u_v = u - v

    return np.dot(u_v, u_v)
    
def pdist_sqeuclidean(tfIdfTab):
    """Matrix of squared Euclidean distances between the rows of tfIdfTab."""
    X = np.asarray(tfIdfTab, dtype=float)
    Y = np.zeros([len(X), len(X)])
    for i in range(len(X)):
        d = X[i] - X
        Y[i] = (d * d).sum(axis=1)
    return Y


def calculateGiniMatrixInitial(partition, tfIdfTab, authorIndex, varTotFois2):
    _log("Calculating Gini Matrix Initial")
    
    Y=pdist_sqeuclidean(tfIdfTab)
    #Y = pdist(tfIdfTab, 'sqeuclidean')

    _log("division")
    Y = np.divide(Y, 0.0-float(len(tfIdfTab)**2))
    #return squareform(Y)
    
    return Y
    # mat = np.zeros([len(tfIdfTab), len(tfIdfTab)])
    
    # N = len(tfIdfTab)
    
    # for i in range(len(tfIdfTab)):
        # for j in range(i):
            # tmp = gini(tfIdfTab[i],tfIdfTab[j],N)
            # mat[i][j] = tmp
            # mat[j][i] = tmp
    # return mat
    

def calculateGiniMatrix(partition, tfIdfTab, authorIndex, varTotFois2):
    _log("Calculating Gini Matrix")
    varTot = varTotFois2 /2.0
    mat = np.zeros([len(set(partition.values())), len(set(partition.values()))])
    
    content = {}
    
    for k,v in list(partition.items()):
        # on calcule le contenu de chacun des groupes
        #content[v]=content.get(v, [])
        if v not in content:
            content[v]=[]
        content[v].append(authorIndex[k])
    
    for k, v in list(content.items()):
        partialArray = []
        
        for numRow in v:
            partialArray.append(tfIdfTab[numRow])
        #np.sum(np.var(tfIdfTab, axis=0)   )
        mat[k,k] = 2*np.sum(np.var(partialArray, axis=0)) * len(partialArray)**2 # /  ( len(tfIdfTab)**2 *  varTot )
        
        _log(mat[k,k])
        #np.var(tfIdfTab[:, 0] in v )      # variance des elem de content[k]
    _log("calculateGiniMatrix")
    for i in range(len(mat)):
        for j in range(len(mat)):
            if i == j :
                continue
            tabiplusj = []
            tabiplusj.extend(content[i])
            tabiplusj.extend(content[j])
            
            partialArrayIJ = []
            partialArrayI = []
            partialArrayJ = []
            for numRow in tabiplusj :
                partialArrayIJ.append(tfIdfTab[numRow])
            for numRow in content[i] :
                partialArrayI.append(tfIdfTab[numRow])
            for numRow in content[j] :
                partialArrayJ.append(tfIdfTab[numRow])
            
            #np.zeros([len(content[i])+len(content[j])])
            t = np.array(tabiplusj).tolist()
            
            #mat[i][j] = (np.var(np.array(tabiplusj)) - np.var(np.array(content[i]))/len(content[i])**2 - np.var(np.array(content[j]))/len(content[j])**2  ) / (2.0 * np.var(np.array(tabiplusj)))
            #print 0.0-np.sum(np.var(np.array(partialArrayIJ), axis=0)) / varTot
            #print np.sum(np.var(np.array(partialArrayIJ), axis=0))
            
            #mat[i][j] = (np.sum(np.var(np.array(partialArrayIJ), axis=0)) / varTot - mat[i][i] - mat[j][j]  ) # / (2.0) #  * np.sum(np.var(np.array(tabiplusj))))
            #mat[i][j] = (np.sum(np.var(np.array(partialArrayIJ), axis=0))*len(partialArrayIJ)**2 / varTot - mat[i][i]*len(tfIdfTab)**2 - mat[j][j]*len(tfIdfTab)**2  )  / (2.0) #  * np.sum(np.var(np.array(tabiplusj))))
            #print "carre total",2*np.sum(np.var(np.array(partialArrayIJ), axis=0))*len(partialArrayIJ)**2
            mat[i][j] = ((2*np.sum(np.var(np.array(partialArrayIJ), axis=0))*len(partialArrayIJ)**2 - mat[i][i] - mat[j][j])  / (2.0)) #  * np.sum(np.var(np.array(tabiplusj))))
            #mat[i][j] = (np.sum(np.var(np.array(partialArrayIJ), axis=0))  - mat[i][i] - mat[j][j]  ) / np.sum(np.var(np.array(tabiplusj)))
        #assert(mat[i][j]>0.1056)
        #assert(mat[i][j]<0.1057)
            #raw_input("uuu")
    # pour ce qui est entre les classes "normales" ?
    
    for i in range(len(mat)):
        for j in range(len(mat)):
            #mat[i][j] = mat[i][j] *(-2)*varTot
            mat[i][j] = mat[i][j] / (len(tfIdfTab)**2)*(-1)
    tsum = 0
    for i in range(len(mat)):
        for j in range(len(mat)):
            tsum=tsum+ mat[i][j] 
    _log(tsum)
    #assert(tsum<varTot*2+.00001)
    #assert(tsum>varTot*2-.00001)
    _log("Gini matrix OK")
    return mat
        

def induced_graph(partition, graph, statusTab) :
    """Produce the graph where nodes are the communities

    there is a link of weight w between communities if the sum of the weights of the links between their elements is w

    Parameters
    ----------
    partition : dict
       a dictionary where keys are graph nodes and values the part the node belongs to
    graph : networkx.Graph
        the initial graph

    Returns
    -------
    g : networkx.Graph
       a networkx graph where nodes are the parts

    Examples
    --------
    >>> n = 5
    >>> g = nx.complete_graph(2*n)
    >>> part = dict([])
    >>> for node in g.nodes() :
    >>>     part[node] = node % 2
    >>> ind = induced_graph(part, g)
    >>> goal = nx.Graph()
    >>> goal.add_weighted_edges_from([(0,1,n*n),(0,0,n*(n-1)/2), (1, 1, n*(n-1)/2)])
    >>> nx.is_isomorphic(int, goal)
    True
    """
    
    #il faut ajouter un dico nouveau sommet->anciens sommets
    
    induced = nx.Graph()
    induced.add_nodes_from(list(partition.values()))
    
    for node1, node2, datas in graph.edges(data = True) :
        weight = datas.get("weight", 1)
        com1 = partition[node1]
        com2 = partition[node2]
        w_prec = induced.get_edge_data(com1, com2, {"weight":0}).get("weight", 1)
        induced.add_edge(com1, com2, weight = w_prec + weight)

    newToOldNamesDic = {}
    for sommet in partition:
        newToOldNamesDic.setdefault(partition[sommet], [])
        newToOldNamesDic[partition[sommet]].append(sommet)
        
    return induced, newToOldNamesDic


def __renumber(dictionary) :
    """Renumber the values of the dictionary from 0 to n
    """
    count = 0
    ret = dictionary.copy()
    new_values = dict([])
    for key in list(dictionary.keys()) :
        value = dictionary[key]
        new_value = new_values.get(value, -1)
        if new_value == -1 :
            new_values[value] = count
            new_value = count
            count = count + 1
        ret[key] = new_value
        
    return ret, new_values


def __load_binary(data) :
    """Load binary graph as used by the cpp implementation of this algorithm
    """
    if isinstance(data, str) :
        data = open(data, "rb")
        
    reader = array.array("I")
    reader.fromfile(data, 1)
    num_nodes = reader.pop()
    reader = array.array("I")
    reader.fromfile(data, num_nodes)
    cum_deg = reader.tolist()
    num_links = reader.pop()
    reader = array.array("I")
    reader.fromfile(data, num_links)
    links = reader.tolist()
    graph = nx.Graph()
    graph.add_nodes_from(list(range(num_nodes)))
    prec_deg = 0
    
    for index in range(num_nodes) :
        last_deg = cum_deg[index]
        neighbors = links[prec_deg:last_deg]
        graph.add_edges_from([(index, int(neigh)) for neigh in neighbors])
        prec_deg = last_deg
        
    return graph


def __one_level(graph, statusTab, authorIndex, tfIdfTab, giniMatrix=None ) :
    """Compute one level of communities
    retour: dic ancienne vers nouvelle communaute
    """
    modif = True
    nb_pass_done = 0
    cur_mod = critereCombinaison(statusTab)  #__modularity(status)
    new_mod = cur_mod
    
    #for node in graph.nodes() :
    #    assert(statusTab[0].node2com[node] ==statusTab[1].node2com[node] )

    level = _LevelAttributes(graph, statusTab, authorIndex, tfIdfTab, giniMatrix)

    while modif and nb_pass_done != __PASS_MAX :
        cur_mod = new_mod
        modif = False
        nb_pass_done += 1
        numNode = 0
        _log("nodes:"+str(list(graph.nodes)))
        for node in list(graph.nodes) :
            #print "#################################"
            
            if ((numNode % 20) == 0) or (numNode < 100):
                _log("NODE###########", node, numNode)
            numNode = numNode + 1

            com_node = statusTab[0].node2com[node] #! node2com mis ou ?
            best_com = com_node
            
            best_increase = 0
            neigh_communities = __neighcom(node, graph, statusTab, level)
            
            #assert(statusTab[0].node2com[node] == com_node)
            #assert(statusTab[1].node2com[node] == com_node)
            
            degc_totw_tab = []
            
            for i in range(len(statusTab)):
                # calcul du degre normalise du sommet
                degc_totw_tab.append( statusTab[i].gdegrees.get(node, 0.) / (statusTab[i].total_weight*2.) )
                #if i>0:
                #    degc_totw_tab[len(degc_totw_tab)-1]=( statusTab[i].gdegrees.get(node, 0.)  )
                #pprint(neigh_communities)
                if com_node in neigh_communities:
                    theWeight = neigh_communities[com_node][i]
                else:
                    #donc il faut calculer ses gini avec les autres points de sa communaute pour l'enlever (le weight).
                    #on fait l'inverse de la transfo du tfidftab en tableau de gini. On connait la var de la classe (internal).
                    #on lui enleve 
                    
                    theWeight=0
                    
                    if i == 0:
                        theWeight = 0
                        for k,v in list(statusTab[i].node2com.items()):
                            if v==com_node:
                                if k != node:
                                    if k in graph[node]:
                                        if "weight" in graph[node][k]:
                                            theWeight = theWeight + graph[node][k]["weight"]
                                        else:
                                            theWeight = theWeight + 1
                                        
                    else:
                        #autresSommetsDeLaCommunaute=[]
                        for k,v in list(statusTab[i].node2com.items()):
                            #print "kv",k,v
                            if v==com_node:
                                if k != node:
                                    #changer la
                                    #autresSommetsDeLaCommunaute.append()
                            
                                    #for i in autresSommetsDeLaCommunaute:
                                    if giniMatrix != None :
                                        theWeight = theWeight + giniMatrix[node][k]
                                        #print giniMatrix[node][k]
                                    else:
                                        theWeight = theWeight + gini(tfIdfTab[authorIndex[node]], tfIdfTab[authorIndex[k]], len(tfIdfTab))
                                        #print "b",gini(tfIdfTab[authorIndex[node]], tfIdfTab[authorIndex[k]], len(tfIdfTab))
                                        #print tfIdfTab[authorIndex[node]], tfIdfTab[authorIndex[k]]
                                        
                                    #if len(statusTab[0].node2com.keys()) == 1:
                                    #    print statusTab[1]
                                    #    pprint(neigh_communities )
                                    #    print "fin"
                                    #    
                #raw_input("remove "+str(theWeight))
                
                #if (com_node == 14) or(com_node == 15) or (com_node == 19717) :
                #    raw_input("15!")
                
                #with open("addRem.txt", "a") as myfile:
                #    myfile.write("__##remove "+str(node)+" "+str(com_node)+"       \n" )
                
#                try:
#                    assert(statusTab[i].node2com[node] == com_node)
#                    assert(abs(statusTab[i].degrees[com_node]) >= abs(statusTab[i].gdegrees[node]))
#                except:
#                    print statusTab[i].degrees[com_node], statusTab[i].gdegrees[node])
#                    print "assert(abs(statusTab[i].degrees[com_node]) >= abs(statusTab[i].gdegrees[node]))"     

                if abs(statusTab[i].degrees[com_node]) <= abs(statusTab[i].gdegrees[node]):
                    statusTab[i].degrees[com_node] = abs(statusTab[i].gdegrees[node])

                __remove(node, com_node, theWeight, statusTab[i])
                
                #assert(statusTab[1].node2com[node] == com_node)
                
                #print st
            assert(statusTab[0].node2com[node] == statusTab[1].node2com[node])
                        
            incrs={}
            
            for com, dnc in list(neigh_communities.items()) :
                #partCandidate = statusTab[0].node2com.copy()
                #partCandidate[node]=com
                incrTab = []
                for i in range(len(statusTab)):
                    totw = statusTab[i].total_weight
                    deg = dnc[i] #neigh_communities.get(com, 0.)
                    #raw_input()
                    #statusTab:
                    if i ==0:
                        #incr2 = ((statusTab[i].internals[com]+2*dnc[i])/totw - ((statusTab[i].degrees[com]+deg)/totw)**2)-  (statusTab[i].internals[com]/totw - (statusTab[i].degrees[com]/totw)**2 - (deg/totw)**2)                    
                        
                        #assert(( ( dnc[i]  - statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i] ) / abs(totw) ) < 2)
                        #assert(( ( dnc[i]  - statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i] ) / abs(totw) ) > -2)
                        incrTab.append( ( dnc[i]  - statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i] ) / abs(totw) )
                        #incrTab.append(incr2)
                    else:
                        #incr2 = ((statusTab[i].internals[com]+2*dnc[i])/totw - ((statusTab[i].degrees[com]+deg)/totw)**2)-  (statusTab[i].internals[com]/totw - (statusTab[i].degrees[com]/totw)**2 - (deg/totw)**2)
                        #assert( (0.0 - abs( dnc[i])  + abs(statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i])) / abs(totw) <=2 )
                        #assert( (0.0 - abs( dnc[i])  + abs(statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i])) / abs(totw) >= -2 )
                        
                        
                        incrTab.append( (0.0 - abs( dnc[i])  + abs(statusTab[i].degrees.get(com, 0.) * degc_totw_tab[i])) / abs(totw)  )
                        #incrTab.append(incr2)
                        
                    #assert(incrTab[len(incrTab)-1]>-2.0)
                    #assert(incrTab[len(incrTab)-1]<2.0)
                # for i in range(len(statusTab)):
                    # if best_com in neigh_communities:
                        # theWeight = neigh_communities[1][i]
                    # else:
                        # theWeight = 0
                    # __insert(node, 1, theWeight      , statusTab[i])
                #raw_input("ooo")
                #raw_input()
                incr = calculateIncr(cur_mod, incrTab)
                incrs[com]=incr.copy()
                if incr > best_increase :
                    best_increase = incr
                    best_com = com
                    
            #raw_input("aerty"+str(node))
            #raw_input()
            
            for i in range(len(statusTab)):
                if best_com in neigh_communities:
                    theWeight = neigh_communities[best_com][i]
                else:
                    theWeight = 0
                #raw_input("insert "+str(theWeight))
                __insert(node, best_com, theWeight, statusTab[i])
            assert(statusTab[0].node2com[node] == statusTab[1].node2com[node])
            level.moved(node, best_com)
            
            #raw_input()
            if best_com != com_node :
                modif = True
                #raw_input("___")
                if(LOGOPERATIONS):
                    with open("logLouvainCarre.txt", "a") as myfile:
                        myfile.write(str(__modularity(statusTab[0]))+","+str(__modularity(statusTab[1]))+"\n")
            #assert(len(set(statusTab[0].node2com.values())) != 1)
            
            #raw_input()
        new_mod = critereCombinaison(statusTab) #__modularity(status)
        _log("Mod end of level:", new_mod)
        #raw_input("aaaa")
        
        #if new_mod == cur_mod:
        #    break
        if new_mod - cur_mod < __MIN :
            break
    _plog(statusTab)
    return new_mod
            
def gini(u,v, N):
    return (0.0-    ((u-v)**2).sum()/(N**2))
    
    
def phiHuyghens(meanVector, inertieTot, N, node, authorIndex, tfIdfTab):
    #print tfIdfTab[authorIndex[node]][1]
    #if node == '7523207':
    #    print (0.0-( inertieTot           +  ((meanVector- tfIdfTab[authorIndex[node]])**2).sum()            ) /(N))
    
    return 0.0-( inertieTot           +  ((meanVector- tfIdfTab[authorIndex[node]])**2).sum()            ) /(N)
    
    
def phi(node, authorIndex, tfIdfTab):
    theSum=0
    for i in range(len(tfIdfTab)):
        theSum = theSum + gini(tfIdfTab[authorIndex[node]], tfIdfTab[i], len(tfIdfTab))
    return theSum
    
    
    
#def phi(node, authorIndex, tfIdfTab, numAttr):
#    theSum=0
#    for i in range(len(tfIdfTab)):
#        theSum = theSum + gini(tfIdfTab[authorIndex[node]][numAttr], tfIdfTab[i][numAttr], len(tfIdfTab))
#    return theSum
            
            
def retroNode2com(partition):
    retro = {}
    #pprint(partition)
    for k,v in list(partition.items()):
        l=retro.get(v,list([]))
        l.append(k)
        retro[v]=l
    #pprint(retro)
    return retro
    
    
    
class Status :
    """
    To handle several data in one struct.
    Could be replaced by named tuple, but don't want to depend on python 2.6
    """
    node2com = {}
    total_weight = 0
    internals = {}
    degrees = {}
    gdegrees = {}
    
    def __init__(self) :
        self.node2com = dict([])
        self.total_weight = 0
        self.degrees = dict([])
        self.gdegrees = dict([])
        self.internals = dict([])
        self.loops = dict([])
        
    def __str__(self) :
        #return ""
        return ("------------------------\nnode2com : " + str(self.node2com) + "\n degrees : "
            + str(self.degrees) + "\n gdegrees : "
            + str(self.gdegrees)+ "\n internals : " + str(self.internals)
            + "\n total_weight : " + str(self.total_weight) + "\n loops:"+str(self.loops)+"\n-----------------------")
    
    def copy(self) :
        """Perform a deep copy of status"""
        new_status = Status()
        new_status.node2com = self.node2com.copy()
        new_status.internals = self.internals.copy()
        new_status.degrees = self.degrees.copy()
        new_status.gdegrees = self.gdegrees.copy()
        new_status.total_weight = self.total_weight
        
        
    def initAttribStatus(self, graph, authorIndex, tfIdfTab, part_init) :
        """Initialize the status of an attributes list with every node in one community"""
        count = 0
        self.node2com = dict([])
        self.total_weight = 0
        self.degrees = dict([])
        self.gdegrees = dict([])
        self.internals = dict([])
        
        #multidim remplacer ca par la somme des differentes variances selon les attributs
        #self.total_weight = (0.0  -   np.var(theColumn)   )            #graph.size(weight = 'weight')
        
        _log("Calculating total inertia")
        inertieTot = np.sum(np.var(tfIdfTab, axis=0)   )
        _log("Done:", inertieTot)
        
        self.total_weight = (0.0  - inertieTot )  #inertieTot #
        #self.total_weight = (0.0  -  len(tfIdfTab)* np.sum(np.var(tfIdfTab, axis=0)   ))
        
        if part_init == None :
            # on calcule le centre de gravite
            meanVector = tfIdfTab.mean(axis=0)
            N = len(tfIdfTab)
            
            phiHuyghensSum = 0.0
            
#            for node in graph.nodes() :
#                print node
#            raw_input()
            
            for node in sorted(graph.nodes()) :
                self.node2com[node] = count
                #dega = phi(node, authorIndex, tfIdfTab)   #float(graph.degree(node, weight = 'weight'))
                deg = phiHuyghens(meanVector,inertieTot, N, node, authorIndex, tfIdfTab)
                #print dega, deg
                #assert(abs(dega - deg)<.001)
                
                _log(node,deg)
                #if deg < 0 :
                #    raise ValueError("Bad graph type, use positive weights")
                self.degrees[count] = deg
                self.gdegrees[node] = deg
                self.loops[node] = 0 #float(graph.get_edge_data(node, node, {"weight":0}).get("weight", 1))
                self.internals[count] = self.loops[node]
                count = count + 1
                phiHuyghensSum = phiHuyghensSum + deg
            _log(phiHuyghensSum, self.total_weight)
            #exit()
        else :
            _log("not implemented")
            exit()
            # for node in graph.nodes() :
                # com = part[node]
                # self.node2com[node] = com
                # deg = float(graph.degree(node, weigh = 'weight'))
                
                # self.degrees[com] = self.degrees.get(com, 0) + deg
                # self.gdegrees[node] = deg
                # inc = 0.
                # for neighbor, datas in graph[node].iteritems() :
                    # weight = datas.get("weight", 1)
                    # if weight <= 0 :
                        # raise ValueError("Bad graph type, use positive weights")
                    # if part[neighbor] == com :
                        # if neighbor == node :
                            # inc += float(weight)
                        # else :
                            # inc += float(weight) / 2.
                # self.internals[com] = self.internals.get(com, 0) + inc
        
        return self.total_weight * 2
    
    
    
    def inducedAttribStatusTab(self, node2com, tfIdfTab, bijection):
        _log(self)
        retrobijection = {}
        for k,v in list(bijection.items()):
            retrobijection[v] = k
        
        count = 0
        self.node2com = dict([])
        
        oldDegrees = self.degrees
        oldGDegrees = self.gdegrees
        oldInternals = self.internals
        oldLoops = self.loops
                
        self.degrees = dict([])
        self.gdegrees = dict([])
        self.internals = dict([])
        self.node2com = dict([])
        self.loops = dict([])
        
        #if part_init == None :
        for node in retrobijection:
            self.node2com[node] = node
            
            deg = oldDegrees[retrobijection[node]]
            self.degrees[node] = deg
            self.gdegrees[node] = deg
            
            self.loops[node] = oldInternals[retrobijection[node]] #+ oldLoops[node]
            self.internals[node] = self.loops[node] #oldInternals[retrobijection[node]]
        #raw_input("induced")
        return
        
        #for node in retro.keys() :
        #    self.node2com[node] = node
        #    deg = 0
        #    for oldNode in retro[node]:
        #        # pour chaque sommet de la classe representee par le sommet "node"
        #        deg = deg + oldDegrees[oldNode] #+ phi(node, authorIndex, tfIdfTab, numAttr)
        #    self.degrees[node]=deg
        #    self.gdegrees[node]=deg
    
    def init(self, graph, part = None) :
        """Initialize the status of a graph with every node in one community"""
        count = 0
        self.node2com = dict([])
        self.total_weight = 0
        self.degrees = dict([])
        self.gdegrees = dict([])
        self.internals = dict([])
        self.total_weight = graph.size(weight = 'weight')
        if part == None :
#           raw_input()
            for node in sorted(graph.nodes()) :
                self.node2com[node] = count
                deg = float(graph.degree(node, weight = 'weight'))
                if deg < 0 :
                    raise ValueError("Bad graph type, use positive weights")
                self.degrees[count] = deg
                self.gdegrees[node] = deg
                self.loops[node] = float(graph.get_edge_data(node, node,
                                                 {"weight":0}).get("weight", 1))
                self.internals[count] = self.loops[node]
                count = count + 1
        else :
            for node in graph.nodes() :
                com = part[node]
                self.node2com[node] = com
                deg = float(graph.degree(node, weight = 'weight'))
                self.degrees[com] = self.degrees.get(com, 0) + deg
                self.gdegrees[node] = deg
                inc = 0.
                for neighbor, datas in list(graph[node].items()) :
                    weight = datas.get("weight", 1)
                    if weight <= 0 :
                        raise ValueError("Bad graph type, use positive weights")
                    if part[neighbor] == com :
                        if neighbor == node :
                            inc += float(weight)
                        else :
                            inc += float(weight) / 2.
                self.internals[com] = self.internals.get(com, 0) + inc

def getLastNode2Com(statusTab):
    lastNode2com = {}
    _log("getLastNode2Com")
    _log(len(statusTab))
    _plog(statusTab[0].node2com)
    
    
    for node in list(statusTab[0].node2com.keys()):
        communauteDansStatut = statusTab[0].node2com[node]
        for i in range(2, len(statusTab)):
            _plog(statusTab[i].node2com)
            communauteDansStatut = statusTab[i].node2com[communauteDansStatut]
        lastNode2com[node] = communauteDansStatut
    return lastNode2com

class _LevelAttributes:
    """Attribute side of __neighcom for one level, vectorised.

    The attribute weight between `node` and a candidate community is the sum of
    the Gini terms between `node` and every other node of that community. It used
    to be computed by looping over all the nodes of the graph for every node
    visited (O(n^2) Python operations per pass); here it is one numpy row plus a
    bincount over an array of community numbers kept in sync with the moves.
    Summation order is the same as the original loop (graph.nodes() order), so the
    results are bit-for-bit identical.
    """

    def __init__(self, graph, statusTab, authorIndex, tfIdfTab, giniMatrix):
        self.active = len(statusTab) > 1
        if not self.active:
            return
        self.nodes = list(graph.nodes())
        self.pos = {v: i for i, v in enumerate(self.nodes)}
        self.coms = np.array([statusTab[1].node2com[v] for v in self.nodes], dtype=np.int64)
        if giniMatrix is None:
            # Level 0: Gini terms straight from the attribute vectors.
            tab = np.asarray(tfIdfTab, dtype=float)
            self.tab = tab
            self.authorIndex = authorIndex
            self.ordered = tab[[authorIndex[v] for v in self.nodes]]
            self.n2 = len(tfIdfTab) ** 2
            self.gini = None
        else:
            # Upper levels: Gini terms aggregated per community (see inducedGiniMatrix).
            self.gini = np.asarray(giniMatrix)
            self.columns = np.array(self.nodes)

    def row(self, node):
        """Gini term between node and every node of the level, in graph order."""
        if self.gini is None:
            u = self.tab[self.authorIndex[node]]
            return 0.0 - ((self.ordered - u) ** 2).sum(axis=1) / self.n2
        return self.gini[node, self.columns]

    def sums(self, node):
        """Per-community sum of the Gini terms between node and the other nodes."""
        w = np.array(self.row(node), dtype=float)
        w[self.pos[node]] = 0.0  # the node itself is excluded
        return np.bincount(self.coms, weights=w)

    def moved(self, node, com):
        if self.active:
            self.coms[self.pos[node]] = com


def __neighcom(node, graph, statusTab, level) :
    """
    Compute the communities in the neighborood of node in the graph given
    with the decomposition node2com.

    Returns {community: array}, where index 0 is the link weight between node and
    the community and index i>0 the attribute (Gini) weight for statusTab[i].
    Candidates are the neighbouring communities plus the node's own.
    """
    weights = {}
    node2com = statusTab[0].node2com

    for neighbor, datas in graph[node].items() :
        if neighbor != node :
            neighborcom = node2com[neighbor]
            if neighborcom not in weights:
                weights[neighborcom] = np.zeros([len(statusTab)])
            weights[neighborcom][0] = weights[neighborcom][0] + datas.get("weight", 1)

    if node2com[node] not in weights :
        weights[node2com[node]] = np.zeros([len(statusTab)])

    for i in range(1, len(statusTab)):
        sums = level.sums(node)
        for com in weights:
            weights[com][i] = sums[com] if com < len(sums) else 0.0

    for com in weights:
        assert(weights[com][0] >= 0)
    return weights


def tester(status):
    # Consistency check, O(n) per call and called on every move: debug only.
    if not DEBUG:
        return
    if (-1 not in list(status.node2com.values())):
        if len(set(status.node2com.values())) == 1 :
            #somme des internals == total_weight
            laSomme=0
            for k,v in list(status.internals.items()):
                laSomme =laSomme + v
            assert(status.total_weight == laSomme )
    #if len(status.node2com) == 1:
    #    assert(status.loops[0] <-2000 )
    # for k,v in status.internals.items():
        # if status.total_weight<0.0000001:
            # assert(v<=0.0000001)
        # else:
            # assert(v>=-0.0000001)
    # for k,v in status.degrees.items():
        # if status.total_weight<0.0000001:
            # if v>0:
				# assert(v<=0.0000001)
        # else:
            # assert(v>=-0.0000001)
    # for k,v in status.gdegrees.items():
        # if status.total_weight<0.0000001:
            # assert(v<=0.0000001)
        # else:
            # assert(v>=-0.0000001)
    #try:
#    theSumDegrees = 0.0         
#    for k,v in status.degrees.items():
#        theSumDegrees=theSumDegrees+v
#    print theSumDegrees, 2.0*status.total_weight,"__"
#    assert(abs(theSumDegrees - 2.0*status.total_weight) < 0.0000000001)
#    theSumGDegrees=0.0
#    for k,v in status.gdegrees.items():
#        theSumGDegrees=theSumGDegrees+v
#    print theSumGDegrees, 2.0*status.total_weight
#    assert(abs(theSumGDegrees - 2.0*status.total_weight) < 0.0000000001)
    #except:
        #raw_input("fail")
    #    pass
    #raw_input("test")
    
def __remove(node, com, weight, status) :
    tester(status)
    
    #if (com == 14) or(com == 15) or (com == 19717) :
    #    raw_input("15!")
            
    #with open("addRem.txt", "a") as myfile:
    #        myfile.write("REMOVE"+"\n"+"node, com, weight\n"+str( node)+","+str( com)+","+str( weight)+"\navant"+str(status.degrees[com])+"\n")
    
    """ Remove node from community com and modify status"""
    if status.total_weight < 0:
        assert(status.internals[com] <= 0.0000001)
    #print "__remove"
    #print status
    #print "node, com, weight", node, com, weight
    #print "gdegrees.get(node)", status.gdegrees.get(node, 0.)
    #print "avant",status.degrees[com]
    assert(abs(status.gdegrees.get(node, 0.)) <= abs(status.degrees.get(com, 0.))+0.00001 )
    
    status.degrees[com] = ( status.degrees.get(com, 0.)
                                    - status.gdegrees.get(node, 0.) )
    #print status.degrees[com]
    #print "apres",status.degrees[com]
    
    
    
    
    
    #if (com == 14) or(com == 15) or (com == 19717) :
        #raw_input("15!")
            
        #with open("addRem.txt", "a") as myfile:
        #    myfile.write("apres"+str(status.degrees[com]))
    
    
    
    
    
    #if status.total_weight < 0: 
    #    assert(status.degrees[com]<=0.000001)
    status.internals[com] = float( status.internals.get(com, 0.) -
                weight - status.loops.get(node, 0.) )
    #print status
    if status.total_weight < 0:
        
        #print status.internals[com]
        assert(status.internals[com]<=0.0001)
    status.node2com[node] = -1
    
    if status.total_weight > 0:
        assert(status.internals[com] >= 0.0)
    #raw_input("__remove")
    tester(status)
    
def __insert(node, com, weight, status) :
    tester(status)
    
    
    #if (com == 14) or(com == 15) or (com == 19717) :
        #raw_input("15!")
            
    #with open("addRem.txt", "a") as myfile:
    #        myfile.write("INSERT"+"\n"+"node, com, weight\n"+str( node)+","+str( com)+","+str( weight)+"\navant"+str(status.degrees[com])+"\n")
    
    """ Insert node into community and modify status"""
    status.node2com[node] = com
    status.degrees[com] = ( status.degrees.get(com, 0.) +
                                status.gdegrees.get(node, 0.) )
    
    
    #if (com == 14) or(com == 15) or (com == 19717) :
    #    raw_input("15!")
            
    #    with open("addRem.txt", "a") as myfile:
    #        myfile.write("apres"+str(status.degrees[com]))
    
    
    
    #float( status.internals.get(com, 0.)    + weight                     + status.loops.get(node, 0.) )
    status.internals[com] = float( status.internals.get(com, 0.)
                                            + weight
                                            + status.loops.get(node, 0.) )
    #if weight != 0:
    #    if status.internals.get(com, 0.) != 0 :
    #        if status.total_weight < 0:
    #            raw_input("nnnn") 
    #print status
    tester(status)
    if status.total_weight < 0:
        assert(status.internals[com] <= 0.00000001)
    #raw_input("insertFin")
    
def __modularity(status) :
    """
    Compute the modularity of the partition of the graph fastly using status precomputed
    """
    #print "partition------------------------------------------------------"
    #print status.node2com
    
    #print status
    
    
    links = float(status.total_weight)
    assert(links != 0)
    #links = abs(links)
    result = 0.
    #print "set",status.node2com.values()
    #print "links", links
    #try:
    
    for community in set(status.node2com.values()) :
        in_degree = status.internals.get(community, 0.)
        degree = status.degrees.get(community, 0.)
        
        if float(status.total_weight) < 0: # si c'est la mod des attributs
            if links != 0 :
                result = result - (abs(in_degree) / links + ((abs(degree) / (2.*links))**2))
                #print community, (abs(in_degree) / abs(links) + ((abs(degree) / (2.*links))**2))
                #print "appen",result
            else:
                _log("!!!!! modattr links == 0")
                exit()
        else:
            if links != 0 :
                result = result + in_degree / links - ((degree / (2.*links))**2)
                #print in_degree, links, degree, links
                #print community,  in_degree / links - ((degree / (2.*links))**2)
                #print "appen",result
            else:
                _log("!!!!! mod newman links == 0")
                exit()
        
    #print "result", result
    assert(result >=-1)
    assert(result<=1)
    
    #except:
    #        print(str(status)) 
    #        exit()
    
    tester(status)
    #print links
    #raw_input("mod")
    if links <0:
        return 0.0-result
    return result


def __main() :
    #grap = nx.complete_graph(72)
#    grap = nx.Graph() #complete_graph(5)
    grap = nx.Graph()
    grap.add_node("a")
    grap.add_node("b")
    grap.add_node("c")
    grap.add_node("d")
    grap.add_node("e")
    grap.add_edge("a","b")
    grap.add_edge("b","c")#
    grap.add_edge("c","d")
    grap.add_edge("d","e")
    grap.add_edge("a","e")
    grap.add_edge("b","e")
    grap.add_edge("c","e")
    grap.add_edge("b","d")
    grap.add_edge("a","c")
    grap.add_edge("a","d")
    # #grap.add_edges_from([(0,1),(1,2),(0,2), (0,3), (3,4),(4,5),(3,5)])
    
    
    #,  authorIndex, tfIdfTab, partition = None) :
    
    tfIdfTab=np.zeros([5,1])
    #tfIdfTab=np.zeros([5,5])
    #tfIdfTab=np.zeros([7,1])
    
    
    assert(len(grap.nodes())==len(tfIdfTab))
    
    # tfIdfTab[0]=[0,1]
    # tfIdfTab[1]=[0,1]
    # tfIdfTab[2]=[0,6]
    # tfIdfTab[3]=[0,6]
    # tfIdfTab[4]=[0,6]
    # tfIdfTab[5]=[0,6]
    # tfIdfTab[6]=[0,10]
    # tfIdfTab[7]=[0,10]
    # tfIdfTab[8]=[0,11]
    # tfIdfTab[9]=[0,10]
    
#        
#    tfIdfTab[0]=[101.647247]
#    tfIdfTab[1]=[107.1809119]
#    tfIdfTab[2]=[109.745563]
#    tfIdfTab[3]=[12.23405351]
#    tfIdfTab[4]=[85.01909254]
#    tfIdfTab[5]=[106.2525157]
#    tfIdfTab[6]=[97.49292347]
#    tfIdfTab[7]=[93.51574319]
#    tfIdfTab[8]=[107.2375097]
#    tfIdfTab[9]=[94.25478516]
#    tfIdfTab[10]=[96.87303621]
#    tfIdfTab[11]=[116.7292714]
#    tfIdfTab[12]=[103.9996223]
#    tfIdfTab[13]=[92.86161787]
#    tfIdfTab[14]=[115.7665695]
#    tfIdfTab[15]=[118.9864704]
#    tfIdfTab[16]=[98.8368793]
#    tfIdfTab[17]=[92.48387642]
#    tfIdfTab[18]=[100.6232866]
#    tfIdfTab[19]=[106.0231453]
#    tfIdfTab[20]=[94.92393596]
#    tfIdfTab[21]=[82.38458892]
#    tfIdfTab[22]=[109.4476562]
#    tfIdfTab[23]=[115.900378]
#    tfIdfTab[24]=[63.76854341]
#    tfIdfTab[25]=[60.76523955]
#    tfIdfTab[26]=[71.33122127]
#    tfIdfTab[27]=[57.4883526]
#    tfIdfTab[28]=[61.51801141]
#    tfIdfTab[29]=[62.21073007]
#    tfIdfTab[30]=[58.55683609]
#    tfIdfTab[31]=[60.54056717]
#    tfIdfTab[32]=[55.10597749]
#    tfIdfTab[33]=[53.8035026]
#    tfIdfTab[34]=[59.29754659]
#    tfIdfTab[35]=[51.16480632]
#    tfIdfTab[36]=[54.59684951]
#    tfIdfTab[37]=[64.93813551]
#    tfIdfTab[38]=[71.38155945]
#    tfIdfTab[39]=[61.36581877]
#    tfIdfTab[40]=[70.18806501]
#    tfIdfTab[41]=[63.44547923]
#    tfIdfTab[42]=[60.50008983]
#    tfIdfTab[43]=[49.97624331]
#    tfIdfTab[44]=[62.75968891]
#    tfIdfTab[45]=[56.23259887]
#    tfIdfTab[46]=[66.621019]
#    tfIdfTab[47]=[52.18636655]
#    tfIdfTab[48]=[34.18819222]
#    tfIdfTab[49]=[20.42456599]
#    tfIdfTab[50]=[-2.150739852]
#    tfIdfTab[51]=[26.77640047]
#    tfIdfTab[52]=[11.83439447]
#    tfIdfTab[53]=[22.28557041]
#    tfIdfTab[54]=[8.175053543]
#    tfIdfTab[55]=[15.49647171]
#    tfIdfTab[56]=[23.96838704]
#    tfIdfTab[57]=[11.27773417]
#    tfIdfTab[58]=[14.41925547]
#    tfIdfTab[59]=[9.374061383]
#    tfIdfTab[60]=[11.84515356]
#    tfIdfTab[61]=[20.57326799]
#    tfIdfTab[62]=[30.10489934]
#    tfIdfTab[63]=[33.07045486]
#    tfIdfTab[64]=[12.17062502]
#    tfIdfTab[65]=[27.12908788]
#    tfIdfTab[66]=[26.48345314]
#    tfIdfTab[67]=[2.440194447]
#    tfIdfTab[68]=[22.4806312]
#    tfIdfTab[69]=[17.83434561]
#    tfIdfTab[70]=[16.98825123]
#    tfIdfTab[71]=[86.57155326]
# 
#    
    
    
    
    
    
    
    
    
    
    
    
    tfIdfTab[0]=[2]
    tfIdfTab[1]=[3]
    tfIdfTab[2]=[7]
    tfIdfTab[3]=[8]
    tfIdfTab[4]=[9]
    
    
    # tfIdfTab[0]=[1,1,0,0,0]
    # tfIdfTab[1]=[1,1,0,0,0]
    # tfIdfTab[2]=[1,1,0,0,0]
    # tfIdfTab[3]=[0,0,1,1,1]
    # tfIdfTab[4]=[0,0,1,1,1]
    
    # tfIdfTab[0]=[1,0,0,0,0]
    # tfIdfTab[1]=[0,1,0,0,0]
    # tfIdfTab[2]=[0,0,1,0.2,0]
    # tfIdfTab[3]=[0,0,0,1.,0]
    # tfIdfTab[4]=[0,0,0,0,1]
    
    # tfIdfTab[0]=[1]
    # tfIdfTab[1]=[2]
    # tfIdfTab[2]=[3]
    # tfIdfTab[3]=[7]
    # tfIdfTab[4]=[8]
    # tfIdfTab[5]=[9]
    # tfIdfTab[6]=[10]
    
    
    
    # for i in grap:
        # for j in grap:
            # if i != j:
                # print i,j,abs((tfIdfTab[i,0]-tfIdfTab[j,0])**2)/(7**2)
                # pprint( grap.edge[i])
                # #print grap.edge[0][0]
                
                
                # #grap.edge[i][j]['weight'] = 0
                # grap.edge[i][j]['weight'] = abs((tfIdfTab[i,0]-tfIdfTab[j,0])**2)/(7**2)
        
    
    #exit()
    
    #    tfIdfTab[0]=[0,10]
    #    tfIdfTab[1]=[0,11]
    #    tfIdfTab[2]=[0,12]
    #    tfIdfTab[3]=[0,11]
    #    tfIdfTab[4]=[0,10]
    #    tfIdfTab[5]=[3,41]
    #    tfIdfTab[6]=[3,41]
    #    tfIdfTab[7]=[3,42]
    #    tfIdfTab[8]=[0,41]
    #    tfIdfTab[9]=[0,41]
    #    tfIdfTab[10]=[0,72]
    #    tfIdfTab[11]=[0,71]
    #    tfIdfTab[12]=[0,70]
    #    tfIdfTab[13]=[0,71]
    #    tfIdfTab[14]=[0,70]
    #    tfIdfTab[15]=[3,10]
    #    tfIdfTab[16]=[3,11]
    #    tfIdfTab[17]=[3,12]
    #    tfIdfTab[18]=[3,11]
    #    tfIdfTab[19]=[3,10]
    #    tfIdfTab[20]=[3,41]
    #    tfIdfTab[21]=[3,41]
    #    tfIdfTab[22]=[3,42]
    #    tfIdfTab[23]=[0,41]
    #    tfIdfTab[24]=[100,41]
    #    tfIdfTab[25]=[100,72]
    #    tfIdfTab[26]=[0,71]
    #    tfIdfTab[27]=[0,70]
    #    tfIdfTab[28]=[0,71]
    #    tfIdfTab[29]=[0,70]
    
    
    
    
    
    
    authorIndex={}
    authorIndex["a"]=0
    authorIndex["b"]=1
    authorIndex["c"]=2
    authorIndex["d"]=3
    authorIndex["e"]=4
    
    #for i in range(len(tfIdfTab)):
    #    authorIndex[i]=i
    
    
    partition = best_partition(grap,  authorIndex, tfIdfTab) 
    print >> sys.stderr, str(modularity(partition, grap))
    for elem, part in list(partition.items()) :
        print(str(elem) + " " + str(part) + " " + str(tfIdfTab[authorIndex[elem]]))
    
    exit()
    """Main function to mimic C++ version behavior"""
    try :
        filename = sys.argv[1]
        graphfile = __load_binary(filename)
        partition = best_partition(graphfile)
        print >> sys.stderr, str(modularity(partition, graphfile))
        for elem, part in list(partition.items()) :
            print(str(elem) + " " + str(part))
    except (IndexError, IOError):
        print("Usage : ./community filename")
        print("find the communities in graph filename and display the dendogram")
        print("Parameters:")
        print("filename is a binary file as generated by the ")
        print("convert utility distributed with the C implementation")



if __name__ == "__main__" :
    __main()

