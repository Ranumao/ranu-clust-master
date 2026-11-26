# ranu-clust

Visualisation de graphes et clustering (Louvain / Louvain 2-mod) — backend Flask en Python 3.

## Backend (Python 3)

```
run.bat
```

ou manuellement :

```
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Le serveur écoute sur http://localhost:5000 (API sous `/api/v1/...`).

Pour voir les traces détaillées de Louvain 2-mod (`louvainPara.py`, sur stderr,
très verbeuses et lentes) : `set LOUVAINPARA_DEBUG=1` avant de lancer le serveur.

### Stockage des graphes

* Par défaut (local) : fichier SQLite `local_data/graphs.sqlite3` (chemin modifiable avec `GRAPH_DB_PATH`).
* Sur App Engine, ou si `DATASTORE_EMULATOR_HOST` est défini : Cloud Datastore via `google-cloud-ndb`.

### Déploiement App Engine

```
gcloud app deploy app.yaml
```

## Langues (i18n)

Interface en anglais, français, espagnol et allemand (ngx-translate). La langue est choisie
dans la barre du haut, mémorisée dans le navigateur, et sinon déduite de la langue du navigateur.

* Traductions : `frontend/src/app/i18n/<code>.ts` ; `en.ts` est la référence (clés manquantes → anglais).
* Ajouter une langue : copier `en.ts`, traduire, puis l'ajouter à `LANGUAGES` et `TRANSLATIONS`
  dans `frontend/src/app/i18n/translations.ts`.
* Les erreurs de l'API renvoient `{error, code, params}` : le frontend traduit `errors.<code>`.

## Frontend (Angular 22)

Composants autonomes, signaux, sans zone.js. Nécessite Node 22.22+, 24.15+ ou 26+.

```
frontend.bat
```

ou manuellement :

```
cd frontend
npm install
npx ng serve        # http://localhost:4200, proxy /api (et anciennes pages Flask) -> :5000
npx ng build        # build dans frontend/dist/frontend/browser, servi par Flask sur :5000
```

Bibliothèques : ngx-translate 18, AG Grid 36 (page d'édition, chargée à la demande), D3 7,
Font Awesome 5 ; Bootstrap 4 est chargé par CDN dans `src/index.html`. Les notifications
sont un petit service maison (`src/app/notifications/`).
