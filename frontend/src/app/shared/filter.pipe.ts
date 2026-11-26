import { Pipe, PipeTransform } from '@angular/core';

/** Keeps the items whose `name` contains `term`. */
@Pipe({ name: 'filter' })
export class FilterPipe implements PipeTransform {
  transform<T extends { name: string }>(items: readonly T[] | null, term: string | null | undefined): readonly T[] {
    if (!items) {
      return [];
    }
    return term ? items.filter(item => item.name.indexOf(term) !== -1) : items;
  }
}
