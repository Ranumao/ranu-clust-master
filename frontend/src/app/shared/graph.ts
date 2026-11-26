/** Graph as returned by GET /api/v1/graph (D3 node-link format). */
export interface GraphNode {
  name: string;
  label: unknown;
  group: number;
  /** Scalar node attributes (e.g. age, revenu), used by 2-mod Louvain. */
  attributes?: Record<string, number | string>;
  // set by the d3 force simulation
  x?: number;
  y?: number;
  fx?: number | null;
  fy?: number | null;
}

export interface GraphLink {
  source: number | GraphNode;
  target: number | GraphNode;
  value: number;
}

export interface Clustering {
  method: string;
  communities: number;
  attributes: string | null;
}

export interface Graph {
  name: string;
  nodes: GraphNode[];
  links: GraphLink[];
  clustering?: Clustering;
}
