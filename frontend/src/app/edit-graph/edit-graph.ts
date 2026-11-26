import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed, toSignal } from '@angular/core/rxjs-interop';
import { HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { TranslatePipe, TranslateService } from '@ngx-translate/core';
import { AgGridAngular } from 'ag-grid-angular';
import {
  ClientSideRowModelModule, ColDef, ModuleRegistry, NumberEditorModule, TextEditorModule, themeBalham
} from 'ag-grid-community';

import { LanguageService } from '../i18n/language.service';
import { NotificationService } from '../notifications/notification.service';
import { RestService } from '../rest.service';
import { GraphLink, GraphNode } from '../shared/graph';

// AG Grid only bundles the features that are registered: in-memory rows + text/number
// editing (numeric columns such as weights get a number editor automatically).
// Registered here so it stays in this lazily loaded page.
ModuleRegistry.registerModules([ClientSideRowModelModule, TextEditorModule, NumberEditorModule]);

type Tab = 'general' | 'nodes' | 'links';

@Component({
  selector: 'app-edit-graph',
  imports: [FormsModule, RouterLink, TranslatePipe, AgGridAngular],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './edit-graph.html',
  styleUrl: './edit-graph.less'
})
export class EditGraph {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly rest = inject(RestService);
  private readonly translate = inject(TranslateService);
  private readonly language = inject(LanguageService);
  private readonly notifications = inject(NotificationService);

  protected readonly key = signal('');
  protected readonly graphName = signal('');
  protected readonly nodes = signal<GraphNode[]>([]);
  protected readonly links = signal<GraphLink[]>([]);
  protected readonly tab = signal<Tab>('general');

  protected readonly theme = themeBalham;
  protected readonly defaultColDef: ColDef = { editable: true, resizable: true };

  // Grid headers are plain strings: recomputed when the language changes.
  private readonly lang = toSignal(this.translate.onLangChange);
  protected readonly nodeColumnDefs = computed<ColDef[]>(() => {
    this.lang();
    return [
      { headerName: this.t('edit.colLabel'), field: 'label' },
      { headerName: this.t('edit.colName'), field: 'name' }
    ];
  });
  protected readonly linkColumnDefs = computed<ColDef[]>(() => {
    this.lang();
    return [
      { headerName: this.t('edit.colSource'), field: 'source' },
      { headerName: this.t('edit.colTarget'), field: 'target' },
      { headerName: this.t('edit.colValue'), field: 'value' }
    ];
  });

  constructor() {
    this.route.paramMap.pipe(takeUntilDestroyed()).subscribe(params => {
      const key = params.get('graphKey') ?? '';
      this.key.set(key);
      // Generator arguments chosen on the graph view (absent for stored graphs).
      const generatorParams = this.route.snapshot.queryParamMap.get('params') ?? '';
      this.rest.getGraph(key, generatorParams).subscribe({
        next: graph => {
          this.graphName.set(graph.name);
          this.nodes.set(graph.nodes);
          this.links.set(graph.links);
        },
        error: (err: HttpErrorResponse) =>
          this.notifications.notify('error', this.language.errorMessage(err.error, err.status))
      });
    });
  }

  private t(key: string, params?: Record<string, unknown>): string {
    return this.translate.instant(key, params) as string;
  }

  protected saveGraph(): void {
    const name = this.graphName().trim();
    if (!name) {
      this.notifications.notify('error', this.t('edit.nameRequired'));
      return;
    }
    // The grids edit the row objects in place, so nodes()/links() hold the edited values.
    const body = { key: this.key(), nodes: this.nodes(), links: this.links() };
    this.rest.putGraph(name, body).subscribe({
      next: res => {
        this.notifications.notify('success', this.t('edit.saved', { name }));
        // Stay on the graph that was just saved/renamed.
        if (res.keyUrl !== this.key()) {
          this.router.navigate(['/editGraph', res.keyUrl]);
        }
      },
      error: (err: HttpErrorResponse) =>
        this.notifications.notify('error', err.error?.code
          ? this.language.errorMessage(err.error, err.status)
          : this.t('edit.saveFailed', { name }))
    });
  }
}
