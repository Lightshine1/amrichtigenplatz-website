#!/usr/bin/env python3
"""Baut die Website amrichtigenplatz.de nach docs/ (GitHub Pages).

Aufbau:
  site.json                 Firmendaten (Impressum, Kontakt)
  apps/<slug>/app.json      Daten einer App (Name, Plattformen, App-Store-Link …)
  apps/<slug>/icon.png      App-Icon (quadratisch, mind. 512 px)
  apps/<slug>/description.{de,en}.txt   Beschreibung (Store-Text; GROSSBUCHSTABEN-Zeile = Überschrift, • = Aufzählung)
  apps/<slug>/privacy.{de,en}.html      Datenschutz-Abschnitte der App (HTML-Fragment, ohne Kontakt)
  apps/<slug>/screenshots/<lang>-<name>.png
  static/                   Logo, Favicon

Aufruf: python3 build.py   → schreibt docs/ komplett neu.
"""
import html, json, os, re, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
SITE = json.loads((ROOT / "site.json").read_text())
LANGS = ["de", "en"]

# ---------------------------------------------------------------- Texte
T = {
 "de": {
  "tagline": "Nützliche Apps für Mac, iPhone und iPad",
  "hero_title": "Mit kleinen Apps eine große Hilfe",
  "hero_text": "Wir entwickeln übersichtliche Apps für Mac, iPhone und iPad – für den Alltag, für Musikerinnen und Musiker und für Gemeinden und Vereine. Ohne Werbung, ohne Abo-Zwang, mit Respekt vor deinen Daten.",
  "our_apps": "Unsere Apps",
  "coming": "Bald im App Store",
  "appstore": "Im App Store laden",
  "more": "Mehr erfahren",
  "nav_apps": "Apps", "nav_support": "Support", "nav_guides": "Ratgeber",
  "guides_title": "Ratgeber",
  "guides_lead": "Kurze Anleitungen für typische Alltagsprobleme rund um iPhone, iPad und Mac – von Fotos und Videos über Akku und Speicher bis zu Tabellen und Musik.",
  "read_more": "Weiterlesen",
  "guide_cta": "Am schnellsten geht es mit",
  "imprint": "Impressum", "privacy": "Datenschutz", "support": "Support",
  "app_privacy": "Datenschutzerklärung der App",
  "screens_mac": "Auf dem Mac", "screens_iphone": "Auf dem iPhone",
  "about_app": "Über die App",
  "available_for": "Verfügbar für",
  "help": "Hilfe & Kontakt",
  "price": "Preis",
  "download": "Kostenlos laden",
  "download_note": "Version {v} · {size} · {req}",
  "version": "Version",
  "requires": "Voraussetzung",
  "extra_note": "{label}: Version {v} · {size} · {req}",
  "extra_privacy": "Hinweise zum Datenschutz",
  "cat": {"productivity": "Produktivität", "music": "Musik", "church": "Gemeinden & Vereine"},
  "soon": "Coming soon",
  "beta_btn": "Beta-Tester werden",
  "beta_title": "Beta-Tester werden",
  "beta_text": "{app} ist fast fertig. Teste die App schon jetzt über TestFlight, Apples offizielles Testprogramm, und hilf mit deinem Feedback, sie besser zu machen.",
  "beta_thanks": "Als Dankeschön bekommst du die fertige App kostenlos.",
  "beta_steps": ["Schreib uns eine kurze E-Mail mit deinem Vornamen, der App und deinem Gerät ({dev}).", "Du bekommst von Apple eine Einladung per E-Mail.", "Installiere die kostenlose App „TestFlight“ aus dem App Store, öffne die Einladung – fertig."],
  "beta_mail": "Jetzt per E-Mail anmelden",
  "beta_privacy": "Hinweise zum Datenschutz",
  "beta_subject": "Beta-Test: {app}",
  "beta_body": "Hallo,\n\nich möchte die App gern vorab testen.\n\nVorname: \nApp: {app}\nGerät ({dev}): \n",
  "or": "oder",
  "beta_badge": "Beta",
  "tf_btn": "Jetzt Beta testen",
  "tf_steps": ["Installiere die kostenlose App „TestFlight“ aus dem App Store.", "Öffne den Beta-Link auf deinem {dev} und tippe auf „Akzeptieren“ und „Installieren“.", "Fehler, Ideen und Lob gern direkt in TestFlight oder per E-Mail an uns."],
  "beta_download": "Beta kostenlos laden",
  "bd_text": "{app} ist fast fertig. Teste die Beta-Version schon jetzt und hilf mit deinem Feedback, sie besser zu machen.",
  "bd_steps": ["Schreib uns eine kurze E-Mail mit deinem Vornamen und deinem Gerät ({dev}).", "Du bekommst von uns einen Download-Link für die Beta-Version.", "App öffnen, Lieder hineinziehen – und Feedback gern per E-Mail an uns."],
  "beta_dl_title": "Beta-Version zum Testen",
  "beta_dl_text": "{app} ist fast fertig. Du kannst die Beta-Version schon jetzt kostenlos laden und ausprobieren. Hilf uns mit deinem Feedback, sie besser zu machen. Als Dankeschön bekommst du die fertige App kostenlos.",
  "beta_dl_steps": ["Beta-Version laden und installieren.", "Schreib uns eine kurze E-Mail mit deinem Vornamen und der App – so wissen wir, dass du mittestest, und können dir die fertige App schicken.", "Fehler, Ideen und Lob gern jederzeit an dieselbe Adresse."],
  "plat": {"mac": "Mac", "iphone": "iPhone", "ipad": "iPad", "android": "Android"},
  "updated": "Stand",
  "other_lang": "English", "lang_label": "Sprache",
 },
 "en": {
  "tagline": "Useful apps for Mac, iPhone and iPad",
  "hero_title": "Small apps, big help",
  "hero_text": "We build clear, focused apps for Mac, iPhone and iPad – for everyday tasks, for musicians and for churches and clubs. No ads, no forced subscriptions, and respect for your data.",
  "our_apps": "Our apps",
  "coming": "Coming soon to the App Store",
  "appstore": "Download on the App Store",
  "more": "Learn more",
  "nav_apps": "Apps", "nav_support": "Support", "nav_guides": "Guides",
  "guides_title": "Guides",
  "guides_lead": "Short how-tos for everyday problems around iPhone, iPad and Mac – from photos and videos to battery, storage, spreadsheets and music.",
  "read_more": "Read more",
  "guide_cta": "The quickest way:",
  "imprint": "Legal notice", "privacy": "Privacy", "support": "Support",
  "app_privacy": "App privacy policy",
  "screens_mac": "On Mac", "screens_iphone": "On iPhone",
  "about_app": "About the app",
  "available_for": "Available for",
  "help": "Help & contact",
  "price": "Price",
  "download": "Download for free",
  "download_note": "Version {v} · {size} · {req}",
  "version": "Version",
  "requires": "Requirements",
  "extra_note": "{label}: version {v} · {size} · {req}",
  "extra_privacy": "Privacy notes",
  "cat": {"productivity": "Productivity", "music": "Music", "church": "Churches & clubs"},
  "soon": "Coming soon",
  "beta_btn": "Become a beta tester",
  "beta_title": "Become a beta tester",
  "beta_text": "{app} is almost ready. Try it now through TestFlight, Apple's official testing program, and help make it better with your feedback.",
  "beta_thanks": "As a thank-you, you'll get the finished app for free.",
  "beta_steps": ["Send us a short email with your first name, the app and your device ({dev}).", "You'll receive an invitation from Apple by email.", "Install the free “TestFlight” app from the App Store, open the invitation – done."],
  "beta_mail": "Sign up by email",
  "beta_privacy": "Privacy information",
  "beta_subject": "Beta test: {app}",
  "beta_body": "Hello,\n\nI'd like to test the app before release.\n\nFirst name: \nApp: {app}\nDevice ({dev}): \n",
  "or": "or",
  "beta_badge": "Beta",
  "tf_btn": "Join the beta",
  "tf_steps": ["Install the free “TestFlight” app from the App Store.", "Open the beta link on your {dev} and tap “Accept” and “Install”.", "Bugs, ideas and praise are welcome right in TestFlight or by email."],
  "beta_download": "Download beta for free",
  "bd_text": "{app} is almost ready. Try the beta now and help make it better with your feedback.",
  "bd_steps": ["Send us a short email with your first name and your device ({dev}).", "We'll send you a download link for the beta.", "Open the app, drop in your songs – and send us your feedback by email."],
  "beta_dl_title": "Beta version for testing",
  "beta_dl_text": "{app} is almost ready. You can download the beta version for free and try it now. Help us make it better with your feedback. As a thank-you, you'll get the finished app for free.",
  "beta_dl_steps": ["Download and install the beta version.", "Send us a short email with your first name and the app – so we know you're testing and can send you the finished app.", "Bugs, ideas and praise are welcome any time at the same address."],
  "plat": {"mac": "Mac", "iphone": "iPhone", "ipad": "iPad", "android": "Android"},
  "updated": "Last updated",
  "other_lang": "Deutsch", "lang_label": "Language",
 },
}

