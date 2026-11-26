import { Routes } from '@angular/router';

import { GraphView } from './graph-view/graph-view';

// The graph view is the landing page; the other pages are loaded on demand
// (the editor alone pulls in AG Grid).
export const routes: Routes = [
  { path: '', component: GraphView },
  { path: 'viewGraph/:graphKey', component: GraphView },
  { path: 'listGraphs', loadComponent: () => import('./list-graphs/list-graphs').then(m => m.ListGraphs) },
  { path: 'editGraph/:graphKey', loadComponent: () => import('./edit-graph/edit-graph').then(m => m.EditGraph) },
  { path: 'about', loadComponent: () => import('./about/about').then(m => m.About) }
];
