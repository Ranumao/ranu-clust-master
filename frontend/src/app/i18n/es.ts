export const ES = {
  nav: {
    list: 'Lista de grafos',
    view: 'Ver grafo',
    about: 'Acerca de',
    language: 'Idioma'
  },
  common: {
    list: 'Lista',
    errorStatus: 'Error {{status}}'
  },
  view: {
    editGraph: 'Editar grafo',
    paramsOf: 'Parámetros de {{name}}',
    help: 'ayuda',
    hideHelp: 'ocultar ayuda',
    generate: 'Generar',
    exampleValues: 'Valores de ejemplo',
    hint: 'Listas y matrices: <i class="fas fa-plus"></i> para añadir, <i class="fas fa-times"></i> para quitar, '
      + 'o pasar a JSON. Con un <code>seed</code> fijo, Louvain se aplica al mismo grafo; '
      + 'vacío = un grafo distinto cada vez.',
    recenter: 'Recentrar',
    gestures: 'Rueda: zoom · arrastrar el fondo: desplazar la vista · arrastrar un nodo: moverlo',
    communities: '{{method}}: {{count}} comunidades',
    attributesUsed: '{{text}} (atributos: {{attributes}})',
    defaultGraph: 'Predeterminado',
    modifyGraph: 'Modificar (página antigua)',
    onlyAttributes: 'Clustering solo por atributos'
  },
  arrayEditor: {
    addItem: 'Añadir un elemento',
    removeItem: 'Quitar el elemento',
    addRow: 'Fila',
    removeRow: 'Eliminar la fila',
    addColumn: 'Columna',
    removeColumn: 'Eliminar la columna',
    addBlock: 'Fila + columna',
    removeBlock: 'Eliminar esta fila y esta columna',
    jsonMode: 'Editar en JSON',
    tableMode: 'Editar como tabla',
    invalidJson: 'JSON no válido: se conserva el último valor válido.'
  },
  list: {
    title: 'Lista de grafos',
    addTestGraph: 'Añadir grafo de prueba',
    search: 'Buscar…',
    saved: 'Grafos guardados',
    library: 'Biblioteca',
    delete: 'Eliminar',
    confirmDelete: '¿Eliminar este grafo?'
  },
  edit: {
    edition: 'Edición',
    generalities: 'General',
    graphName: 'Nombre del grafo',
    linksWeights: 'Enlaces / pesos',
    attributes: 'Atributos',
    nodes: 'Nodos',
    save: 'Guardar grafo',
    saved: '{{name}} guardado',
    nameRequired: 'Ponle un nombre al grafo',
    saveFailed: 'No se pudo guardar {{name}}',
    colSource: 'Origen',
    colTarget: 'Destino',
    colValue: 'Valor',
    colLabel: 'Etiqueta',
    colName: 'Nombre'
  },
  about: {
    madeBy: 'Hecho por',
    using: 'con',
    linkedin: 'Perfil de LinkedIn (se abre en una pestaña nueva)',
    github: 'Código fuente en GitHub',
    githubTitle: 'Repositorio de GitHub (se abre en una pestaña nueva)',
    backend: 'Backend (Python 3.10)',
    frontend: 'Frontend',
    louvain: 'Louvain (community.py) y Louvain 2-mod (louvainPara.py)'
  },
  errors: {
    empty_key: 'Ningún grafo seleccionado.',
    params_not_json: 'Los parámetros deben ser un objeto JSON.',
    graph_not_found: 'Grafo no encontrado: {{key}}',
    unknown_method: 'Método desconocido: {{method}}',
    no_edges: '{{method}} imposible: el grafo no tiene enlaces.',
    constant_attributes: '{{method}} imposible: los atributos ({{attributes}}) son idénticos en todos los nodos.',
    clustering_failed: '{{method}} ha fallado: {{detail}}',
    not_a_generator: '{{name}} no es un generador disponible.',
    unknown_param: 'Parámetro desconocido: {{param}}',
    value_too_large: '{{param}}: valor demasiado grande (máx. {{max}}).',
    list_too_long: '{{param}}: lista demasiado larga (máx. {{max}}).',
    unsupported_type: '{{param}}: tipo de valor no admitido.',
    generator_failed: '{{name}}{{args}}: {{detail}}',
    not_a_graph: '{{name}} no devuelve un grafo.',
    graph_too_large: 'Grafo demasiado grande ({{nodes}} nodos, {{edges}} enlaces; máx. {{maxNodes}} nodos, {{maxEdges}} enlaces).'
  }
};
