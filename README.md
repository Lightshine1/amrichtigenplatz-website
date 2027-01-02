# amrichtigenplatz.de – Website

Statische Website der amrichtigenplatz GbR (App-Vorstellungen, Support, Datenschutz, Impressum; Deutsch und Englisch).
Gehostet über GitHub Pages aus dem Ordner `docs/` (Branch `main`).

## Ändern

1. Daten bearbeiten: `site.json` (Firmendaten) oder `apps/<slug>/…` (eine App)
2. `python3 build.py` → erzeugt `docs/` komplett neu (benötigt Pillow)
3. Commit und Push auf `main` → GitHub Pages veröffentlicht nach ca. 1 Minute

## Eine App = ein Ordner `apps/<slug>/`

| Datei | Inhalt |
|---|---|
| `app.json` | `slug`, `name`, `category` (`productivity` / `music` / `church` = „Gemeinden & Vereine“; Startseite gruppiert danach, leere Kategorien erscheinen nicht), `platforms` (`mac`, `iphone`, `ipad`), `appstore_url` (ohne App-Store-Link und ohne `download` gilt die App als unveröffentlicht: Startseite „Coming soon“, App-Seite mit Beta-Tester-Einladung per E-Mail an apps@; `"beta": false` blendet die Einladung aus; `testflight_url` = öffentlicher TestFlight-Link: statt E-Mail-Anmeldung Knopf „Jetzt Beta testen“ direkt zu TestFlight; `"beta": true` zusammen mit `download` = Mac-Beta als Direkt-Download mit Badge „Beta“ und Hinweiskasten), `campaign` (optional, `false` = App-Store-Link ohne Kampagne; sonst hängt `build.py` `pt` aus `site.json` → `appstore_provider` und `ct` an: `website-de`, `website-en`, in Ratgebern `ratgeber`), `store_note` (optional, `{"de": "…", "en": "…"}`: Hinweis unter dem App-Store-Knopf), `press` (optional, Liste aus `url`, `name`, `de`, `en`: Links zu Artikeln über die App unter der Beschreibung), `price` (null oder `{"de": "…", "en": "…"}`), `order`, optional `hidden: true`, `privacy_updated`, `de`/`en` mit `subtitle` und `promo` (optional `name`, wenn die App in der Sprache anders heißt), `screenshots` (`mac`/`iphone` → Namensliste) Optional `beta_thanks` (`de`/`en`): eigener Dankeschön-Satz in der Beta-Einladung statt „die fertige App kostenlos“. |
| `icon.png` | App-Icon, quadratisch, 1024 px |
| `description.de.txt`, `description.en.txt` | Beschreibung wie im App Store. Zeile in GROSSBUCHSTABEN = Zwischenüberschrift, `•` = Aufzählung |
| `privacy.de.html`, `privacy.en.html` | Datenschutz-Abschnitte der App als HTML-Fragment (`<h2>`, `<p>`), ohne Kontaktblock – der wird automatisch ergänzt |
| `screenshots/<de|en>-<name>.png` | Screenshots; fehlt die deutsche Fassung, wird die englische genommen |
| `<Datei>.dmg` + `download` in `app.json` | Optional: direkter Download statt/neben App Store – `{"file": "…dmg", "version": "1.0", "requires": {"de": "…", "en": "…"}}`; die Datei wird nach `docs/downloads/` kopiert |

## Wichtige URLs pro App (für App Store Connect)

- Marketing-URL: `https://amrichtigenplatz.de/apps/<slug>/` (EN: `/en/apps/<slug>/`)
- Support-URL: `https://amrichtigenplatz.de/support/` (EN: `/en/support/`)
- Datenschutz-URL: `https://amrichtigenplatz.de/apps/<slug>/datenschutz/` (EN: `/en/apps/<slug>/privacy/`)