# Seitenpfade je Sprache (ohne führenden Slash, mit Slash am Ende; "" = Startseite)
PATHS = {
 "home":    {"de": "",                "en": "en/"},
 "support": {"de": "support/",        "en": "en/support/"},
 "privacy": {"de": "datenschutz/",    "en": "en/privacy/"},
 "imprint": {"de": "impressum/",      "en": "en/legal-notice/"},
 "guides":  {"de": "ratgeber/",       "en": "en/guides/"},
}
def guide_path(g, lang):           return PATHS["guides"][lang] + g[lang]["slug"] + "/"
def app_path(slug, lang):          return ("" if lang == "de" else "en/") + f"apps/{slug}/"
def app_privacy_path(slug, lang):  return app_path(slug, lang) + ("datenschutz/" if lang == "de" else "privacy/")

e = html.escape

def rel(frm, to):
    """Relativer Link von Seite `frm` zu Seite/Datei `to` (beide relativ zur Wurzel)."""
    depth = frm.count("/")
    r = "../" * depth + to
    return r if r else "./"

# ---------------------------------------------------------------- Apps laden
def load_apps():
    apps = []
    for d in sorted((ROOT / "apps").iterdir()):
        if not (d / "app.json").exists():
            continue
        a = json.loads((d / "app.json").read_text())
        if a.get("hidden"):
            continue
        a["dir"] = d
        for l in LANGS:
            a[l]["description"] = (d / f"description.{l}.txt").read_text()
            a[l]["privacy_html"] = (d / f"privacy.{l}.html").read_text()
        apps.append(a)
    apps.sort(key=lambda a: (a.get("order", 99), a["name"]))
    return apps

def nm(a, lang):
    """App-Name in der Sprache der Seite (optional "name" in app.json unter "de"/"en")."""
    return a[lang].get("name", a["name"])

def desc_to_html(txt):
    out, ul = [], False
    for line in txt.strip().split("\n"):
        s = line.strip()
        if s.startswith("•") or s.startswith("- "):
            if not ul: out.append("<ul>"); ul = True
            out.append(f"<li>{e(s.lstrip('•- ').strip())}</li>")
            continue
        if ul: out.append("</ul>"); ul = False
        if not s:
            continue
        if s.startswith("## "):  # Zwischenüberschrift mit eigener Groß-/Kleinschreibung
            out.append(f"<h3>{e(s[3:])}</h3>")
            continue
        letters = re.sub(r"[^A-Za-zÄÖÜäöü]", "", s)
        if letters and letters.upper() == letters and len(s) < 60:
            out.append(f"<h3>{e(s.capitalize())}</h3>")
        else:
            out.append(f"<p>{e(s)}</p>")
    if ul: out.append("</ul>")
    return "\n".join(out)

def press_links(a, lang):
    """Artikel über die App (Feld "press" in app.json)."""
    if not a.get("press"):
        return ""
    lis = "".join(f'<li><a href="{e(x["url"])}">{e(x["name"])}: {e(x[lang])}</a></li>' for x in a["press"])
    return f'\n<h3>{"Berichte" if lang == "de" else "In the press"}</h3>\n<ul>{lis}</ul>'

# ---------------------------------------------------------------- Bilder
def img(src, dst, width):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, "WEBP", quality=82, method=6)
    return im.size

# ---------------------------------------------------------------- Layout
CSS = (ROOT / "static" / "style.css")

def page(path, lang, title, body, alt_path, description=""):
    t = T[lang]
    R = lambda p: rel(path, p)
    other = "en" if lang == "de" else "de"
    canonical = f"https://{SITE['domain']}/{path}"
    head = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description or t['tagline'])}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="{lang}" href="{canonical}">
<link rel="alternate" hreflang="{other}" href="https://{SITE['domain']}/{alt_path}">
<link rel="icon" type="image/png" href="{R('static/favicon.png')}">
<link rel="apple-touch-icon" href="{R('static/apple-touch-icon.png')}">
<link rel="stylesheet" href="{R('static/style.css')}">
</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{R(PATHS['home'][lang])}"><img src="{R('static/logo.png')}" alt="" width="34" height="38"><span>amrichtigenplatz</span></a>
    <nav>
      <a href="{R(PATHS['home'][lang])}#apps">{t['nav_apps']}</a>
      <a href="{R(PATHS['guides'][lang])}">{t['nav_guides']}</a>
      <a href="{R(PATHS['support'][lang])}">{t['nav_support']}</a>
      <a class="lang" href="{R(alt_path)}" hreflang="{other}" lang="{other}" aria-label="{t['lang_label']}: {t['other_lang']}">{other.upper()}</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div><strong>{e(SITE['company'])}</strong><br>{e(SITE['street'])} · {e(SITE['city'])}</div>
    <nav>
      <a href="{R(PATHS['support'][lang])}">{t['support']}</a>
      <a href="{R(PATHS['privacy'][lang])}">{t['privacy']}</a>
      <a href="{R(PATHS['imprint'][lang])}">{t['imprint']}</a>
      <a href="{R(alt_path)}" lang="{other}">{t['other_lang']}</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""
    f = OUT / path / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(head)

def store_url(a, campaign):
    """App-Store-Link mit Kampagne: Apple zeigt dann in App Analytics, wie viele Downloads von hier kommen."""
    if not SITE.get("appstore_provider") or a.get("campaign") is False:
        return a["appstore_url"]
    sep = "&" if "?" in a["appstore_url"] else "?"
    return f'{a["appstore_url"]}{sep}pt={SITE["appstore_provider"]}&ct={campaign}&mt=8'

