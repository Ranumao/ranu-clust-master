import { ChangeDetectionStrategy, Component, computed, input, model, signal } from '@angular/core';
import { TranslatePipe } from '@ngx-translate/core';

type Cell = unknown;

const isMatrix = (v: unknown): v is Cell[][] =>
  Array.isArray(v) && v.length > 0 && v.every(Array.isArray);

const isRectangular = (rows: Cell[][]): boolean =>
  rows.length > 0 && rows.every(r => r.length === rows[0].length);

const isSquare = (v: unknown): v is Cell[][] =>
  isMatrix(v) && isRectangular(v) && v.length === v[0].length;

const leaves = (v: unknown): unknown[] => (Array.isArray(v) ? v.flatMap(leaves) : [v]);

/** Most frequent value (first one on ties). */
const mostFrequent = (values: Cell[]): Cell => {
  const counts = new Map<string, { value: Cell; n: number }>();
  for (const v of values) {
    const k = JSON.stringify(v);
    const e = counts.get(k) ?? { value: v, n: 0 };
    e.n++;
    counts.set(k, e);
  }
  let best: { value: Cell; n: number } | undefined;
  for (const e of counts.values()) {
    if (!best || e.n > best.n) {
      best = e;
    }
  }
  return best?.value;
};

/**
 * Editor for a list (one input per item) or a matrix (table) of numbers or strings,
 * with a raw JSON mode for anything else. Two-way bound: [(value)].
 */
@Component({
  selector: 'app-array-editor',
  imports: [TranslatePipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './array-editor.html',
  styleUrl: './array-editor.less'
})
export class ArrayEditor {
  /** Edited value (normally an array; anything else is shown as JSON). */
  readonly value = model<unknown>();
  /** Example value: gives the item type (number or text) and the expected shape. */
  readonly example = input<unknown>();
  /** Parameter name, used for accessible labels. */
  readonly name = input.required<string>();

  protected readonly numeric = computed(() => {
    const items = leaves(this.example() ?? this.value());
    return items.length > 0 && items.every(v => typeof v === 'number');
  });
  protected readonly matrix = computed(() => isMatrix(this.example()) || isMatrix(this.value()));
  /** Rows of different lengths are expected (e.g. paths): cells are added/removed per row. */
  protected readonly ragged = computed(() => {
    const ex = this.example();
    return isMatrix(ex) && !isRectangular(ex);
  });
  /**
   * Square matrix (e.g. block-to-block probabilities): edited by block, so it stays
   * square: adding/removing a row also adds/removes the matching column.
   */
  protected readonly square = computed(() => isSquare(this.example()) && isSquare(this.value()));
  protected readonly items = computed(() => (Array.isArray(this.value()) ? (this.value() as Cell[]) : []));
  protected readonly rows = computed(() => (isMatrix(this.value()) ? (this.value() as Cell[][]) : []));
  protected readonly columns = computed(() => {
    const rows = this.rows();
    return !this.ragged() && isRectangular(rows) ? rows[0].map((_, i) => i) : [];
  });
  /** The table can represent the value; otherwise only the JSON mode is offered. */
  protected readonly tableable = computed(() => {
    const v = this.value();
    if (!Array.isArray(v)) {
      return false;
    }
    return this.matrix() ? v.length > 0 && v.every(Array.isArray) : v.every(x => !Array.isArray(x));
  });

  protected readonly jsonMode = signal(false);
  protected readonly jsonText = signal('');
  protected readonly jsonError = signal(false);
  protected readonly showJson = computed(() => this.jsonMode() || !this.tableable());

  // ---------------------------------------------------------------- list

  protected setItem(i: number, text: string): void {
    this.value.set(this.items().map((x, j) => (j === i ? this.parse(text) : x)));
  }

  protected addItem(): void {
    const items = this.items();
    this.value.set([...items, items.length ? items[items.length - 1] : this.empty()]);
  }

  protected removeItem(i: number): void {
    this.value.set(this.items().filter((_, j) => j !== i));
  }

  // ---------------------------------------------------------------- matrix

  protected setCell(r: number, c: number, text: string): void {
    this.value.set(this.rows().map((row, i) => (i === r ? row.map((x, j) => (j === c ? this.parse(text) : x)) : row)));
  }

  protected addRow(): void {
    const rows = this.rows();
    const last = rows[rows.length - 1];
    this.value.set([...rows, last ? [...last] : [this.empty()]]);
  }

  protected removeRow(r: number): void {
    this.value.set(this.rows().filter((_, i) => i !== r));
  }

  protected addColumn(): void {
    this.value.set(this.rows().map(row => [...row, row.length ? row[row.length - 1] : this.empty()]));
  }

  protected removeColumn(c: number): void {
    this.value.set(this.rows().map(row => row.filter((_, j) => j !== c)));
  }

  /** Square matrix: new block with the last diagonal value and the usual off-diagonal value. */
  protected addBlock(): void {
    const rows = this.rows();
    const n = rows.length;
    const diagonal = rows[n - 1][n - 1];
    const offDiagonal = n > 1
      ? mostFrequent(rows.flatMap((row, i) => row.filter((_, j) => j !== i)))
      : this.empty();
    this.value.set([
      ...rows.map(row => [...row, offDiagonal]),
      [...Array(n).fill(offDiagonal), diagonal]
    ]);
  }

  /** Square matrix: removes row k and column k together. */
  protected removeBlock(k: number): void {
    this.value.set(this.rows().filter((_, i) => i !== k).map(row => row.filter((_, j) => j !== k)));
  }

  protected addCell(r: number): void {
    this.value.set(this.rows().map((row, i) =>
      (i === r ? [...row, row.length ? row[row.length - 1] : this.empty()] : row)));
  }

  protected removeLastCell(r: number): void {
    this.value.set(this.rows().map((row, i) => (i === r ? row.slice(0, -1) : row)));
  }

  // ---------------------------------------------------------------- JSON mode

  protected toggleJson(): void {
    if (this.jsonMode()) {
      if (this.tableable() && !this.jsonError()) {
        this.jsonMode.set(false);
      }
    } else {
      this.jsonText.set(JSON.stringify(this.value()));
      this.jsonError.set(false);
      this.jsonMode.set(true);
    }
  }

  protected jsonValue(): string {
    return this.jsonMode() ? this.jsonText() : JSON.stringify(this.value() ?? null);
  }

  protected onJson(text: string): void {
    this.jsonText.set(text);
    try {
      this.value.set(JSON.parse(text));
      this.jsonError.set(false);
    } catch {
      this.jsonError.set(true);  // keep the last valid value
    }
    if (!this.jsonMode()) {
      this.jsonMode.set(true);  // value not representable as a table: stay in JSON mode
    }
  }

  // ---------------------------------------------------------------- helpers

  protected display(v: Cell): string {
    return v === null || v === undefined ? '' : String(v);
  }

  /** Numbers stay numbers; an invalid number is kept as typed (the server reports it). */
  private parse(text: string): Cell {
    if (!this.numeric()) {
      return text;
    }
    const t = text.trim();
    return t !== '' && !isNaN(Number(t)) ? Number(t) : text;
  }

  private empty(): Cell {
    return this.numeric() ? 0 : '';
  }
}
