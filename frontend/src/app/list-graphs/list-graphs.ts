import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { TranslatePipe, TranslateService } from '@ngx-translate/core';

import { Generator, RestService, StoredGraph } from '../rest.service';
import { FilterPipe } from '../shared/filter.pipe';

@Component({
  selector: 'app-list-graphs',
  imports: [FormsModule, RouterLink, TranslatePipe, FilterPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './list-graphs.html',
  styleUrl: './list-graphs.less'
})
export class ListGraphs {
  private readonly rest = inject(RestService);
  private readonly translate = inject(TranslateService);

  protected readonly graphs = signal<StoredGraph[]>([]);
  protected readonly library = signal<Generator[]>([]);
  protected readonly searchText = signal('');

  constructor() {
    this.load();
  }

  private load(): void {
    this.rest.getGraphs().subscribe(data => this.graphs.set(data));
    this.rest.getGraphsInLibrary().subscribe(data => this.library.set(data));
  }

  protected deleteGraph(key: string): void {
    if (window.confirm(this.translate.instant('list.confirmDelete') as string)) {
      this.rest.deleteGraph(key).subscribe(() => this.load());
    }
  }
}