def store_button(a, lang, R, campaign=None):
    t = T[lang]
    btns = []
    dl = a.get("download")
    if dl:
        f = a["dir"] / dl["file"]  # große Dateien liegen nur im GitHub-Release: dann "size_mb" angeben
        size = f.stat().st_size / 1e6 if f.exists() else dl["size_mb"]
        size_s = (f"{size:.1f} MB".replace(".", ",") if lang == "de" else f"{size:.1f} MB")
        note = t["download_note"].format(v=e(dl["version"]), size=size_s, req=e(dl["requires"][lang]))
        href = dl.get("url") or R("downloads/" + dl["file"])  # url = GitHub-Release (zählt Downloads, ohne Cookies)
        btns.append(f'<a class="btn" href="{e(href)}" download>{DOWNLOAD_SVG}{t["beta_download"] if beta_download(a) else t["download"]}</a>')
    if a.get("appstore_url"):
        btns.append(f'<a class="btn" href="{e(store_url(a, campaign or f"website-{lang}"))}">{APPLE_SVG}{t["appstore"]}</a>')
    # weitere Direkt-Downloads (z. B. Android-APK), jeweils mit Anleitung weiter unten (#<id>)
    extra_notes = []
    for x in a.get("extra_downloads", []):
        btns.append(f'<a class="btn btn-alt" href="{R(app_path(a["slug"], lang))}#{e(x["id"])}">{DOWNLOAD_SVG}{e(x["label"][lang])}</a>')
        extra_notes.append(t["extra_note"].format(label=e(x["label"][lang]), v=e(x["version"]), size=size_text(a, x, lang), req=e(x["requires"][lang])))
    if not btns:
        if beta_open(a):
            href = e(a["testflight_url"]) if a.get("testflight_url") else f'{R(app_path(a["slug"], lang))}#beta'
            label = t["tf_btn"] if a.get("testflight_url") else t["beta_btn"]
            return f'<div class="btns"><span class="soon">{t["soon"]}</span><a class="btn" href="{href}">{label}</a></div>'
        return f'<span class="soon">{t["soon"]}</span>'
    out = '<div class="btns">' + "".join(btns) + "</div>"
    if dl:
        out += f'<p class="dl-note">{note}</p>'
    if a.get("store_note"):  # z. B. „Mac-Version folgt“
        out += f'<p class="dl-note">{e(a["store_note"][lang])}</p>'
    for n in extra_notes:
        out += f'<p class="dl-note">{n}</p>'
    return out

def size_text(a, dl, lang):
    """Dateigröße: aus der Datei im App-Ordner, sonst "size_mb" (Datei liegt nur im GitHub-Release)."""
    f = a["dir"] / dl["file"]
    size = f.stat().st_size / 1e6 if f.exists() else dl["size_mb"]
    return f"{size:.1f} MB".replace(".", ",") if lang == "de" else f"{size:.1f} MB"

def extra_boxes(a, lang, R):
    """Kasten je Zusatz-Download ("extra_downloads" in app.json): Knopf, kurze Installationsanleitung, Hinweis."""
    t = T[lang]
    out = ""
    for x in a.get("extra_downloads", []):
        href = x.get("url") or R("downloads/" + x["file"])
        steps = "".join(f"<li>{e(s)}</li>" for s in x.get("steps", {}).get(lang, []))
        text = f'<p>{e(x["text"][lang])}</p>' if x.get("text") else ""
        note = f'<p class="dl-note">{e(x["note"][lang])}</p>' if x.get("note") else ""
        out += f"""
<section class="wrap">
  <div class="beta extra" id="{e(x['id'])}">
    <h2>{e(x['title'][lang])}</h2>
    {text}
    <ol>{steps}</ol>
    <p><a class="btn" href="{e(href)}" download>{DOWNLOAD_SVG}{e(x['button'][lang])}</a></p>
    <p class="dl-note">{t['extra_note'].format(label=e(x['label'][lang]), v=e(x['version']), size=size_text(a, x, lang), req=e(x['requires'][lang]))}</p>
    {note}
    <p class="dl-note"><a href="{R(app_privacy_path(a['slug'], lang))}">{t['extra_privacy']}</a></p>
  </div>
</section>"""
    return out

DOWNLOAD_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M12 3v12m0 0-5-5m5 5 5-5M4 20h16"/></svg>'

APPLE_SVG = '<svg viewBox="0 0 384 512" width="16" height="20" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'

def platforms(a, lang):
    return " · ".join(T[lang]["plat"][p] for p in a["platforms"])

CAT_ORDER = ["productivity", "music", "church"]

def released(a):
    """Veröffentlicht = App-Store-Link oder Direkt-Download vorhanden."""
    return bool(a.get("appstore_url") or a.get("download"))

def beta_open(a):
    """Beta-Einladung (TestFlight) zeigen: unveröffentlicht und nicht ausdrücklich "beta": false."""
    return not released(a) and a.get("beta", True)

def beta_download(a):
    """Beta als Direkt-Download (Mac-App ohne App Store): "beta": true und "download" vorhanden, kein App-Store-Link."""
    return a.get("beta") is True and bool(a.get("download")) and not a.get("appstore_url")

def devices(a, lang):
    names = [T[lang]["plat"][p] for p in a["platforms"]]
    return (", ".join(names[:-1]) + f" {T[lang]['or']} " + names[-1]) if len(names) > 1 else names[0]

def beta_mailto(a, lang):
    from urllib.parse import quote
    t = T[lang]
    subj = t["beta_subject"].format(app=nm(a, lang))
    body = t["beta_body"].format(app=nm(a, lang), dev=devices(a, lang))
    return f"mailto:{SITE['email']}?subject={quote(subj)}&body={quote(body)}"

LF = {
  "de": {"first": "Vorname", "last": "Nachname", "mail": "E-Mail-Adresse", "send": "Freischaltcode anfordern",
         "consent": "Ich bin einverstanden, dass mein Name und meine E-Mail-Adresse zum Erstellen und Zusenden des Codes verarbeitet werden ({link}).",
         # Wortlaut muss genau EINWILLIGUNG in StemPlayer/Lizenzserver/privat/lizenz.php entsprechen (wird dort als Nachweis gespeichert)
         "ad": "Im Gegenzug für den kostenlosen Code bin ich einverstanden, dass die amrichtigenplatz GbR mir gelegentlich Neuigkeiten und Angebote zu Stem Session und ihren anderen Apps per E-Mail schickt. Das kann ich jederzeit widerrufen, zum Beispiel über den Abmeldelink. Mein Code bleibt dann gültig.",
         "link": "Datenschutz", "busy": "Wird gesendet …", "err": "Das hat nicht geklappt. Bitte schreib uns an {mail}."},
  "en": {"first": "First name", "last": "Last name", "mail": "Email address", "send": "Request activation code",
         "consent": "I agree that my name and email address are processed to create and send the code ({link}).",
         "ad": "In return for the free code, I agree that amrichtigenplatz GbR may occasionally email me news and offers about Stem Session and its other apps. I can withdraw this at any time, for example using the unsubscribe link. My code will remain valid.",
         "link": "privacy", "busy": "Sending …", "err": "That didn't work. Please email us at {mail}."},
}

def license_form(a, lang, R):
    """Formular für den Freischaltcode (Lizenzserver auf eigenem Webspace, siehe StemPlayer/Lizenzserver)."""
    f = LF[lang]; url = e(a["license_form"])
    link = f'<a href="{R(PATHS["privacy"][lang])}#lizenz">{f["link"]}</a>'
    err = e(f["err"].format(mail=SITE["email"]))
    return f"""<form class="lic" action="{url}" method="post" data-busy="{e(f['busy'])}" data-err="{err}">
      <input type="hidden" name="lang" value="{lang}"><input type="hidden" name="form" value="2">
      <div class="lic-row"><label>{f['first']}<input name="vorname" required maxlength="40" autocomplete="given-name"></label>
      <label>{f['last']}<input name="nachname" required maxlength="40" autocomplete="family-name"></label></div>
      <label>{f['mail']}<input name="email" type="email" required maxlength="120" autocomplete="email"></label>
      <label class="lic-hp" aria-hidden="true">Homepage<input name="homepage" tabindex="-1" autocomplete="off"></label>
      <label class="lic-ok"><input type="checkbox" name="zustimmung" value="1" required> <span>{f['consent'].format(link=link)}</span></label>
      <label class="lic-ok"><input type="checkbox" name="werbung" value="1" required> <span>{e(f['ad'])}</span></label>
      <p><button class="btn" type="submit">{f['send']}</button></p>
      <p class="lic-msg" role="status" aria-live="polite"></p>
    </form>
    <script>
    document.querySelectorAll('form.lic').forEach(function (fm) {{
      fm.addEventListener('submit', function (ev) {{
        ev.preventDefault();
        var b = fm.querySelector('button'), m = fm.querySelector('.lic-msg'), t = b.textContent;
        b.disabled = true; b.textContent = fm.dataset.busy; m.textContent = ''; m.className = 'lic-msg';
        fetch(fm.action, {{method: 'POST', body: new FormData(fm), headers: {{'Accept': 'application/json'}}}})
          .then(function (r) {{ return r.json(); }})
          .then(function (j) {{ m.textContent = j.msg; m.classList.add(j.ok ? 'ok' : 'bad'); if (j.ok) fm.reset(); }})
          .catch(function () {{ m.textContent = fm.dataset.err; m.classList.add('bad'); }})
          .finally(function () {{ b.disabled = false; b.textContent = t; }});
      }});
    }});
    </script>"""

