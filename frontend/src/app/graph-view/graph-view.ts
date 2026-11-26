import {
  ChangeDetectionStrategy, Component, DestroyRef, ElementRef, afterNextRender, computed, inject, signal, viewChild
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { TranslatePipe, TranslateService } from '@ngx-translate/core';
import { Subscription, combineLatest } from 'rxjs';
import * as d3 from 'd3';

import { LanguageService } from '../i18n/language.service';
import { NotificationService } from '../notifications/notification.service';
import { Generator, GeneratorParam, RestService } from '../rest.service';
import { ArrayEditor } from '../shared/array-editor/array-editor';
import { Graph, GraphLink, GraphNode } from '../shared/graph';

type Svg = d3.Selection<SVGSVGElement, unknown, null, undefined>;
type Group = d3.Selection<SVGGElement, unknown, null, undefined>;

const MIN_WIDTH = 300;
const MIN_HEIGHT = 400;

@Component({
  selector: 'app-graph-view',
  imports: [FormsModule, RouterLink, TranslatePipe, ArrayEditor],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './graph-view.html',
  styleUrl: './graph-view.less',
  host: { '(window:resize)': 'resize()' }
})
export class GraphView {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly rest = inject(RestService);
  private readonly translate = inject(TranslateService);
  private readonly language = inject(LanguageService);
  private readonly notifications = inject(NotificationService);

  private readonly canvas = viewChild.required<ElementRef<HTMLDivElement>>('canvas');

  protected readonly key = signal<string | null>(null);
  /** Generator arguments as a JSON string, kept in the URL (?params=...). */
  protected readonly params = signal('');
  protected readonly graphName = signal('');
  /** Set when `key` is a networkx generator: its description and example parameters. */
  protected readonly generator = signal<Generator | null>(null);
  /** Form values by parameter name (plain object: edited through ngModel). */
  protected paramValues: Record<string, unknown> = {};
  protected readonly showHelp = signal(false);
  protected readonly helpSummary = computed(() =>
    (this.generator()?.help ?? '').trim().split(/\n\s*\n/)[0].replace(/\s+/g, ' '));
  protected readonly editQueryParams = computed(() => (this.params() ? { params: this.params() } : {}));
  /** Parameters edited in the inline form (numbers, text, booleans)... */
  protected readonly scalarParams = computed(() => (this.generator()?.params ?? []).filter(p => !this.isArray(p)));
  /** ...and those edited with the list/matrix editor, each on its own line. */
  protected readonly arrayParams = computed(() => (this.generator()?.params ?? []).filter(p => this.isArray(p)));

  private width = 960;
  private height = 500;
  private svg?: Svg;
  private container?: Group;
  private zoom?: d3.ZoomBehavior<SVGSVGElement, unknown>;
  private simulation?: d3.Simulation<GraphNode, GraphLink>;
  private readonly color = d3.schemeCategory10;
  private loadSub?: Subscription;
  private generatorSub?: Subscription;
  private viewReady = false;
  private pendingGraph?: Graph;

  constructor() {
    combineLatest([this.route.paramMap, this.route.queryParamMap])
      .pipe(takeUntilDestroyed())
      .subscribe(([p, q]) => {
        const key = p.get('graphKey');
        const keyChanged = key !== this.key();
        this.key.set(key);
        this.params.set(q.get('params') ?? '');
        if (keyChanged) {
          this.loadGenerator();
        } else {
          this.fillForm();
        }
        this.load('');
      });

    // Texts above the drawing change length with the language: refit it.
    this.translate.onLangChange.pipe(takeUntilDestroyed()).subscribe(() => setTimeout(() => this.resize()));

    afterNextRender(() => {
      this.viewReady = true;
      if (this.pendingGraph) {
        this.draw(this.pendingGraph);
        this.pendingGraph = undefined;
      }
    });

    inject(DestroyRef).onDestroy(() => {
      this.simulation?.stop();
      this.loadSub?.unsubscribe();
      this.generatorSub?.unsubscribe();
    });
  }

  /** Fetch the graph (optionally clustered with `method`) and draw it. */
  protected load(method: string): void {
    const key = this.key();
    if (!key) {
      return;
    }
    this.loadSub?.unsubscribe();  // only the latest request matters
    this.loadSub = this.rest.getGraph(key, this.params(), method).subscribe({
      next: graph => this.onGraph(graph),
      error: (err: HttpErrorResponse) =>
        this.notifications.notify('error', this.language.errorMessage(err.error, err.status))
    });
  }

  protected louvain(event: Event): void {
    event.preventDefault();
    this.load('louvain');
  }

  protected twoModLouvain(event: Event): void {
    event.preventDefault();
    this.load('2modLouvain');
  }

  private onGraph(graph: Graph): void {
    this.graphName.set(graph.name);
    const c = graph.clustering;
    if (c) {
      let text = this.t('view.communities', { method: c.method, count: c.communities });
      if (c.attributes) {
        text = this.t('view.attributesUsed', { text, attributes: c.attributes });
      }
      this.notifications.notify('success', text);
    }
    if (this.viewReady) {
      this.draw(graph);
    } else {
      this.pendingGraph = graph;
    }
  }

  private t(key: string, params?: Record<string, unknown>): string {
    return this.translate.instant(key, params) as string;
  }

  // ---------------------------------------------------------------- generator form

  private loadGenerator(): void {
    this.generator.set(null);
    this.paramValues = {};
    this.showHelp.set(false);
    this.generatorSub?.unsubscribe();
    const key = this.key();
    if (!key) {
      return;
    }
    this.generatorSub = this.rest.getGenerator(key).subscribe({
      next: g => {
        this.fillForm(g);
        this.generator.set(g);
        setTimeout(() => this.resize());  // the parameter card pushes the drawing down
      },
      error: () => {}  // not a generator: stored graph
    });
  }

  /** Form values: example parameters overridden by the ones in the URL. */
  private fillForm(generator = this.generator()): void {
    if (!generator) {
      return;
    }
    let current: Record<string, unknown> = {};
    try {
      current = this.params() ? JSON.parse(this.params()) : {};
    } catch {
      current = {};
    }
    const values: Record<string, unknown> = {};
    for (const p of generator.params) {
      // Own properties only: a parameter can be called "constructor" (random_shell_graph).
      const v = Object.hasOwn(current, p.name) ? current[p.name] : p.value;
      if (this.isArray(p)) {
        values[p.name] = structuredClone(v);  // edited as a real array by <app-array-editor>
      } else {
        values[p.name] = this.isBoolean(p) || this.isString(p) ? v : (v === null ? '' : JSON.stringify(v));
      }
    }
    this.paramValues = values;
  }

  protected isArray(p: GeneratorParam): boolean {
    return Array.isArray(p.value);
  }

  protected isBoolean(p: GeneratorParam): boolean {
    return typeof p.value === 'boolean';
  }

  protected isString(p: GeneratorParam): boolean {
    return typeof p.value === 'string';
  }

  protected toggleHelp(event: Event): void {
    event.preventDefault();
    this.showHelp.update(v => !v);
    setTimeout(() => this.resize());  // the parameter card height changed
  }

  /** Rebuild the generator with the form values (only differences from the examples go in the URL). */
  protected generate(): void {
    const generator = this.generator();
    if (!generator) {
      return;
    }
    const diff: Record<string, unknown> = {};
    for (const p of generator.params) {
      const raw = this.paramValues[p.name];
      let value: unknown;
      if (this.isArray(p) || this.isBoolean(p) || this.isString(p)) {
        value = raw;
      } else {
        const text = String(raw ?? '').trim();
        if (text === '' || text === 'None' || text === 'null') {
          value = null;
        } else {
          try {
            value = JSON.parse(text);
          } catch {
            value = text;  // the server reports a precise error
          }
        }
      }
      if (JSON.stringify(value) !== JSON.stringify(p.value)) {
        diff[p.name] = value;
      }
    }
    const params = Object.keys(diff).length ? JSON.stringify(diff) : '';
    if (params === this.params()) {
      this.load('');  // same parameters: just redraw without clustering
    } else {
      this.router.navigate([], { relativeTo: this.route, queryParams: params ? { params } : {} });
    }
  }

  protected resetParams(): void {
    if (this.params()) {
      this.router.navigate([], { relativeTo: this.route, queryParams: {} });
    } else {
      this.fillForm();
      this.load('');
    }
  }

  // ---------------------------------------------------------------- drawing

  /**
   * Fit the drawing area to the page: full width, and the height left between
   * its top and the fixed bottom navbar (at least MIN_HEIGHT).
   */
  protected resize(): void {
    const el = this.canvas().nativeElement;
    const top = el.getBoundingClientRect().top + window.scrollY;
    const bottomNav = document.querySelector<HTMLElement>('nav.fixed-bottom');
    const reserved = (bottomNav?.offsetHeight ?? 0) + 8;
    const width = Math.max(MIN_WIDTH, el.clientWidth);
    const height = Math.max(MIN_HEIGHT, window.innerHeight - top - reserved);
    if (width === this.width && height === this.height && this.svg) {
      return;
    }
    this.width = width;
    this.height = height;
    if (this.svg) {
      this.svg.attr('width', width).attr('height', height);
      if (this.simulation) {
        // Re-centre the graph in the new area.
        this.simulation.force('center', d3.forceCenter(width / 2, height / 2));
        this.simulation.alpha(0.1).restart();
      }
    }
  }

  /** Back to the initial zoom level and position. */
  protected resetZoom(): void {
    if (this.svg && this.zoom) {
      this.svg.transition().duration(300).call(this.zoom.transform, d3.zoomIdentity);
    }
  }

  private createSvg(): Svg {
    this.resize();
    const svg = d3.select(this.canvas().nativeElement)
      .append('svg')
      .attr('width', this.width)
      .attr('height', this.height)
      .style('display', 'block')
      .style('box-sizing', 'border-box')  // keep the border inside the computed width
      .style('border', '1px solid #dee2e6')
      .style('cursor', 'move');
    // Zoom (wheel) and pan (drag on the background) move the whole drawing.
    this.zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 10])
      .on('zoom', event => this.container?.attr('transform', event.transform.toString()));
    svg.call(this.zoom).on('dblclick.zoom', null);
    return svg;
  }

  private draw(graph: Graph): void {
    const svg = this.svg ??= this.createSvg();

    // Redraw from scratch, keeping the current zoom level.
    this.simulation?.stop();
    svg.selectAll('*').remove();
    const container = svg.append('g').attr('transform', d3.zoomTransform(svg.node()!).toString());
    this.container = container;

    const nodes = graph.nodes;
    const links = graph.links;
    const simulation = d3.forceSimulation<GraphNode, GraphLink>(nodes)
      .force('charge', d3.forceManyBody().strength(-120))
      .force('center', d3.forceCenter(this.width / 2, this.height / 2))
      .force('link', d3.forceLink<GraphNode, GraphLink>(links));
    this.simulation = simulation;

    // Dragging a node pins it under the pointer while the simulation re-adjusts the others.
    const drag = d3.drag<SVGCircleElement, GraphNode>()
      .on('start', (event, d) => {
        if (!event.active) {
          simulation.alphaTarget(0.3).restart();
        }
        d.fx = d.x;
        d.fy = d.y;
      })
      .on('drag', (event, d) => {
        d.fx = event.x;
        d.fy = event.y;
      })
      .on('end', (event, d) => {
        if (!event.active) {
          simulation.alphaTarget(0);
        }
        d.fx = null;
        d.fy = null;
      });

    const link = container.selectAll<SVGLineElement, GraphLink>('.link')
      .data(links)
      .join('line')
      .attr('class', 'link')
      .style('stroke', 'black')
      .style('stroke-width', d => d.value);

    const node = container.selectAll<SVGCircleElement, GraphNode>('.node')
      .data(nodes)
      .join('circle')
      .attr('class', 'node')
      .attr('r', 5)
      .style('fill', d => this.color[d.group % this.color.length])
      .style('cursor', 'pointer')
      .call(drag);
    node.append('title').text(d => [String(d.label),
      ...Object.entries(d.attributes ?? {}).map(([k, v]) => `${k}: ${v}`)].join('\n'));

    const labels = container.selectAll<SVGTextElement, GraphNode>('text.label')
      .data(nodes)
      .join('text')
      .attr('class', 'label')
      .attr('fill', 'black')
      .style('pointer-events', 'none')  // labels must not block node dragging
      .text(d => String(d.label));

    const pos = (end: number | GraphNode, axis: 'x' | 'y') => (end as GraphNode)[axis] ?? 0;
    simulation.on('tick', () => {
      link
        .attr('x1', d => pos(d.source, 'x'))
        .attr('y1', d => pos(d.source, 'y'))
        .attr('x2', d => pos(d.target, 'x'))
        .attr('y2', d => pos(d.target, 'y'));
      node
        .attr('cx', d => d.x ?? 0)
        .attr('cy', d => d.y ?? 0);
      labels.attr('transform', d => `translate(${d.x ?? 0},${d.y ?? 0})`);
    });
  }
}
