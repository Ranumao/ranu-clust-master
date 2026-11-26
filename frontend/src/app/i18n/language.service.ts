import { DOCUMENT, Injectable, computed, inject } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';

import { DEFAULT_LANGUAGE, LANGUAGES, Language } from './translations';

const STORAGE_KEY = 'ranuclust.language';

/** API error body: {error: English message, code, params}. */
export interface ApiError {
  error?: string;
  code?: string;
  params?: Record<string, unknown>;
}

@Injectable({ providedIn: 'root' })
export class LanguageService {
  private readonly translate = inject(TranslateService);
  private readonly document = inject(DOCUMENT);

  readonly languages: Language[] = LANGUAGES;
  /** Active language code (reactive). */
  readonly current = computed(() => this.translate.currentLang() ?? DEFAULT_LANGUAGE);

  /** Pick the saved language, else the browser's, else English. */
  init(): void {
    this.translate.addLangs(this.languages.map(l => l.code));
    this.use(this.initialLanguage());
  }

  use(code: string): void {
    if (!this.isSupported(code)) {
      code = DEFAULT_LANGUAGE;
    }
    this.translate.use(code);
    this.document.documentElement.lang = code;
    try {
      localStorage.setItem(STORAGE_KEY, code);
    } catch {
      // storage unavailable (private mode...): the choice just isn't remembered
    }
  }

  /** Translated "errors.<code>" when known, else the server's English message. */
  errorMessage(body: ApiError | null | undefined, status?: number): string {
    if (body?.code) {
      const key = 'errors.' + body.code;
      const text = this.translate.instant(key, body.params ?? {});
      if (text !== key) {
        return text;
      }
    }
    if (body?.error) {
      return body.error;
    }
    return this.translate.instant('common.errorStatus', { status });
  }

  private initialLanguage(): string {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved && this.isSupported(saved)) {
        return saved;
      }
    } catch {
      // ignore
    }
    const browser = navigator.languages?.length ? navigator.languages : [navigator.language];
    for (const tag of browser) {
      const code = (tag || '').toLowerCase().split('-')[0];
      if (this.isSupported(code)) {
        return code;
      }
    }
    return DEFAULT_LANGUAGE;
  }

  private isSupported(code: string): boolean {
    return this.languages.some(l => l.code === code);
  }
}
