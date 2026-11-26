export const DE = {
  nav: {
    list: 'Graphenliste',
    view: 'Graph anzeigen',
    about: 'Über',
    language: 'Sprache'
  },
  common: {
    list: 'Liste',
    errorStatus: 'Fehler {{status}}'
  },
  view: {
    editGraph: 'Graph bearbeiten',
    paramsOf: 'Parameter von {{name}}',
    help: 'Hilfe',
    hideHelp: 'Hilfe ausblenden',
    generate: 'Erzeugen',
    exampleValues: 'Beispielwerte',
    hint: 'Listen und Matrizen: <i class="fas fa-plus"></i> zum Hinzufügen, <i class="fas fa-times"></i> zum Entfernen, '
      + 'oder als JSON bearbeiten. Mit festem <code>seed</code> wird Louvain auf denselben Graphen angewendet; '
      + 'leer = jedes Mal ein anderer Graph.',
    recenter: 'Zentrieren',
    gestures: 'Mausrad: Zoom · Hintergrund ziehen: Ansicht verschieben · Knoten ziehen: Knoten verschieben',
    communities: '{{method}}: {{count}} Communities',
    attributesUsed: '{{text}} (Attribute: {{attributes}})',
    defaultGraph: 'Standard',
    modifyGraph: 'Bearbeiten (alte Seite)',
    onlyAttributes: 'Clustering nur nach Attributen'
  },
  arrayEditor: {
    addItem: 'Element hinzufügen',
    removeItem: 'Element entfernen',
    addRow: 'Zeile',
    removeRow: 'Zeile löschen',
    addColumn: 'Spalte',
    removeColumn: 'Spalte löschen',
    addBlock: 'Zeile + Spalte',
    removeBlock: 'Diese Zeile und Spalte löschen',
    jsonMode: 'Als JSON bearbeiten',
    tableMode: 'Als Tabelle bearbeiten',
    invalidJson: 'Ungültiges JSON: Der letzte gültige Wert bleibt erhalten.'
  },
  list: {
    title: 'Graphenliste',
    addTestGraph: 'Testgraph hinzufügen',
    search: 'Suchen…',
    saved: 'Gespeicherte Graphen',
    library: 'Bibliothek',
    delete: 'Löschen',
    confirmDelete: 'Diesen Graphen löschen?'
  },
  edit: {
    edition: 'Bearbeitung',
    generalities: 'Allgemein',
    graphName: 'Name des Graphen',
    linksWeights: 'Kanten / Gewichte',
    attributes: 'Attribute',
    nodes: 'Knoten',
    save: 'Graph speichern',
    saved: '{{name}} gespeichert',
    nameRequired: 'Gib dem Graphen einen Namen',
    saveFailed: '{{name}} konnte nicht gespeichert werden',
    colSource: 'Quelle',
    colTarget: 'Ziel',
    colValue: 'Wert',
    colLabel: 'Bezeichnung',
    colName: 'Name'
  },
  about: {
    madeBy: 'Erstellt von',
    using: 'mit',
    linkedin: 'LinkedIn-Profil (öffnet in einem neuen Tab)',
    github: 'Quellcode auf GitHub',
    githubTitle: 'GitHub-Repository (öffnet in einem neuen Tab)',
    backend: 'Backend (Python 3.10)',
    frontend: 'Frontend',
    louvain: 'Louvain (community.py) und 2-mod-Louvain (louvainPara.py)'
  },
  errors: {
    empty_key: 'Kein Graph ausgewählt.',
    params_not_json: 'Die Parameter müssen ein JSON-Objekt sein.',
    graph_not_found: 'Graph nicht gefunden: {{key}}',
    unknown_method: 'Unbekannte Methode: {{method}}',
    no_edges: '{{method}} nicht möglich: Der Graph hat keine Kanten.',
    constant_attributes: '{{method}} nicht möglich: Die Attribute ({{attributes}}) sind bei allen Knoten gleich.',
    clustering_failed: '{{method}} fehlgeschlagen: {{detail}}',
    not_a_generator: '{{name}} ist kein verfügbarer Generator.',
    unknown_param: 'Unbekannter Parameter: {{param}}',
    value_too_large: '{{param}}: Wert zu groß (max. {{max}}).',
    list_too_long: '{{param}}: Liste zu lang (max. {{max}}).',
    unsupported_type: '{{param}}: Werttyp wird nicht unterstützt.',
    generator_failed: '{{name}}{{args}}: {{detail}}',
    not_a_graph: '{{name}} liefert keinen Graphen.',
    graph_too_large: 'Graph zu groß ({{nodes}} Knoten, {{edges}} Kanten; max. {{maxNodes}} Knoten, {{maxEdges}} Kanten).'
  }
};