# Datenschutz-Absatz zum Formular „Freischaltcode anfordern“ (nur wenn eine App license_form nutzt)
LIZ = {
  "de": """<p id="lizenz"><strong>Freischaltcode per Formular (Stem Session):</strong> Wenn du auf der Seite von Stem Session einen Freischaltcode anforderst, verarbeiten wir deinen Vor- und Nachnamen und deine E-Mail-Adresse. Du bekommst zuerst eine E-Mail mit einem Bestätigungslink, der 7 Tage gilt; bestätigst du nicht, löschen wir deine Anfrage nach Ablauf. Nach der Bestätigung erzeugen wir deinen persönlichen Code (er enthält Name und E-Mail-Adresse), schicken ihn dir per E-Mail und speichern Name, E-Mail-Adresse und Code, um dir den Code bei Bedarf erneut zu senden. Diese Angaben speichern wir, solange wir die App anbieten, oder bis du uns um Löschung bittest. Zum Schutz vor Missbrauch speichern wir außerdem für höchstens 24 Stunden einen nicht umkehrbar verschlüsselten Wert (Hash) deiner IP-Adresse. Das Formular wird an unseren Webspace bei der ALL-INKL.COM – Neue Medien Münnich, Hauptstraße 68, 02742 Friedersdorf, übermittelt, der die Daten in unserem Auftrag verarbeitet und die E-Mail versendet. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (Zusendung des Codes auf deine Anfrage), für den Missbrauchsschutz Art. 6 Abs. 1 lit. f DSGVO.</p>
<p id="werbung"><strong>Neuigkeiten und Angebote per E-Mail:</strong> Der Freischaltcode kostet kein Geld. Als Gegenleistung willigst du ein, dass wir dir gelegentlich Neuigkeiten und Angebote zu Stem Session und unseren anderen Apps per E-Mail schicken. Dafür verwenden wir deinen Namen, deine E-Mail-Adresse und deine Sprache. Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO, § 7 Abs. 2 UWG). Du kannst sie jederzeit mit Wirkung für die Zukunft widerrufen, über den Abmeldelink in unseren E-Mails oder formlos an apps@amrichtigenplatz.de. Dein Code bleibt dann gültig. Als Nachweis speichern wir Zeitpunkt und Wortlaut deiner Einwilligung und eines Widerrufs, nach einem Widerruf bis zum Ende des dritten Kalenderjahres danach (Art. 6 Abs. 1 lit. f DSGVO). Wer seinen Code vor der Einführung dieser Einwilligung geholt hat, bekommt ohne eigene Zustimmung keine Werbung.</p>
""",
  "en": """<p id="lizenz"><strong>Activation code via form (Stem Session):</strong> If you request an activation code on the Stem Session page, we process your first and last name and your email address. You first receive an email with a confirmation link that is valid for 7 days; if you don't confirm, we delete your request once it has expired. After you confirm, we create your personal code (it contains your name and email address), send it to you by email and store name, email address and code so we can resend the code if needed. We keep these details for as long as we offer the app, or until you ask us to delete them. To protect against abuse we also store a non-reversible hash of your IP address for at most 24 hours. The form is sent to our web space at ALL-INKL.COM – Neue Medien Münnich, Hauptstraße 68, 02742 Friedersdorf, Germany, which processes the data on our behalf and sends the email. The legal basis is Art. 6(1)(b) GDPR (sending the code at your request) and, for abuse protection, Art. 6(1)(f) GDPR.</p>
<p id="werbung"><strong>News and offers by email:</strong> The activation code costs no money. In return, you consent to us occasionally emailing you news and offers about Stem Session and our other apps. For this we use your name, email address and language. The legal basis is your consent (Art. 6(1)(a) GDPR, Section 7(2) of the German Unfair Competition Act). You can withdraw it at any time with effect for the future, using the unsubscribe link in our emails or by writing to apps@amrichtigenplatz.de. Your code will remain valid. As proof we store the time and wording of your consent and of any withdrawal; after a withdrawal until the end of the third calendar year that follows (Art. 6(1)(f) GDPR). Anyone who got their code before this consent was introduced will not receive advertising without giving their own consent.</p>
""",
}

LB = {
  "de": {"title": "Installieren und freischalten", "privacy": "Hinweise zum Datenschutz"},
  "en": {"title": "Install and activate", "privacy": "Privacy information"},
}

def license_box(a, lang, R):
    """Kasten „Freischaltcode“ für fertige Apps mit "license_form" (die Beta-Fassung steckt in beta_box)."""
    if not a.get("license_form") or not a.get("download") or beta_download(a):
        return ""
    s = a.get("license_steps", {}).get(lang, [])
    steps = "<ol>" + "".join(f"<li>{e(x)}</li>" for x in s) + "</ol>" if s else ""
    text = f'<p>{e(a["license_text"][lang])}</p>' if a.get("license_text") else ""
    return f"""
<section class="wrap">
  <div class="beta" id="freischaltcode">
    <h2>{LB[lang]['title']}</h2>
    {text}
    {steps}
    {license_form(a, lang, R)}
    <p class="dl-note">{e(SITE['email'])} · <a href="{R(PATHS['privacy'][lang])}#lizenz">{LB[lang]['privacy']}</a></p>
  </div>
</section>"""

def beta_box(a, lang, R):
    t = T[lang]
    if beta_download(a):
        # eigene Schritte/Knopftext pro App möglich (z. B. Freischaltcode bei Stem Session)
        steps = "".join(f"<li>{e(x)}</li>" for x in a.get("beta_dl_steps", {}).get(lang, t["beta_dl_steps"]))
        return f"""
<section class="wrap">
  <div class="beta" id="beta">
    <h2>{t['beta_dl_title']}</h2>
    <p>{e(t['beta_dl_text'].format(app=nm(a, lang)))}</p>
    <ol>{steps}</ol>
    {license_form(a, lang, R) if a.get("license_form") else f'<p><a class="btn" href="{e(beta_mailto(a, lang))}">{e(a.get("beta_mail_label", {}).get(lang, t["beta_mail"]))}</a></p>'}
    <p class="dl-note">{e(SITE['email'])} · <a href="{R(PATHS['privacy'][lang])}#beta">{t['beta_privacy']}</a></p>
  </div>
</section>"""
    tf = a.get("testflight_url")
    direct = a.get("beta_direct") and not tf  # Beta per Download-Link statt TestFlight
    steps = "".join(f"<li>{e(x.format(dev=devices(a, lang)))}</li>" for x in t["tf_steps" if tf else ("bd_steps" if direct else "beta_steps")])
    btn = (f'<a class="btn" href="{e(tf)}">{APPLE_SVG}{t["tf_btn"]}</a>' if tf
           else f'<a class="btn" href="{e(beta_mailto(a, lang))}">{t["beta_mail"]}</a>')
    return f"""
<section class="wrap">
  <div class="beta" id="beta">
    <h2>{t['beta_title']}</h2>
    <p>{e(t['bd_text' if direct else 'beta_text'].format(app=nm(a, lang)))}{'' if direct else ' ' + e((a.get('beta_thanks') or {}).get(lang) or t['beta_thanks'])}</p>
    <ol>{steps}</ol>
    <p>{btn}</p>
    <p class="dl-note">{e(SITE['email'])} · <a href="{R(PATHS['privacy'][lang])}#beta">{t['beta_privacy']}</a></p>
  </div>
</section>"""

