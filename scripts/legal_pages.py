"""Legal notice and privacy pages of All-Time Peak (internal review, 2026-12-09), German and English.
The provider's address is not written into this repository: the legal notice names the provider and links to the full
Impressum of Dreier Labs, where address and contact are kept. Usage: python3 scripts/legal_pages.py"""
import os

CSS = ("*{touch-action:manipulation}body{margin:0;background:#0b1830;color:#e8edf6;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}"
       "main{max-width:680px;margin:0 auto;padding:32px 20px 60px}h1{font-size:30px;margin:0 0 20px}h2{font-size:18px;margin:26px 0 6px}"
       "p,li{color:#c3cde0}a{color:#f2b630}.top{margin-bottom:24px;display:block}")

PAGES = {
    "impressum.html": ("de", "Impressum", "← Zurück zu AllTimePeak.com", "/?lang=de", [
        ("Anbieter", "AllTimePeak.com ist ein Projekt von Steve Dreier (Dreier Labs)."),
        ("Anschrift und Kontakt", 'Die Angaben nach § 5 DDG und § 18 Abs. 2 MStV (Anschrift, E-Mail, Verantwortlicher) stehen im '
                                  '<a href="https://dreierlabs.com/impressum.html">Impressum von Dreier Labs</a>. E-Mail: kontakt@dreierlabs.com'),
        ("Was diese Seite ist", "Ein unabhängiges, nichtkommerzielles Projekt. Keine Verbindung zu Verbänden, Ligen, Vereinen, "
                                "Sportlerinnen und Sportlern oder Datenanbietern; nicht gesponsert. Ein Ergebnis ist ein Modell, kein Beweis."),
        ("Daten und Rechte", "Die Wertungen beruhen auf frei zugänglichen Daten. Quellen und Lizenzen stehen unten auf jeder Bereichsseite (Sport, Wirtschaft, Geschichte). "
                             "Namen von Sportlerinnen und Sportlern, Ligen und Wettbewerben gehören ihren Inhabern; es werden keine Fotos, Logos oder Zitate verwendet."),
        ("Bilder und Logo", "Das Bild des Steinbocks auf dem Gipfel, die Bilder oben auf der Sport- und der Wirtschaftsseite und in ihren Vorschaubildern (Zielfoto im Gebirge, Bergkette) das Steinbock-Logo und die Goldmünzen der Sportarten und Länder sind KI-erzeugt (Google Gemini, 09.12.2026; Sternbilder Pokal und Kurve ergänzt mit Google Flow, 13.12.2026), ebenso die Bilder oben auf der Geschichts-, der Fragen- und der Bücherseite (Bergkette mit Sternkarte, Bergkette mit Sternbild Fragezeichen, Bergkette mit Sternbild offenes Buch; Google Flow, 13.12.2026). Das Bild oben auf der Spieleseite ist das Bild der Bücherseite ohne Buch, mit einem selbst gezeichneten Sternbild Steuerkreuz (15.12.2026). Die Goldmünzen der Geschichte (Sanduhr, Atom, Zirkel, Palette, Lorbeer mit Feder) sind aus einfachen Formen selbst gezeichnet (11.12.2026)."),
        ("Haftung für Links", "Für Inhalte verlinkter fremder Seiten sind deren Betreiber verantwortlich. Bei Bekanntwerden von Rechtsverstößen werden entsprechende Links entfernt."),
    ]),
    "en/legal.html": ("en", "Legal notice", "← Back to AllTimePeak.com", "/?lang=en", [
        ("Provider", "AllTimePeak.com is a project by Steve Dreier (Dreier Labs)."),
        ("Address and contact", 'The information required by Section 5 DDG and Section 18(2) MStV (address, email, person responsible) is in the '
                                '<a href="https://dreierlabs.com/impressum.html">legal notice of Dreier Labs</a>. Email: kontakt@dreierlabs.com'),
        ("What this site is", "An independent, non-commercial project. Not affiliated with any federation, league, club, athlete or data provider; "
                              "not sponsored. Every result is a model, not a proof."),
        ("Data and rights", "The rankings rest on openly available data. Sources and licences are listed at the foot of every area page (sport, economy, history). "
                            "Names of athletes, leagues and competitions belong to their owners; no photos, logos or quotes are used."),
        ("Pictures and logo", "The picture of the ibex on the summit, the pictures at the top of the sport and economy pages and in their share previews (photo finish in the mountains, mountain range) the ibex logo and the gold coins of the sports and countries are AI-generated (Google Gemini, 9 Dec 2026; constellations trophy and curve added with Google Flow, 13 Dec 2026), as are the pictures at the top of the history, questions and books pages (mountain range with star chart, mountain range with question-mark constellation, mountain range with open-book constellation; Google Flow, 13 Dec 2026). The picture at the top of the games page is the books picture without the book, with a direction-pad constellation drawn here (15 Dec 2026). The gold coins of the history area (hourglass, atom, compass, palette, laurel with quill) are drawn here from simple shapes (11 Dec 2026)."),
        ("Liability for links", "The operators of linked third-party sites are responsible for their content. Links will be removed once any legal violation becomes known."),
    ]),
    "datenschutz.html": ("de", "Datenschutz", "← Zurück zu AllTimePeak.com", "/?lang=de", [
        ("Verantwortlich", 'Steve Dreier (Dreier Labs). Anschrift und Kontakt stehen im <a href="/impressum">Impressum</a>.'),
        ("Kurz gesagt", "Diese Seite setzt keine Cookies, hat kein Konto und keine Anmeldung, betreibt kein Tracking und bindet keine Inhalte Dritter ein. "
                        "Schriften und alle Daten kommen vom eigenen Server."),
        ("Hosting und Server-Protokolle", "Die Seite wird über Cloudflare ausgeliefert (Cloudflare, Inc., 101 Townsend St., San Francisco, CA 94107, USA). "
                                          "Beim Aufruf verarbeitet Cloudflare technisch notwendige Daten: IP-Adresse, Zeitpunkt, aufgerufene Adresse, Browser-Kennung. "
                                          "Das dient der Auslieferung, der Sicherheit und der Abwehr von Angriffen (Art. 6 Abs. 1 lit. f DSGVO). Cloudflare arbeitet im Auftrag "
                                          "(Art. 28 DSGVO), kann Daten auch in den USA verarbeiten und ist nach dem EU-US Data Privacy Framework zertifiziert. "
                                          "Cloudflare zählt die Aufrufe auf seinen Servern zu zusammengefassten Zahlen; auf der Seite wird dafür kein Skript und kein Cookie gesetzt."),
        ("Im Browser gespeichert", "Die gewählte Sprache und die Ansicht (hell oder dunkel) liegen im lokalen Speicher deines Browsers, damit sie beim nächsten Besuch erhalten bleiben. Beim Duell des Tages liegen dort auch die Nummer des Tages und deine zehn Antworten."
                                   " Das wird nicht übertragen und lässt sich jederzeit über die Browser-Einstellungen löschen."),
        ("Teilen", "Die Teilen-Knöpfe sind einfache Links. Erst wenn du einen anklickst, öffnet sich WhatsApp oder LinkedIn mit dem Text und der Adresse, die du teilen willst; dort gelten deren Datenschutzregeln. Vorher wird von diesen Diensten nichts geladen. „Link kopieren“ legt Text und Adresse nur in deine Zwischenablage."),
        ("Fehler melden per E-Mail", "Die Seite hat kein Formular. Wer einen Fehler per E-Mail an kontakt@alltimepeak.com meldet, schickt Adresse und Inhalt der Nachricht; beides wird nur genutzt, um die Meldung zu prüfen und zu beantworten (Art. 6 Abs. 1 lit. f DSGVO), und gelöscht, wenn es dafür nicht mehr gebraucht wird."),
        ("Deine Rechte", "Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Widerspruch und Datenübertragbarkeit "
                         "sowie das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren."),
    ]),
    "en/privacy.html": ("en", "Privacy", "← Back to AllTimePeak.com", "/?lang=en", [
        ("Controller", 'Steve Dreier (Dreier Labs). Address and contact are in the <a href="/en/legal">legal notice</a>.'),
        ("In short", "This site sets no cookies, has no account and no sign-in, does no tracking and embeds no third-party content. "
                     "Fonts and all data come from its own server."),
        ("Hosting and server logs", "The site is delivered through Cloudflare (Cloudflare, Inc., 101 Townsend St., San Francisco, CA 94107, USA). "
                                    "On each request Cloudflare processes technically necessary data: IP address, time, requested address, browser identifier. "
                                    "This serves delivery, security and defence against attacks (Art. 6(1)(f) GDPR). Cloudflare acts as a processor (Art. 28 GDPR), "
                                    "may process data in the USA and is certified under the EU-US Data Privacy Framework. Cloudflare counts requests on its servers "
                                    "as aggregated figures; no script and no cookie is set on the page for this."),
        ("Stored in your browser", "The chosen language and view (light or dark) are kept in your browser's local storage so they stay for your next visit. For the duel of the day, the number of the day and your ten answers are kept there too. "
                                   "Nothing of this is transmitted, and you can delete it at any time in your browser settings."),
        ("Sharing", "The share buttons are plain links. Only when you click one does WhatsApp or LinkedIn open with the text and address you want to share; their privacy rules apply there. Nothing is loaded from these services before. \"Copy link\" only puts text and address on your clipboard."),
        ("Reporting errors by email", "The site has no form. Whoever reports an error by email to kontakt@alltimepeak.com sends their address and the message; both are used only to check and answer the report (Art. 6(1)(f) GDPR) and deleted when no longer needed for that."),
        ("Your rights", "You have the right of access, rectification, erasure, restriction of processing, objection and data portability, "
                        "and the right to lodge a complaint with a data protection supervisory authority."),
    ]),
}


