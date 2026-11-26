import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { Graph } from './shared/graph';

export interface GeneratorParam {
  name: string;
  value: unknown;
}

export interface Generator {
  name: string;
  help: string;
  params: GeneratorParam[];
}

/** Entry of the saved-graph list. */
export interface StoredGraph {
  name: string;
  keyUrl: string;
}

export interface SaveResult {
  message: string;
  name: string;
  keyUrl: string;
}

const endpoint = '/api/v1/';

@Injectable({ providedIn: 'root' })
export class RestService {
  private readonly http = inject(HttpClient);

  getGraphs(): Observable<StoredGraph[]> {
    return this.http.get<StoredGraph[]>(endpoint + 'restgraph');
  }

  getGraphsInLibrary(): Observable<Generator[]> {
    return this.http.get<Generator[]>(endpoint + 'libraryGraph');
  }

  /**
   * Graph `key` (stored graph or generator name).
   * `params`: JSON string of generator arguments; `method`: clustering method.
   */
  getGraph(key: string, params?: string, method?: string): Observable<Graph> {
    let url = endpoint + 'graph?graph_key=' + encodeURIComponent(key);
    if (method) {
      url += '&method=' + encodeURIComponent(method);
    }
    if (params) {
      url += '&params=' + encodeURIComponent(params);
    }
    return this.http.get<Graph>(url);
  }

  /** Generator description and example parameters; errors (404) if `name` is not a generator. */
  getGenerator(name: string): Observable<Generator> {
    return this.http.get<Generator>(endpoint + 'libraryGraph/' + encodeURIComponent(name));
  }

  /** Save a graph under `name`. With body.key set to a stored graph, it is renamed/updated in place. */
  putGraph(name: string, body: unknown): Observable<SaveResult> {
    return this.http.post<SaveResult>(endpoint + 'restgraph/' + encodeURIComponent(name), body);
  }

  deleteGraph(key: string): Observable<unknown> {
    return this.http.delete(endpoint + 'restgraph/' + encodeURIComponent(key));
  }
}
