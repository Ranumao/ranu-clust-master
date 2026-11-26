import { Injectable } from '@angular/core';
import { TranslateLoader, TranslationObject } from '@ngx-translate/core';
import { Observable, of } from 'rxjs';

import { DE } from './de';
import { EN } from './en';
import { ES } from './es';
import { FR } from './fr';

export interface Language {
  code: string;
  /** Name of the language in that language. */
  label: string;
}

export const DEFAULT_LANGUAGE = 'en';

export const LANGUAGES: Language[] = [
  { code: 'en', label: 'English' },
  { code: 'fr', label: 'Français' },
  { code: 'es', label: 'Español' },
  { code: 'de', label: 'Deutsch' }
];

export const TRANSLATIONS: Record<string, TranslationObject> = { en: EN, fr: FR, es: ES, de: DE };

/** Serves the bundled translations: no HTTP request, available synchronously. */
@Injectable()
export class StaticTranslateLoader extends TranslateLoader {
  getTranslation(lang: string): Observable<TranslationObject> {
    return of(TRANSLATIONS[lang] ?? TRANSLATIONS[DEFAULT_LANGUAGE]);
  }
}