def main():
    for path, (lang, title, back, href, parts) in PAGES.items():
        body = "".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in parts)
        html = (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<meta name="robots" content="noindex"><title>{title} · AllTimePeak.com</title><style>{CSS}</style></head>'
                f'<body><main><a class="top" href="{href}">{back}</a><h1>{title}</h1>{body}</main></body></html>\n')
        os.makedirs(os.path.dirname(f"site/{path}") or "site", exist_ok=True)
        open(f"site/{path}", "w", encoding="utf-8").write(html)
    # page for unknown addresses, both languages (served with status 404 via not_found_handling in wrangler.jsonc)
    nf = ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
          '<meta name="robots" content="noindex"><title>Seite nicht gefunden · AllTimePeak.com</title><link rel="icon" href="/favicon.ico">'
          f'<style>{CSS}main{{text-align:center;padding-top:18vh}}h1{{font-size:34px}}</style></head><body><main>'
          '<h1>Diese Seite gibt es nicht.</h1><p>Vielleicht hat sich die Adresse geändert.</p>'
          '<p><a href="/">Zur Startseite</a> · <a href="/sport/">Sport</a> · <a href="/economy/">Wirtschaft</a> · <a href="/history/">Geschichte</a></p>'
          '<h2 lang="en" style="margin-top:40px">This page does not exist.</h2><p lang="en"><a href="/?lang=en">Back to AllTimePeak.com</a></p>'
          '</main></body></html>\n')
    open("site/404.html", "w", encoding="utf-8").write(nf)
    print("legal pages:", ", ".join(PAGES), "+ 404.html")


if __name__ == "__main__":
    main()