# ---------------------------------------------------------------- Ratgeber
def load_guides():
    d = ROOT / "ratgeber"
    gs = [json.loads(f.read_text()) for f in sorted(d.glob("*.json"))] if d.exists() else []
    return sorted(gs, key=lambda g: g.get("order", 99))

def build_guides_index(guides, apps, lang):
    t = T[lang]; path = PATHS["guides"][lang]; R = lambda p: rel(path, p)
    other = "en" if lang == "de" else "de"
    byslug = {a["slug"]: a for a in apps}
    cards = []
    for g in guides:
        a = byslug.get(g.get("app"))
        icon = f'<img class="icon" src="{R("assets/apps/" + a["slug"] + "/icon-256.webp")}" alt="" width="96" height="96">' if a else ""
        cards.append(f"""
  <a class="card" href="{R(guide_path(g, lang))}">
    {icon}
    <div class="card-body">
      <h3>{e(g[lang]['title'])}</h3>
      <p>{e(g[lang]['teaser'])}</p>
      <div class="meta">{t['read_more']} →</div>
    </div>
  </a>""")
    body = f"""
<section class="wrap guides">
  <h1>{t['guides_title']}</h1>
  <p class="lead">{t['guides_lead']}</p>
  <div class="grid">{''.join(cards)}
  </div>
</section>"""
    page(path, lang, f"{t['guides_title']} – amrichtigenplatz", body, PATHS["guides"][other], t["guides_lead"])

def build_guide(g, apps, lang):
    t = T[lang]; G = g[lang]; path = guide_path(g, lang); R = lambda p: rel(path, p)
    other = "en" if lang == "de" else "de"
    a = next((x for x in apps if x["slug"] == g.get("app")), None)
    cta = ""
    if a:
        cta = f"""
<aside class="guide-cta">
  <a href="{R(app_path(a['slug'], lang))}"><img class="icon" src="{R('assets/apps/' + a['slug'] + '/icon-256.webp')}" alt="" width="84" height="84"></a>
  <div>
    <p class="cat">{t['guide_cta']}</p>
    <h2><a href="{R(app_path(a['slug'], lang))}">{e(nm(a, lang))}</a></h2>
    <p>{e(a[lang]['promo'])}</p>
    {store_button(a, lang, R, "ratgeber")}
  </div>
</aside>"""
    body = f"""
<article class="wrap prose guide">
  <p class="cat"><a href="{R(PATHS['guides'][lang])}">{t['guides_title']}</a></p>
  <h1>{e(G['title'])}</h1>
  <p class="lead">{e(G['description'])}</p>
  {G['html']}
  {cta}
</article>"""
    page(path, lang, f"{G['title']} – amrichtigenplatz", body, guide_path(g, other), G["description"])

# ---------------------------------------------------------------- Seiten
def build_home(apps, lang):
    t = T[lang]; path = PATHS["home"][lang]; R = lambda p: rel(path, p)
    def card(a):
        L = a[lang]; ap = app_path(a["slug"], lang)
        badge = (f'<span class="badge">{t["beta_badge"]}</span>' if beta_download(a)
                 else "" if released(a) else f'<span class="badge">{t["soon"]}</span>')
        return f"""
  <a class="card" href="{R(ap)}">
    <img class="icon" src="{R('assets/apps/' + a['slug'] + '/icon-256.webp')}" alt="" width="96" height="96">
    <div class="card-body">
      <h3>{e(nm(a, lang))}</h3>
      <p>{e(L['subtitle'])}</p>
      <div class="meta">{platforms(a, lang)} {badge}</div>
    </div>
  </a>"""
    cats = CAT_ORDER + sorted({a["category"] for a in apps} - set(CAT_ORDER))
    groups = []
    for c in cats:
        ca = [a for a in apps if a["category"] == c]
        if not ca:
            continue
        ca.sort(key=lambda a: (not released(a), a.get("order", 99), a["name"]))
        groups.append(f'<h3 class="cat-head">{t["cat"].get(c, c)}</h3>\n  <div class="grid">{"".join(card(a) for a in ca)}\n  </div>')
    body = f"""
<section class="hero">
  <div class="wrap hero-in">
    <img class="hero-logo" src="{R('static/logo.png')}" alt="Logo amrichtigenplatz" width="150" height="169">
    <div>
      <p class="eyebrow">{t['tagline']}</p>
      <h1>{t['hero_title']}</h1>
      <p class="lead">{t['hero_text']}</p>
    </div>
  </div>
</section>
<section class="wrap" id="apps">
  <h2>{t['our_apps']}</h2>
  {chr(10).join(groups)}
</section>"""
    page(path, lang, f"amrichtigenplatz – {t['tagline']}", body, PATHS["home"]["en" if lang == "de" else "de"])

def build_app(a, lang):
    t = T[lang]; L = a[lang]; slug = a["slug"]
    path = app_path(slug, lang); R = lambda p: rel(path, p)
    other = "en" if lang == "de" else "de"
    shots = ""
    own = a.get("screens_label", {})  # optional eigene Überschriften je Art, z. B. für eine Web-App
    for kind, label, cls in [("mac", own.get("mac", {}).get(lang, t["screens_mac"]), "shots-mac"), ("iphone", own.get("iphone", {}).get(lang, t["screens_iphone"]), "shots-phone")]:
        names = a.get("screenshots", {}).get(kind, [])
        if not names: continue
        imgs = "".join(
            f'<img src="{R(f"assets/apps/{slug}/{lang}-{n}.webp")}" alt="{e(nm(a, lang))} – {label}" loading="lazy" width="{SIZES[(slug, lang, n)][0]}" height="{SIZES[(slug, lang, n)][1]}">'
            for n in names)
        shots += f'<h2>{label}</h2><div class="shots {cls}">{imgs}</div>'
    price = f'<div class="facts-row"><span>{t["price"]}</span><span>{e(a["price"][lang] if isinstance(a.get("price"), dict) else a["price"])}</span></div>' if a.get("price") else ""
    dl = a.get("download")
    dl_facts = (f'<div class="facts-row"><span>{t["version"]}</span><span>{e(dl["version"])}</span></div>'
                f'<div class="facts-row"><span>{t["requires"]}</span><span>{e(dl["requires"][lang])}</span></div>') if dl else ""
    for x in a.get("extra_downloads", []):
        dl_facts += f'<div class="facts-row"><span>{e(x["label"][lang])}</span><span>{e(x["version"])} · {e(x["requires"][lang])}</span></div>'
    body = f"""
<section class="app-hero">
  <div class="wrap app-hero-in">
    <img class="icon-big" src="{R(f'assets/apps/{slug}/icon-512.webp')}" alt="" width="160" height="160">
    <div>
      <div class="cat">{t['cat'].get(a['category'], '')}</div>
      <h1>{e(nm(a, lang))}</h1>
      <p class="subtitle">{e(L['subtitle'])}</p>
      <p class="lead">{e(L['promo'])}</p>
      {store_button(a, lang, R)}
    </div>
  </div>
</section>{beta_box(a, lang, R) if (beta_open(a) or beta_download(a)) else ""}{license_box(a, lang, R)}{extra_boxes(a, lang, R)}
<section class="wrap">
  {shots}
  <div class="cols">
    <article class="desc">
      <h2>{t['about_app']}</h2>
      {desc_to_html(L['description'])}{press_links(a, lang)}
    </article>
    <aside class="facts">
      <div class="facts-row"><span>{t['available_for']}</span><span>{platforms(a, lang)}</span></div>
      {price}
      {dl_facts}
      <div class="facts-row"><span>{t['help']}</span><span><a href="{R(PATHS['support'][lang])}">{t['support']}</a></span></div>
      <div class="facts-row"><span>{t['privacy']}</span><span><a href="{R(app_privacy_path(slug, lang))}">{t['app_privacy']}</a></span></div>
    </aside>
  </div>
</section>"""
    page(path, lang, f"{nm(a, lang)} – {L['subtitle']}", body, app_path(slug, other), L["promo"])

