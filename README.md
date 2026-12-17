# lawdb · Datenschutz und künstliche Intelligenz

**[Online recherchieren](https://tech-law-tum.github.io/lawdb/)** · [SQLite herunterladen](https://tech-law-tum.github.io/lawdb/Datenschutz.sqlite) · [CSV herunterladen](https://tech-law-tum.github.io/lawdb/Datenschutz.csv) · [Offline-Ausgabe](https://github.com/tech-law-tum/lawdb/raw/refs/heads/main/Datenschutz.html)

Durchsuchbares Archiv zu Rechtsprechung, Rechtsakten und Empfehlungen mit Schwerpunkt Deutschland und EU. Die Website enthält den gesamten durchsuchbaren Bestand in einer HTML-Datei. Die Filter und die Suche laufen im Browser. Für die Nutzung sind kein Konto und kein Datenbankserver erforderlich.

**Ausgabe vom 15. Dezember 2026** · 745 Einträge · 955 unterschiedliche Quellenadressen · 33 thematische Gruppen

**Wöchentliche Aktualisierung** über Codex im Repository [tech-law-tum/lawdb](https://github.com/tech-law-tum/lawdb). [Ablauf und Sicherungen](AKTUALISIERUNG.md) · [Laufberichte](nachweise/laeufe/). Die folgenden Bestandszahlen beziehen sich auf die Ausgabe vom 15. Dezember 2026. Die [Online-Suche](https://tech-law-tum.github.io/lawdb/) zeigt die jeweils aktuellen Zahlen.

Bei jeder Aktualisierung des Hauptzweigs prüft [GitHub Actions](https://github.com/tech-law-tum/lawdb/actions/workflows/lawdb.yml) die Quelldaten, die drei Ausgaben und die öffentliche Website. Die automatisierte Sichtung der amtlichen DSK- und EDSA-Verzeichnisse läuft sonntags vor der inhaltlichen Prüfung.

## Sofort suchen

Die [Online-Suche](https://tech-law-tum.github.io/lawdb/) direkt aufrufen. Über „Offline-Suche speichern“ am Seitenende lässt sich eine eigenständige Kopie sichern. Die gespeicherte Datei per Doppelklick im Browser öffnen. Für aktuelle Inhalte die Website neu laden oder erneut herunterladen.

- Mit der Taste `/` ins Suchfeld springen. Eingaben wie `Schrems II`, `C-311/18`, `Auskunft EuGH` oder `Art. 15 DSGVO` ausprobieren.
- Für Gerichtsentscheidungen über KI zuerst **KI gesamt**, dann **KI-Bezug → Direkt** und **Bereich → Rechtsprechung** wählen. Über die obere Leiste lässt sich stattdessen ein einzelnes KI-Rechtsgebiet öffnen. Alle Zahlen der Leiste beziehen sich auf den Gesamtbestand. Die Trefferzahl berücksichtigt die aktiven Filter.
- Bereich, Rechtsraum, Dokumentart, Instanz, Thema, DSGVO-Artikel und Jahr lassen sich kombinieren. Die Artikelauswahl verwendet die ausdrücklich hinterlegten Normbezüge.
- Ein Klick auf den Titel öffnet die Details mit Normen, Kennungen, Hinweisen und Zusatzquellen. Ein Klick auf ein Schlagwort filtert die Liste.
- Unter **Zusammenhänge** stehen ausgewählte Dokumentgruppen zur Verfügung. Für die zeitliche Entwicklung „Älteste zuerst“ wählen. Ein Themenlink in der Detailansicht öffnet die Gruppe direkt in dieser Reihenfolge und setzt die anderen Filter zurück.
- **CSV** speichert alle gefilterten Treffer, einschließlich der weiteren Ergebnisseiten. [Datenschutz.csv](Datenschutz.csv) enthält den Gesamtbestand in UTF-8 mit BOM und Semikolon als Trennzeichen. In Tabellenprogrammen sollten die Spalten Datum und Kennung als Text eingelesen werden.

[Datenschutz.sqlite](Datenschutz.sqlite) ist eine vollständige SQLite-Datenbank. Die Ansicht `register` enthält alle Pflichtfelder nebeneinander, einschließlich Tags und Zusammenfassungen. Suche, CSV und SQLite werden aus demselben Datenbestand erzeugt.

## KI-Recherche

**163 Dokumente** sind für die KI-Recherche eingeordnet. Davon behandeln 90 KI unmittelbar. 73 liefern allgemeinere Grundlagen, etwa zur Zweckbestimmung medizinischer Software, zu Beweisfragen bei einem Produktfehler oder zu automatisierten Einzelentscheidungen. Die KI-Auswahl enthält 27 gerichtliche Entscheidungen, davon 13 mit direktem Bezug. Eine Quelle kann mehrere Themen abdecken. Die Einstufung „Direkt“ bezieht sich auf das Dokument insgesamt und sagt nichts über seine Verbindlichkeit aus.

| Rechtsgebiet | Direkt | Grundlage | Beispiele für die Recherche |
|---|---:|---:|---|
| Produkthaftung | 9 | 13 | ProdHaftG, Softwareupdates, Fehler, Schadensursache, Produktsicherheit |
| Betreiberhaftung | 5 | 0 | Chatbot-Antworten und falsche KI-Suchübersichten |
| Datenschutz | 57 | 29 | Modelltraining, Web-Scraping, Auskunft, Scoring, Gesundheitsdaten |
| Datenwirtschaft | 28 | 22 | Data Act, EHDS, Text und Data Mining, Rechte an Trainingsdaten |
| Medizinprodukte (MDR) | 15 | 27 | Zweckbestimmung, Softwareklassifizierung, klinische Bewertung |
| In-vitro-Diagnostika (IVDR) | 12 | 25 | Leistungsbewertung, Diagnosesoftware, Risikoklasse |
| KI-Verordnung | 31 | 0 | Hochrisiko-KI, Transparenz, KI-Kompetenz, Marktüberwachung |

Die Suche nach `MDCG 2025-6` führt zur gemeinsamen Orientierung zu MDR, IVDR und KI-Verordnung. Für Projekte mit Gesundheitsdaten unter „Zusammenhänge“ die Gruppe „Gesundheitsdaten für KI und medizinische Forschung“ auswählen. Die Gruppe „Produkthaftung – Software und Übergang zum neuen Recht“ verknüpft Fassungen, Berichtigungen und Rechtsprechung. Die fünf Fälle zur Verantwortung für KI-Auskünfte stehen unter **Betreiberhaftung**.

## Umfang dieser Ausgabe

| Bereich | Anzahl | Inhalt |
|---|---:|---|
| Aufsicht und Orientierung | 401 | Stellungnahmen, Leitlinien, Empfehlungen, Entschließungen, Kurzpapiere, Beschlüsse und Praxishilfen |
| Rechtsprechung | 194 | 114 Urteile des EuGH, 13 Entscheidungen des EuG und 67 deutscher Gerichte |
| Rechtsakte | 117 | 69 Einträge aus der EU und 48 aus Deutschland einschließlich amtlicher Berichtigungen und gesondert gekennzeichneter Gesetzgebungsvorschläge |
| Aufsichtsmaßnahmen | 21 | Bußgelder, Anordnungen und ausgewählte weitere Verfahren. Eine Falldarstellung kann mehrere Bescheide betreffen. |
| Verbindliche Aufsichtsbeschlüsse | 12 | Verbindliche Beschlüsse und Eilbeschlüsse des Europäischen Datenschutzausschusses |
| **Gesamt** | **745** | **93 Instanzbezeichnungen und 60 Dokumentarten** |

Der Schwerpunkt liegt auf Deutschland und der EU. Bei den Ländern sind alle 16 allgemeinen Landesdatenschutzgesetze sowie zwei sächsische Fachgesetze erfasst. Ergänzend enthält das Archiv Quellen aus Frankreich, Irland und den Niederlanden sowie fünf unverbindliche internationale Veröffentlichungen von WHO und IMDRF zur medizinischen KI. Die Auswahl der Gerichte, Einzelmaßnahmen, Rechtsakte und Empfehlungen ist nicht lückenlos.

### Abgleich der amtlichen Verzeichnisse

Je Tabellenzeile zählt die Zahl der gelisteten Verweise am 15.12.2026. Die ersten acht Zeilen beziehen sich auf PDF-Links im Hauptbereich der Datenschutzkonferenz (DSK), die übrigen auf Dokumentseiten des Europäischen Datenschutzausschusses (EDSA, englisch EDPB).

| Rubrik | Verweise | Im Bestand zugeordnet |
|---|---:|---:|
| [DSK – Stellungnahmen](https://www.datenschutzkonferenz-online.de/stellungnahmen.html) | 25 | 25 |
| [DSK – Beschlüsse](https://www.datenschutzkonferenz-online.de/beschluesse-dsk.html) | 60 | 60 |
| [DSK – Entschließungen](https://www.datenschutzkonferenz-online.de/entschliessungen.html) | 94 | 94 |
| [DSK – Kurzpapiere](https://www.datenschutzkonferenz-online.de/kurzpapiere.html) | 20 | 20 |
| [DSK – Orientierungshilfen](https://www.datenschutzkonferenz-online.de/orientierungshilfen.html) | 53 | 53 |
| [DSK – Anwendungshinweise](https://www.datenschutzkonferenz-online.de/anwendungshinweise.html) | 31 | 31 |
| [DSK – Düsseldorfer Kreis](https://www.datenschutzkonferenz-online.de/beschluesse-dk.html) | 4 | 4 |
| [DSK – Artikel-29-Gruppe](https://www.datenschutzkonferenz-online.de/wp29-leitlinien.html) | 11 | 11 |
| [EDSA – verbindliche Beschlüsse](https://www.edpb.europa.eu/documents_en?type%5Benforcement%5D=enforcement) | 12 | 12 |
| [EDSA – Leitlinien](https://www.edpb.europa.eu/documents_en?type%5Bguidance%7Cguideline%5D=guidance%7Cguideline) | 57 | 57 |
| [EDSA – Empfehlungen](https://www.edpb.europa.eu/documents_en?type%5Bguidance%7Crecommendation%5D=guidance%7Crecommendation) | 9 | 9 |
| [EDSA – Stellungnahmen zu allgemeinen Fragen](https://www.edpb.europa.eu/documents_en?type%5Bcompliance_instruments%7Copinion_board%7Cgeneral%5D=compliance_instruments%7Copinion_board%7Cgeneral) | 8 | 8 |
| **Summe** | **384** | **384** |

Die 384 Verweise entsprechen 379 unterschiedlichen Adressen. Jeder Verweis ist über eine Haupt- oder Zusatzquelle zugeordnet. Übersetzungen, Anlagen und Mehrfachlistungen wurden nach Möglichkeit gebündelt. So ergeben die 25 Links bei den Stellungnahmen 19 Stellungnahmen der DSK und fünf der Länderaufsichten. Die englische Fassung zum politischen Targeting liegt beim deutschen Original. Die Zuordnung zu einer Rubrik bedeutet keine automatische Urheberschaft der DSK.

Der [Verzeichnisnachweis](nachweise/verzeichnisse_2026-12-15.csv) enthält Positionen, Abrufdatum, URLs und SHA-256-Prüfsummen für 293 verschiedene PDF-Dateien. Die Datenbank speichert keine Kopien der vollständigen Originaldokumente. Die Prüfsummen erlauben einen späteren Vergleich auf Byteebene. Auch reine Format- oder Metadatenänderungen verändern eine Prüfsumme.

Weitere Ausgangsquellen sind [EUR-Lex](https://eur-lex.europa.eu/), [CURIA](https://curia.europa.eu/), [Gesetze im Internet](https://www.gesetze-im-internet.de/), die [Gesetzesübersicht der DSK](https://www.datenschutzkonferenz-online.de/gesetze.html), die [Angemessenheitsübersicht der Kommission](https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/adequacy-decisions_en), die Gerichte und die Aufsichtsbehörden selbst. Die konkrete Fundstelle steht im jeweiligen Datensatz.

## Einordnung und Grenzen

- Titel und Zusammenfassungen sind deutschsprachige redaktionelle Kurzfassungen. Sie dienen der Orientierung. Für eine rechtliche Bewertung sind Wortlaut, anwendbare Fassung und gegebenenfalls Folgeentscheidungen zu prüfen.
- Als Hauptquelle ist nach Möglichkeit das amtliche Dokument verlinkt. Teilweise wurde eine amtliche Pressemitteilung, eine Fallzusammenfassung oder ein amtlich indexierter Auszug ausgewertet. Einige Portale erfordern JavaScript oder eine zusätzliche Prüfung durch den Anbieter. Nicht alle verlinkten Texte wurden vollständig gelesen.
- Das Datum folgt je nach Dokument dem Urteil, Beschluss, Erlass, Bearbeitungsstand oder der amtlichen Veröffentlichung. Es ist kein allgemeines Inkrafttretensdatum. Bei Abweichungen zwischen Listen- und PDF-Datum erläutert ein Hinweis die Zuordnung, soweit festgestellt. Monats- und Jahresangaben bleiben erhalten, wenn der Tag fehlt.
- Bei Gesetzen kann der verlinkte konsolidierte Text spätere Änderungen enthalten. Bei Mecklenburg-Vorpommern und Niedersachsen führen die Hauptquellen auf Ausgangsfassungen. Die Registrierung eines Entwurfs sagt nichts über seinen späteren Erlass aus.
- Die Rubrik **Aufsicht und Orientierung** enthält auch historische Positionen und Konsultationsfassungen. Ein leeres Statusfeld bedeutet, dass kein Status dokumentiert wurde. Es bestätigt weder Gültigkeit noch Rechtskraft. Bei Bußgeldern ist zwischen Verhängung, späterer gerichtlicher Entscheidung und endgültiger Zahlung zu unterscheiden.
- Die Zusammenhänge sind redaktionell gewählte Gruppen. Sie drücken allein keine Rechtswirkung zwischen zwei Dokumenten aus. Ebenso sind die Normbezüge eine Auswahl.
- Im KI-Bereich sind auch Dokumente aus extern bereitgestellten Gerichtsabschriften und ergänzende Angaben zum Verfahrensstand enthalten. Die jeweilige Quellenlage ist im Hinweis oder über die Zusatzquellen ersichtlich. Die Prüfungen der zwölf Verzeichnisse belegen ausschließlich die dort bezeichneten Rubriken und den angegebenen Zeitpunkt.

## Mit SQLite arbeiten

Das [Schema](schema.sql) trennt die Stammdaten in `dokumente` von `dokument_tags`, `dokument_normen`, `dsgvo_bezug`, `weitere_quellen` und `zusammenhaenge`. Der FTS5-Index `volltext` durchsucht unter anderem Titel, Kurzfassung, Kennungen, Tags und Normen. Die Ansichten `register`, `quellen`, `bestand` und `abdeckung` vereinfachen Auswertungen.

`ki_register` enthält ausschließlich die KI-Auswahl. `ki_rechtsgebiete` verknüpft jedes Dokument mit allen passenden Themen. Mit `sqlite3 -readonly Datenschutz.sqlite` im Projektordner eine Sitzung starten. Die folgenden Abfragen zeigen typische Recherchen.

```sql
SELECT datum, instanz, kennung, titel, ki_relevanz, quelle
FROM ki_register
WHERE ki_bezug = 'Direkt' AND bereich = 'Rechtsprechung'
ORDER BY datum DESC;

SELECT d.datum, d.titel, d.ki_bezug, d.ki_relevanz, d.quelle
FROM ki_register d JOIN ki_rechtsgebiete k ON k.dokument_id = d.id
WHERE k.rechtsgebiet = 'IVDR'
ORDER BY d.datum DESC;

SELECT datum, instanz, titel, tags, zusammenfassung, quelle
FROM register
WHERE instanz = 'DSK' AND art = 'Stellungnahme'
ORDER BY datum DESC;

SELECT d.datum, d.instanz, d.kennung, d.titel, d.quelle
FROM dokumente d JOIN dsgvo_bezug b ON b.dokument_id = d.id
WHERE b.artikel = 15 AND d.bereich = 'Rechtsprechung'
ORDER BY d.datum DESC;

SELECT d.titel, d.datum, d.quelle
FROM volltext JOIN dokumente d ON d.id = volltext.id
WHERE volltext MATCH 'scoring AND bonität*'
ORDER BY rank;

SELECT datum, rubrik, verweise, zugeordnet, verweise - zugeordnet AS offen
FROM abdeckung ORDER BY datum DESC, rubrik;
```

## Pflege und Reproduktion

Der lokale Aufbau benötigt Python ab 3.9 mit SQLite und FTS5. Die Suche im Browser funktioniert ohne Python. Für die automatisierte Pflege gilt die [Anleitung zur Aktualisierung](AKTUALISIERUNG.md). Der dort beschriebene Import erzeugt eine Sicherung. Der folgende manuelle Neuaufbau mit `bauen` erzeugt keine Sicherung.

```sh
python3 register.py suchen "SCHUFA Scoring" --limit 5
python3 register.py pruefen
python3 -B -m unittest discover -s tests -v
python3 register.py bauen
```

**Dauerhafte Änderungen im Zweig `main` unter `daten/` pflegen.** Der Aufbau ersetzt die drei Ausgabedateien im Zielordner und überschreibt darin vorgenommene Direktänderungen. Für einen separaten Testlauf ist `python3 register.py bauen --ziel "$(mktemp -d)"` möglich. `python3 -B werkzeuge/website.py` prüft die Ausgaben gegen den Quellbestand. GitHub Pages verwendet die daraus freigegebenen Dateien auf `gh-pages`.

Neue Fälle können in einer eigenen UTF-8-Datei `daten/ergaenzungen.jsonl` ergänzt werden. Pro Zeile steht ein vollständiges JSON-Objekt. Als Vorlage eignet sich eine einzelne Zeile der [deutschen Gerichtsentscheidungen](daten/de_gerichte.jsonl).

| Feld | Inhalt |
|---|---|
| `titel`, `datum`, `raum` | Kurztitel, ISO-Datum YYYY-MM-DD oder mit geringerer Genauigkeit YYYY-MM bzw. YYYY, Rechtsraum wie DE, EU, FR, IE, NL oder INT |
| `bereich`, `art`, `instanz` | Bei neuen Dateien Bereich explizit setzen. Die fünf Bereiche stehen oben. Dokumentart und entscheidende oder herausgebende Stelle sind Pflichtangaben. |
| `quelle`, `zusammenfassung`, `tags` | Eindeutige HTTPS-Adresse, eigene Zusammenfassung und mindestens ein Schlagwort als JSON-Array |
| `normen`, `weitere_quellen` | Optionale Arrays. Für den DSGVO-Filter jede Norm separat angeben, etwa `Art. 15 Abs. 1 DSGVO`. |
| `kennung`, `ecli`, `celex` | Aktenzeichen oder Dokumentnummer und, soweit nachweisbar, europäische Identifikatoren |
| `status`, `hinweis`, `verzeichnis` | Optionaler Fassungs- oder Verfahrensstand, Quellenhinweis und URL der zugehörigen Übersicht |
| `ki_bezug`, `ki_felder`, `ki_relevanz` | Bei KI alle drei Pflicht. `Direkt` oder `Grundlage`, Liste der passenden Gebiete aus `Produkthaftung`, `Betreiberhaftung`, `Datenschutz`, `Datenwirtschaft`, `MDR`, `IVDR`, `KI-Verordnung` und eine eigenständige Erläuterung zur Anwendbarkeit. |
| `datenstand` | Bei Ergänzungen das tatsächliche Erfassungsdatum als YYYY-MM-DD angeben. Ohne Angabe gilt der ursprüngliche Stichtag 2026-12-15. |

Die ID entspricht den ersten 16 Hexzeichen der SHA-256-Prüfsumme der Haupt-URL. Nach einer Änderung dieser URL auch Referenzen in [zusammenhaenge.json](daten/zusammenhaenge.json) anpassen. Die Prüfung meldet doppelte Hauptquellen, ECLI und CELEX, fehlende Pflichtfelder, ungültige Datumsangaben und fehlerhafte Gruppenzuordnungen.

### Verzeichnisse erneut abgleichen

Das optionale Werkzeug für DSK und EDSA benötigt Internet, `curl` und `beautifulsoup4`. Die Abhängigkeit ist in [werkzeuge/requirements.txt](werkzeuge/requirements.txt) verzeichnet. Das Werkzeug liest dieselben zwölf Rubriken und gibt unbekannte Verweise zur redaktionellen Prüfung als JSONL aus.

```sh
python3 werkzeuge/quellencheck.py > neue_fundstellen.jsonl
python3 werkzeuge/quellencheck.py --verzeichnis stellungnahmen beschluesse-dsk --pdf-vergleichen
```

Die zweite Variante lädt bekannte DSK-PDFs der ausgewählten Rubriken erneut und meldet veränderte Prüfsummen. Ohne `--verzeichnis` werden alle zwölf Register abgefragt. Für den aktuellen Stand keinen früheren HTML-Cache wiederverwenden. Bei geänderter Seitenstruktur oder Abruffehlern die Meldungen und den Rückgabecode beachten. Die Prüfung erkennt neue URLs und optional geänderte DSK-PDFs. Löschungen, Änderungen der EDSA-Dokumente unter derselben Adresse sowie neue Gesetze und Urteile benötigen einen separaten Abgleich. Neue Fundstellen bleiben bis zur inhaltlichen Prüfung außerhalb der Datenbank.
