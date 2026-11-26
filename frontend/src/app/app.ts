import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink, RouterOutlet } from '@angular/router';
import { TranslatePipe } from '@ngx-translate/core';

import { LanguageService } from './i18n/language.service';
import { Notifications } from './notifications/notifications';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, FormsModule, TranslatePipe, Notifications],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './app.html',
  styleUrl: './app.less'
})
export class App {
  protected readonly language = inject(LanguageService);

  constructor() {
    this.language.init();
  }
}