def build_app_privacy(a, lang):
    t = T[lang]; L = a[lang]; slug = a["slug"]
    path = app_privacy_path(slug, lang); R = lambda p: rel(path, p)
    other = "en" if lang == "de" else "de"
    h1 = f"Datenschutzerklärung für „{nm(a, lang)}“" if lang == "de" else f"Privacy Policy for “{nm(a, lang)}”"
    contact_h = "Verantwortlich und Kontakt" if lang == "de" else "Controller and contact"
    more = ("Allgemeine Hinweise zu deinen Rechten findest du in der " if lang == "de" else "General information about your rights can be found in our ")
    body = f"""
<section class="wrap prose">
  <p class="back"><a href="{R(app_path(slug, lang))}">← {e(nm(a, lang))}</a></p>
  <h1>{e(h1)}</h1>
  <p class="muted">{t['updated']}: {e(a.get('privacy_updated', SITE['privacy_updated'])[lang])}</p>
  {L['privacy_html']}
  <h2>{contact_h}</h2>
  <p>{contact_block(lang)}</p>
  <p>{more}<a href="{R(PATHS['privacy'][lang])}">{t['privacy'] if lang == 'de' else 'privacy policy'}</a>.</p>
</section>"""
    page(path, lang, f"{h1} – amrichtigenplatz", body, app_privacy_path(slug, other))

def contact_block(lang):
    return (f"{e(SITE['company'])}<br>{e(SITE['street'])}<br>{e(SITE['city'])}<br>"
            f"{'E-Mail' if lang == 'de' else 'Email'}: <a href=\"mailto:{SITE['email']}\">{SITE['email']}</a>")

def build_static_page(key, lang, title, html_body):
    path = PATHS[key][lang]
    other = "en" if lang == "de" else "de"
    page(path, lang, f"{title} – amrichtigenplatz", f'<section class="wrap prose">\n<h1>{e(title)}</h1>\n{html_body}\n</section>', PATHS[key][other])

def build_support(apps, lang):
    s = SITE
    path = PATHS["support"][lang]; R = lambda p: rel(path, p)
    lis = "".join(f'<li><a href="{R(app_path(a["slug"], lang))}">{e(nm(a, lang))}</a></li>' for a in apps)
    if lang == "de":
        b = f"""<p>Du hast eine Frage zu einer unserer Apps, einen Fehler gefunden oder einen Verbesserungsvorschlag? Schreib uns – wir antworten in der Regel innerhalb von zwei Werktagen.</p>
<p class="mailbox"><a class="btn" href="mailto:{s['support_email']}">{s['support_email']}</a></p>
<h2>Damit wir schnell helfen können</h2>
<ul><li>Name der App und Versionsnummer</li><li>Gerät und System, z. B. „MacBook Air, macOS 26“ oder „iPhone 16, iOS 26“</li><li>Was du gemacht hast, was passiert ist und was du erwartet hättest</li><li>Gern einen Screenshot</li></ul>
<h2>Käufe und Erstattungen</h2>
<p>Käufe im App Store wickelt Apple ab. Eine Erstattung kannst du direkt bei Apple unter <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> beantragen.</p>
<h2>Apps</h2><ul>{lis}</ul>
<h2>Anschrift</h2><p>{contact_block('de')}<br>Telefon: {e(s['phone'])}</p>"""
        build_static_page("support", "de", "Support", b)
    else:
        b = f"""<p>Have a question about one of our apps, found a bug or have an idea for an improvement? Write to us – we usually reply within two business days.</p>
<p class="mailbox"><a class="btn" href="mailto:{s['support_email']}">{s['support_email']}</a></p>
<h2>To help us help you quickly</h2>
<ul><li>App name and version number</li><li>Device and system, e.g. “MacBook Air, macOS 26” or “iPhone 16, iOS 26”</li><li>What you did, what happened and what you expected</li><li>A screenshot, if possible</li></ul>
<h2>Purchases and refunds</h2>
<p>App Store purchases are handled by Apple. You can request a refund directly from Apple at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>
<h2>Apps</h2><ul>{lis}</ul>
<h2>Address</h2><p>{contact_block('en')}<br>Phone: {e(s['phone_intl'])}</p>"""
        build_static_page("support", "en", "Support", b)

def build_imprint(lang):
    s = SITE
    partners = ", ".join(s["partners"])
    if lang == "de":
        b = f"""<h2>Angaben gemäß § 5 DDG</h2>
<p>{e(s['company'])}<br>{e(s['street'])}<br>{e(s['city'])}<br>{e(s['country_de'])}</p>
<p><strong>Vertreten durch die Gesellschafter:</strong><br>{e(partners)}</p>
<h2>Kontakt</h2>
<p>Telefon: {e(s['phone'])}<br>E-Mail: <a href="mailto:{s['email']}">{s['email']}</a></p>
<h2>Umsatzsteuer-ID</h2>
<p>Umsatzsteuer-Identifikationsnummer gemäß § 27a Umsatzsteuergesetz:<br>{e(s['vat_id'])}</p>
<h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
<p>{e(s['responsible'])}<br>{e(s['street'])}<br>{e(s['city'])}</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<h2>Haftung für Links</h2>
<p>Diese Website enthält Links zu externen Websites Dritter, insbesondere zum App Store von Apple. Auf deren Inhalte haben wir keinen Einfluss; für sie ist der jeweilige Anbieter verantwortlich.</p>"""
        build_static_page("imprint", "de", "Impressum", b)
    else:
        b = f"""<h2>Information pursuant to Section 5 DDG (German Digital Services Act)</h2>
<p>{e(s['company'])}<br>{e(s['street'])}<br>{e(s['city'])}<br>{e(s['country_en'])}</p>
<p><strong>Represented by the partners:</strong><br>{e(partners)}</p>
<h2>Contact</h2>
<p>Phone: {e(s['phone_intl'])}<br>Email: <a href="mailto:{s['email']}">{s['email']}</a></p>
<h2>VAT ID</h2>
<p>VAT identification number pursuant to Section 27a of the German VAT Act:<br>{e(s['vat_id'])}</p>
<h2>Responsible for content pursuant to Section 18 (2) MStV</h2>
<p>{e(s['responsible'])}<br>{e(s['street'])}<br>{e(s['city'])}</p>
<h2>Consumer dispute resolution</h2>
<p>We are neither willing nor obliged to participate in dispute resolution proceedings before a consumer arbitration board.</p>
<p class="muted">The German version of this legal notice is authoritative.</p>"""
        build_static_page("imprint", "en", "Legal notice", b)

