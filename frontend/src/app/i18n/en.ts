// Reference language: every key must exist here. Other languages fall back to English.
export const EN = {
  nav: {
    list: 'List graphs',
    view: 'View graph',
    about: 'About',
    language: 'Language'
  },
  common: {
    list: 'List',
    errorStatus: 'Error {{status}}'
  },
  view: {
    editGraph: 'Edit graph',
    paramsOf: 'Parameters of {{name}}',
    help: 'help',
    hideHelp: 'hide help',
    generate: 'Generate',
    exampleValues: 'Example values',
    hint: 'Lists and matrices: <i class="fas fa-plus"></i> to add, <i class="fas fa-times"></i> to remove, '
      + 'or switch to JSON. With a fixed <code>seed</code>, Louvain applies to the same graph; '
      + 'empty = a different graph each time.',
    recenter: 'Recenter',
    gestures: 'Wheel: zoom · drag the background: pan · drag a node: move it',
    communities: '{{method}}: {{count}} communities',
    attributesUsed: '{{text}} (attributes: {{attributes}})',
    defaultGraph: 'Default',
    modifyGraph: 'Modify graph',
    onlyAttributes: 'Only attributes clustering'
  },
  arrayEditor: {
    addItem: 'Add an item',
    removeItem: 'Remove the item',
    addRow: 'Row',
    removeRow: 'Remove the row',
    addColumn: 'Column',
    removeColumn: 'Remove the column',
    addBlock: 'Row + column',
    removeBlock: 'Remove this row and column',
    jsonMode: 'Edit as JSON',
    tableMode: 'Edit as a table',
    invalidJson: 'Invalid JSON: the last valid value is kept.'
  },
  list: {
    title: 'Graph list',
    addTestGraph: 'Add test graph',
    search: 'Search…',
    saved: 'Saved graphs',
    library: 'Library',
    delete: 'Delete',
    confirmDelete: 'Delete this graph?'
  },
  edit: {
    edition: 'Edition',
    generalities: 'General',
    graphName: 'Graph name',
    linksWeights: 'Links / weights',
    attributes: 'Attributes',
    nodes: 'Nodes',
    save: 'Save graph',
    saved: '{{name}} saved',
    nameRequired: 'Give the graph a name',
    saveFailed: 'Could not save {{name}}',
    colSource: 'Source',
    colTarget: 'Target',
    colValue: 'Value',
    colLabel: 'Label',
    colName: 'Name'
  },
  about: {
    madeBy: 'Made by',
    using: 'using',
    linkedin: 'LinkedIn profile (opens in a new tab)',
    github: 'Source code on GitHub',
    githubTitle: 'GitHub repository (opens in a new tab)',
    backend: 'Backend (Python 3.10)',
    frontend: 'Frontend',
    louvain: 'Louvain (community.py) and 2-mod Louvain (louvainPara.py)'
  },
  errors: {
    empty_key: 'No graph selected.',
    params_not_json: 'The parameters must be a JSON object.',
    graph_not_found: 'Graph not found: {{key}}',
    unknown_method: 'Unknown method: {{method}}',
    no_edges: '{{method}} impossible: the graph has no edges.',
    constant_attributes: '{{method}} impossible: the attributes ({{attributes}}) are identical on every node.',
    clustering_failed: '{{method}} failed: {{detail}}',
    not_a_generator: '{{name}} is not an available generator.',
    unknown_param: 'Unknown parameter: {{param}}',
    value_too_large: '{{param}}: value too large (max {{max}}).',
    list_too_long: '{{param}}: list too long (max {{max}}).',
    unsupported_type: '{{param}}: unsupported value type.',
    generator_failed: '{{name}}{{args}}: {{detail}}',
    not_a_graph: '{{name}} does not return a graph.',
    graph_too_large: 'Graph too large ({{nodes}} nodes, {{edges}} edges; max {{maxNodes}} nodes, {{maxEdges}} edges).'
  }
};
