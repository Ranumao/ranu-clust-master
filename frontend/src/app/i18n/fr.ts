export const FR = {
  nav: {
    list: 'Liste des graphes',
    view: 'Voir le graphe',
    about: 'À propos',
    language: 'Langue'
  },
  common: {
    list: 'Liste',
    errorStatus: 'Erreur {{status}}'
  },
  view: {
    editGraph: 'Modifier le graphe',
    paramsOf: 'Paramètres de {{name}}',
    help: 'aide',
    hideHelp: 'masquer l\'aide',
    generate: 'Générer',
    exampleValues: 'Valeurs d\'exemple',
    hint: 'Listes et matrices : <i class="fas fa-plus"></i> pour ajouter, <i class="fas fa-times"></i> pour retirer, '
      + 'ou passer en JSON. Avec un <code>seed</code> fixe, Louvain s\'applique au même graphe ; '
      + 'vide = graphe différent à chaque fois.',
    recenter: 'Recentrer',
    gestures: 'Molette : zoom · glisser le fond : déplacer la vue · glisser un nœud : le déplacer',
    communities: '{{method}} : {{count}} communautés',
    attributesUsed: '{{text}} (attributs : {{attributes}})',
    defaultGraph: 'Défaut',
    modifyGraph: 'Modifier (ancienne page)',
    onlyAttributes: 'Clustering sur les attributs seuls'
  },
  arrayEditor: {
    addItem: 'Ajouter un élément',
    removeItem: 'Retirer l\'élément',
    addRow: 'Ligne',
    removeRow: 'Supprimer la ligne',
    addColumn: 'Colonne',
    removeColumn: 'Supprimer la colonne',
    addBlock: 'Ligne + colonne',
    removeBlock: 'Supprimer cette ligne et cette colonne',
    jsonMode: 'Éditer en JSON',
    tableMode: 'Éditer en tableau',
    invalidJson: 'JSON invalide : la dernière valeur valide est conservée.'
  },
  list: {
    title: 'Liste des graphes',
    addTestGraph: 'Ajouter un graphe de test',
    search: 'Rechercher…',
    saved: 'Graphes enregistrés',
    library: 'Bibliothèque',
    delete: 'Supprimer',
    confirmDelete: 'Supprimer ce graphe ?'
  },
  edit: {
    edition: 'Édition',
    generalities: 'Général',
    graphName: 'Nom du graphe',
    linksWeights: 'Liens / poids',
    attributes: 'Attributs',
    nodes: 'Nœuds',
    save: 'Enregistrer le graphe',
    saved: '{{name}} enregistré',
    nameRequired: 'Donne un nom au graphe',
    saveFailed: 'Échec de l\'enregistrement de {{name}}',
    colSource: 'Source',
    colTarget: 'Cible',
    colValue: 'Valeur',
    colLabel: 'Libellé',
    colName: 'Nom'
  },
  about: {
    madeBy: 'Réalisé par',
    using: 'avec',
    linkedin: 'Profil LinkedIn (s\'ouvre dans un nouvel onglet)',
    github: 'Code source sur GitHub',
    githubTitle: 'Dépôt GitHub (s\'ouvre dans un nouvel onglet)',
    backend: 'Backend (Python 3.10)',
    frontend: 'Frontend',
    louvain: 'Louvain (community.py) et Louvain 2-mod (louvainPara.py)'
  },
  errors: {
    empty_key: 'Aucun graphe sélectionné.',
    params_not_json: 'Les paramètres doivent être un objet JSON.',
    graph_not_found: 'Graphe introuvable : {{key}}',
    unknown_method: 'Méthode inconnue : {{method}}',
    no_edges: '{{method}} impossible : le graphe n\'a aucun lien.',
    constant_attributes: '{{method}} impossible : les attributs ({{attributes}}) sont identiques sur tous les nœuds.',
    clustering_failed: 'Échec de {{method}} : {{detail}}',
    not_a_generator: '{{name}} n\'est pas un générateur disponible.',
    unknown_param: 'Paramètre inconnu : {{param}}',
    value_too_large: '{{param}} : valeur trop grande (max {{max}}).',
    list_too_long: '{{param}} : liste trop longue (max {{max}}).',
    unsupported_type: '{{param}} : type de valeur non pris en charge.',
    generator_failed: '{{name}}{{args}} : {{detail}}',
    not_a_graph: '{{name}} ne renvoie pas un graphe.',
    graph_too_large: 'Graphe trop grand ({{nodes}} nœuds, {{edges}} liens ; max {{maxNodes}} nœuds, {{maxEdges}} liens).'
  }
};
