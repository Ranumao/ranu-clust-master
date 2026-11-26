import { ChangeDetectionStrategy, Component, inject } from '@angular/core';

import { NotificationService } from './notification.service';

@Component({
  selector: 'app-notifications',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="notifications" aria-live="polite">
      @for (n of service.notifications(); track n.id) {
        <div class="alert shadow-sm d-flex align-items-start"
             [class.alert-success]="n.type === 'success'"
             [class.alert-danger]="n.type === 'error'"
             [attr.role]="n.type === 'error' ? 'alert' : 'status'">
          <i class="fas mr-2 mt-1"
             [class.fa-check-circle]="n.type === 'success'"
             [class.fa-exclamation-circle]="n.type === 'error'" aria-hidden="true"></i>
          <span class="flex-grow-1">{{ n.message }}</span>
          <button type="button" class="close ml-3" aria-label="Close" (click)="service.dismiss(n.id)">
            <span aria-hidden="true">&times;</span>
          </button>
        </div>
      }
    </div>
  `,
  styles: `
    .notifications {
      position: fixed;
      top: 68px;  /* under the top navbar */
      right: 12px;
      z-index: 1080;
      width: min(420px, calc(100vw - 24px));
    }
    .alert {
      margin-bottom: 10px;
    }
  `
})
export class Notifications {
  protected readonly service = inject(NotificationService);
}
