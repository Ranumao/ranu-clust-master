import { Injectable, signal } from '@angular/core';

export type NotificationType = 'success' | 'error';

export interface Notification {
  id: number;
  type: NotificationType;
  message: string;
}

const AUTO_HIDE_MS = 5000;

/** Toast messages shown at the top right (replaces angular-notifier, which stopped at Angular 16). */
@Injectable({ providedIn: 'root' })
export class NotificationService {
  private nextId = 0;
  private readonly items = signal<Notification[]>([]);
  readonly notifications = this.items.asReadonly();

  notify(type: NotificationType, message: string): void {
    const id = ++this.nextId;
    this.items.update(list => [...list, { id, type, message }]);
    setTimeout(() => this.dismiss(id), AUTO_HIDE_MS);
  }

  dismiss(id: number): void {
    this.items.update(list => list.filter(n => n.id !== id));
  }
}