def build_privacy(apps, lang):
    lizform = any(a.get("license_form") for a in apps)
    s = SITE
    path = PATHS["privacy"][lang]; R = lambda p: rel(path, p)
    applinks = "".join(f'<li><a href="{R(app_privacy_path(a["slug"], lang))}">{e(nm(a, lang))}</a></li>' for a in apps)
    if lang == "de":
        b = f"""<p class="muted">Stand: {s['privacy_updated']['de']}</p>
<h2>1. Verantwortlicher</h2>
<p>{contact_block('de')}<br>Telefon: {e(s['phone'])}</p>
<h2>2. Kurz gesagt</h2>
<p>Diese Website verwendet keine Cookies, kein Tracking, keine Analysedienste und keine eingebundenen Schriftarten oder Inhalte von Drittanbietern. Personenbezogene Daten fallen nur beim technisch notwendigen Abruf der Seiten (Server-Logdateien) an und wenn du uns eine E-Mail schreibst, z. B. um dich als Beta-Tester anzumelden.</p>
<h2>3. Hosting und Server-Logdateien</h2>
<p>Die Website wird über GitHub Pages bereitgestellt, einen Dienst der GitHub B.V. (Prins Bernhardplein 200, 1097 JB Amsterdam, Niederlande) bzw. der GitHub, Inc. (88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA). Beim Aufruf der Seiten verarbeitet GitHub technisch notwendige Daten, insbesondere deine IP-Adresse, Datum und Uhrzeit des Abrufs, die aufgerufene Seite sowie Browser- und Systemangaben, um die Website auszuliefern und vor Missbrauch zu schützen.</p>
<p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt in einer sicheren und zuverlässigen Bereitstellung der Website. Dabei können Daten in die USA übermittelt werden. GitHub stützt solche Übermittlungen nach eigenen Angaben auf das EU-US Data Privacy Framework und Standardvertragsklauseln der EU-Kommission. Weitere Informationen: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<h2>4. Kontakt per E-Mail</h2>
<p>Wenn du uns per E-Mail kontaktierst, verarbeiten wir deine Angaben (E-Mail-Adresse, Name, Inhalt der Nachricht), um deine Anfrage zu beantworten. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO, soweit deine Anfrage einen Vertrag oder dessen Anbahnung betrifft, ansonsten Art. 6 Abs. 1 lit. f DSGVO. Wir löschen die Daten, wenn sie nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
<h2 id="beta">5. Anmeldung als Beta-Tester</h2>
<p>Wenn du dich per E-Mail als Beta-Tester meldest, verarbeiten wir deine E-Mail-Adresse, deinen Vornamen, die gewünschte App und dein Gerät. Wir nutzen diese Angaben, um dich über TestFlight zum Test einzuladen, mit dir über den Test zu kommunizieren und dir nach der Veröffentlichung die fertige App zukommen zu lassen. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (deine Teilnahme am Test auf deine Anfrage hin).</p>
<p>Für die Einladung geben wir deine E-Mail-Adresse und deinen Vornamen an Apple weiter (TestFlight, ein Dienst der Apple Distribution International Ltd., Hollyhill Industrial Estate, Hollyhill, Cork, Irland). Während des Tests übermittelt TestFlight uns nach den Bedingungen von Apple Informationen wie Absturzberichte, Gerätetyp, Systemversion sowie dein Feedback und deine Screenshots, wenn du sie absendest. Für die Verarbeitung durch Apple gilt die Datenschutzerklärung von Apple.</p>
<p>Bei Mac-Apps, die wir als Beta-Version direkt über diese Website zum Download anbieten, entfällt die Weitergabe an Apple; dein Feedback erhalten wir dann nur, wenn du es uns per E-Mail schickst.</p>
<p>Wir löschen deine Angaben, wenn der Test beendet ist und du die fertige App erhalten hast, oder früher, wenn du uns darum bittest. Du kannst die Teilnahme jederzeit beenden, z. B. per E-Mail an {s['email']} oder indem du die Beta-App in TestFlight entfernst.</p>
{LIZ["de"] if lizform else ""}
<h2>6. Links zum App Store</h2>
<p>Links zum App Store führen zu Angeboten der Apple Inc. bzw. Apple Distribution International Ltd. Erst wenn du einen solchen Link anklickst, werden Daten an Apple übermittelt. Für Käufe und Downloads im App Store gilt die Datenschutzerklärung von Apple.</p>
<p>Unsere Links zum App Store enthalten eine Kampagnenkennung. Apple zeigt uns damit nur zusammengefasst, wie viele Downloads über diese Website kommen. Einzelne Personen können wir nicht erkennen.</p>
<h2>7. Unsere Apps</h2>
<p>Für jede App gibt es eine eigene Datenschutzerklärung:</p>
<ul>{applinks}</ul>
<h2>8. Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch gegen Verarbeitungen auf Grundlage von Art. 6 Abs. 1 lit. f DSGVO (Art. 21). Wende dich dazu an die oben genannte Adresse.</p>
<p>Außerdem kannst du dich bei einer Datenschutz-Aufsichtsbehörde beschweren. Für uns zuständig ist das Bayerische Landesamt für Datenschutzaufsicht (BayLDA), Promenade 18, 91522 Ansbach.</p>"""
        build_static_page("privacy", "de", "Datenschutzerklärung", b)
    else:
        b = f"""<p class="muted">Last updated: {s['privacy_updated']['en']}</p>
<h2>1. Controller</h2>
<p>{contact_block('en')}<br>Phone: {e(s['phone_intl'])}</p>
<h2>2. In short</h2>
<p>This website uses no cookies, no tracking, no analytics and no fonts or content embedded from third parties. Personal data is only processed when pages are delivered (server log files) and when you send us an email, e.g. to sign up as a beta tester.</p>
<h2>3. Hosting and server log files</h2>
<p>This website is served via GitHub Pages, a service of GitHub B.V. (Prins Bernhardplein 200, 1097 JB Amsterdam, Netherlands) and GitHub, Inc. (88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA). When you visit, GitHub processes technically necessary data, in particular your IP address, date and time of access, the page requested and browser and system information, in order to deliver the website and protect it against abuse.</p>
<p>The legal basis is Art. 6(1)(f) GDPR; our legitimate interest is the secure and reliable provision of this website. Data may be transferred to the USA. According to GitHub, such transfers rely on the EU-US Data Privacy Framework and the EU Commission's Standard Contractual Clauses. More information: <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>.</p>
<h2>4. Contact by email</h2>
<p>If you email us, we process your details (email address, name, content of your message) to answer your request. The legal basis is Art. 6(1)(b) GDPR where your request relates to a contract or its preparation, otherwise Art. 6(1)(f) GDPR. We delete the data once it is no longer needed and no statutory retention obligations apply.</p>
<h2 id="beta">5. Beta tester sign-up</h2>
<p>If you sign up as a beta tester by email, we process your email address, first name, the app you want to test and your device. We use this to invite you to the test via TestFlight, to communicate with you about the test and to give you the finished app after release. The legal basis is Art. 6(1)(b) GDPR (your participation in the test at your request).</p>
<p>For the invitation we pass your email address and first name to Apple (TestFlight, a service of Apple Distribution International Ltd., Hollyhill Industrial Estate, Hollyhill, Cork, Ireland). During the test, under Apple's terms, TestFlight provides us with information such as crash reports, device type, system version, and your feedback and screenshots when you send them. Processing by Apple is subject to Apple's privacy policy.</p>
<p>For Mac apps that we offer as a beta download directly on this website, nothing is passed to Apple; we only receive your feedback if you email it to us.</p>
<p>We delete your details once the test has ended and you have received the finished app, or earlier if you ask us to. You can stop taking part at any time, e.g. by emailing {s['email']} or by removing the beta app in TestFlight.</p>
{LIZ["en"] if lizform else ""}
<h2>6. Links to the App Store</h2>
<p>Links to the App Store lead to services of Apple Inc. and Apple Distribution International Ltd. Data is only transferred to Apple once you click such a link. Purchases and downloads in the App Store are subject to Apple's privacy policy.</p>
<p>Our links to the App Store contain a campaign identifier. It lets Apple show us, in aggregated form only, how many downloads come from this website. We cannot identify individual people.</p>
<h2>7. Our apps</h2>
<p>Each app has its own privacy policy:</p>
<ul>{applinks}</ul>
<h2>8. Your rights</h2>
<p>You have the right of access (Art. 15 GDPR), rectification (Art. 16), erasure (Art. 17), restriction of processing (Art. 18), data portability (Art. 20) and to object to processing based on Art. 6(1)(f) GDPR (Art. 21). Please contact us at the address above.</p>
<p>You may also lodge a complaint with a data protection supervisory authority. The authority responsible for us is the Bavarian State Office for Data Protection Supervision (BayLDA), Promenade 18, 91522 Ansbach, Germany.</p>"""
        build_static_page("privacy", "en", "Privacy Policy", b)

