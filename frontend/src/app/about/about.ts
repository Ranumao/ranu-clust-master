import { ChangeDetectionStrategy, Component, VERSION } from '@angular/core';
import { TranslatePipe } from '@ngx-translate/core';

@Component({
  selector: 'app-about',
  imports: [TranslatePipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './about.html',
  styleUrl: './about.less'
})
export class About {
  /** Angular version actually running, so this page cannot drift from it. */
  protected readonly angularVersion = VERSION.full;
}