# ---------------------------------------------------------------- Download-Statistik (intern)
STATS_PATH = "intern/downloads"

def build_aliases(a):
    """Alte Adressen ("aliases" in app.json) leiten auf die aktuelle App-Seite weiter, Sprungmarken bleiben erhalten."""
    for old in a.get("aliases", []):
        for lang in LANGS:
            for f in (app_path, app_privacy_path):
                src, dst = f(old, lang), f(a["slug"], lang)
                url = rel(src, dst)
                p = OUT / src / "index.html"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{e(nm(a, lang))}</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://{SITE['domain']}/{dst}">
<script>location.replace("{url}" + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0; url={url}"></noscript></head>
<body><p><a href="{url}">{e(nm(a, lang))}</a></p></body></html>
""")

def build_download_stats(apps):
    """Nicht verlinkte Seite: liest die Download-Zahlen der GitHub-Releases (keine Cookies, kein Tracking)."""
    repo = SITE.get("github_repo", "Lightshine1/amrichtigenplatz-website")
    names = {a["download"]["url"].split("/releases/download/")[1].split("/")[0].rsplit("-", 1)[0]: a["name"]
             for a in apps if a.get("download", {}).get("url")}
    for a in apps:
        for x in a.get("extra_downloads", []):
            if x.get("url"):
                names[x["url"].split("/releases/download/")[1].split("/")[0].rsplit("-", 1)[0]] = f'{a["name"]} ({x["label"]["de"]})'
    page = f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Downloads – intern</title>
<style>body{{font:16px/1.5 -apple-system,system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;color:#222;background:#fff}}
h1{{font-size:24px}}table{{border-collapse:collapse;width:100%;margin:16px 0}}td,th{{padding:8px 10px;border-bottom:1px solid #ddd;text-align:left}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}}tr.sum td{{font-weight:700}}small{{color:#666}}
@media (prefers-color-scheme:dark){{body{{background:#1c1c1e;color:#eee}}td,th{{border-color:#333}}small{{color:#999}}}}</style></head>
<body><h1>App-Downloads (kostenlos)</h1><p id="s">Lade Zahlen …</p><div id="out"></div>
<p><small>Quelle: GitHub-Releases von {repo}. Gezählt wird jeder Abruf der Datei (auch abgebrochene oder wiederholte Downloads und Bots); die Zahl ist also ein Richtwert. Keine Cookies, keine Besucherdaten.</small></p>
<script>
const NAMES = {json.dumps(names, ensure_ascii=False)};
fetch("https://api.github.com/repos/{repo}/releases?per_page=100").then(r => r.json()).then(rel => {{
  const apps = {{}};
  for (const r of rel) {{
    const slug = r.tag_name.replace(/-[^-]+$/, ""), ver = r.tag_name.slice(slug.length + 1);
    const n = r.assets.reduce((s, a) => s + a.download_count, 0);
    (apps[slug] = apps[slug] || []).push([ver, n, r.created_at.slice(0, 10)]);
  }}
  let html = "", total = 0;
  for (const slug of Object.keys(apps)) {{
    const rows = apps[slug], sum = rows.reduce((s, x) => s + x[1], 0); total += sum;
    html += `<h2>${{NAMES[slug] || slug}}</h2><table><tr><th>Version</th><th>seit</th><th class="n">Downloads</th></tr>` +
      rows.map(x => `<tr><td>${{x[0]}}</td><td>${{x[2]}}</td><td class="n">${{x[1]}}</td></tr>`).join("") +
      `<tr class="sum"><td>Gesamt</td><td></td><td class="n">${{sum}}</td></tr></table>`;
  }}
  document.getElementById("out").innerHTML = html;
  document.getElementById("s").textContent = "Alle Apps zusammen: " + total + " Downloads · Stand " + new Date().toLocaleString("de-DE");
}}).catch(() => document.getElementById("s").textContent = "Zahlen konnten nicht geladen werden (GitHub nicht erreichbar oder Abruflimit erreicht – später neu laden).");
</script></body></html>"""
    f = OUT / STATS_PATH / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(page)

# ---------------------------------------------------------------- Hauptprogramm
SIZES = {}

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT / "static")
    apps = load_apps()
    guides = load_guides()
    for a in apps:
        d = a["dir"]; slug = a["slug"]; dst = OUT / "assets" / "apps" / slug
        img(d / "icon.png", dst / "icon-256.webp", 256)
        img(d / "icon.png", dst / "icon-512.webp", 512)
        if a.get("download") and (d / a["download"]["file"]).exists():
            (OUT / "downloads").mkdir(exist_ok=True)
            shutil.copy2(d / a["download"]["file"], OUT / "downloads" / a["download"]["file"])
        for x in a.get("extra_downloads", []):
            if not x.get("url") and (d / x["file"]).exists():
                (OUT / "downloads").mkdir(exist_ok=True)
                shutil.copy2(d / x["file"], OUT / "downloads" / x["file"])
        for lang in LANGS:
            for kind, names in a.get("screenshots", {}).items():
                for n in names:
                    src = d / "screenshots" / f"{lang}-{n}.png"
                    if not src.exists():
                        src = d / "screenshots" / f"en-{n}.png"
                    SIZES[(slug, lang, n)] = img(src, dst / f"{lang}-{n}.webp", 1600 if kind == "mac" else 660)
    for lang in LANGS:
        build_home(apps, lang)
        build_support(apps, lang)
        build_imprint(lang)
        build_privacy(apps, lang)
        build_guides_index(guides, apps, lang)
        for g in guides:
            build_guide(g, apps, lang)
        for a in apps:
            build_app(a, lang)
            build_app_privacy(a, lang)
    for a in apps:
        build_aliases(a)
    build_download_stats(apps)
    # 404, CNAME, .nojekyll
    (OUT / "CNAME").write_text(SITE["domain"] + "\n")
    (OUT / ".nojekyll").write_text("")
    page_404 = (OUT / "index.html").read_text()
    (OUT / "404.html").write_text(page_404.replace('href="static/', 'href="/static/').replace('src="static/', 'src="/static/').replace('src="assets/', 'src="/assets/').replace('href="apps/', 'href="/apps/').replace('href="support/', 'href="/support/').replace('href="datenschutz/', 'href="/datenschutz/').replace('href="impressum/', 'href="/impressum/').replace('href="ratgeber/', 'href="/ratgeber/').replace('href="en/', 'href="/en/').replace('href="./', 'href="/'))
    # sitemap
    urls = []
    for lang in LANGS:
        urls += [PATHS[k][lang] for k in PATHS]
        for a in apps:
            urls += [app_path(a["slug"], lang), app_privacy_path(a["slug"], lang)]
        urls += [guide_path(g, lang) for g in guides]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>https://{SITE['domain']}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{SITE['domain']}/sitemap.xml\n")
    print(f"OK: {len(apps)} App(s), {len(urls)} Seiten → {OUT}")

if __name__ == "__main__":
    main()
