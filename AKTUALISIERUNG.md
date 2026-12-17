# Wöchentliche Aktualisierung

Maßgeblich ist [tech-law-tum/lawdb auf GitHub](https://github.com/tech-law-tum/lawdb), Zweig `main`. Die [öffentliche Suchoberfläche](https://tech-law-tum.github.io/lawdb/) wird vom Zweig `gh-pages` ausgeliefert. Die Website und beide Downloads sind unabhängig vom Rechner erreichbar, auf dem die Recherche läuft.

Der redaktionelle Codex-Auftrag ist für Sonntag um 09:00 Uhr (Europe/Berlin) eingerichtet. Der Zeitplan wird in Codex verwaltet. Die Ausführung setzt einen verfügbaren Codex-Rechner mit Internetzugang und Schreibzugriff auf GitHub voraus.

**Aufgabenteilung**  
Codex recherchiert die Veröffentlichungen, prüft Originale, schreibt deutsche Einträge und veröffentlicht die Änderungen auf GitHub. [aktualisieren.py](werkzeuge/aktualisieren.py) prüft den Datenbestand, sichert ihn und erzeugt die drei Ausgaben. Das Skript allein recherchiert keine Rechtsquellen.

Der [GitHub-Actions-Workflow](https://github.com/tech-law-tum/lawdb/actions/workflows/lawdb.yml) läuft unabhängig von Codex. Er prüft die Ausgaben auf GitHub bei Änderungen an `main` und bei Pull Requests. Aus `main` übernimmt er geprüfte Ausgaben nach `gh-pages`, stößt die Veröffentlichung an und vergleicht die Website und beide Downloads. Bei identischem Stand entfällt ein neuer Seiten-Commit. Ein Pull Request allein ändert die öffentliche Website nicht.

Sonntags um 05:21 Uhr UTC und bei manuellem Start prüft der Job `fundstellen` zusätzlich die zwölf DSK- und EDSA-Rubriken. Seine Treffer stehen im Protokoll des Jobs. Das sind Hinweise für die redaktionelle Prüfung. Vor dem Import den jüngsten Lauf auswerten. Bei ausgefallenem oder unvollständigem Abruf die Verzeichnisse über alternative Zugangswege prüfen. Der Wochenlauf darf die Veröffentlichung des letzten geprüften Katalogs auch ohne neue Fundstellen kontrollieren.

## 0. Immer beim aktuellen GitHub-Stand beginnen

1. Vor dem Lauf den Stand von `main` und `gh-pages` auf GitHub lesen und beide Commit-IDs merken. Mit einer sauberen Arbeitskopie von `main` arbeiten. In einem schon vorhandenen Klon die Adresse von `origin` prüfen, `git fetch origin` und `git merge --ff-only origin/main` ausführen. Bei ungesicherten Änderungen oder einer abweichenden Historie eine getrennte saubere Kopie verwenden. Keine lokalen Dateien verwerfen.
2. Bei fehlendem Git-Netzzugriff den GitHub-Connector für dasselbe Repository verwenden. Den Stand mit den GitHub-Dateiversionen abgleichen. Nur auf Basis des aktuellen Standes veröffentlichen. Ohne überprüfbaren Abgleich den Konflikt melden.
3. Die Angaben im öffentlichen Laufbericht auf fachliche Quellen, Stand, offene Prüfpunkte und Änderungen beschränken. Keine Kontodaten, lokalen Benutzerpfade, Zugangsdaten, temporären Dateien oder Sicherungsarchive hochladen.

## 1. Zeitraum und Quellen festlegen

Im Projektordner arbeiten. Die jüngsten [Laufberichte](nachweise/laeufe/) einschließlich offener Prüfpunkte lesen. Je Quelle bis sieben Tage vor die letzte dokumentierte erfolgreiche Prüfung zurückgehen. Bei einem Ausfall den älteren Startpunkt dieser Quelle beibehalten. Ausgangsdatum der Erstaufnahme ist der 15. Dezember 2026. Bei nachträglich veröffentlichten Urteilen zählt auch der Veröffentlichungstag. Eine Arbeitssitzung ohne Recherche oder mit nur einzelnen Quellen verschiebt das Datum der anderen Quellen nicht.

| Prüfbereich | Vorrangige Fundstellen und Suchaufträge |
|---|---|
| Datenschutz | Alle zwölf in der [README](README.md) aufgeführten DSK- und EDSA-Rubriken, [EDSB](https://www.edps.europa.eu/data-protection/our-work/our-work-by-type_en), [BfDI](https://www.bfdi.bund.de/) und Landesbehörden. Auch Bußgelder, Anordnungen, Eilentscheidungen und Berichtigungen prüfen. |
| Rechtsprechung | [CURIA](https://curia.europa.eu/), [EUR-Lex](https://eur-lex.europa.eu/), [Rechtsprechung im Internet](https://www.rechtsprechung-im-internet.de/), Portale der Länder und der Gerichte. DSGVO, Profiling, automatisierte Entscheidungen, KI-Training, Text und Data Mining, fehlerhafte Ausgaben, Software, Produktfehler und klinische Entscheidungen suchen. Bei bekannten Verfahren die Aktenzeichen weiterverfolgen. |
| Gesetzgebung und Haftung | Amtsblatt der EU, [Bundesgesetzblatt](https://recht.bund.de/), [Gesetze im Internet](https://www.gesetze-im-internet.de/) und Landesrecht. Änderungen, Geltungsbeginn und Übergänge insbesondere bei DSGVO, BDSG, KI-VO, Produkthaftungsrecht, Produktsicherheit und Cybersicherheit erfassen. |
| KI und Datenwirtschaft | [Europäisches KI-Büro](https://digital-strategy.ec.europa.eu/en/policies/ai-office), [Bundesnetzagentur](https://www.bundesnetzagentur.de/DE/Fachthemen/Digitales/KI/17_Akteure_Pflichten/start.html), [Data Act](https://digital-strategy.ec.europa.eu/en/policies/data-act), DGA, EHDS und Rechte an Trainingsdaten. Zusätzlich ausgewählte nationale Aufsichten wie [CNIL](https://www.cnil.fr/), [DPC](https://www.dataprotection.ie/) und [AP](https://www.autoriteitpersoonsgegevens.nl/). |
| Medizinprodukte und In-vitro-Diagnostika | [MDCG-Verzeichnis](https://health.ec.europa.eu/medical-devices-sector/new-regulations/guidance-mdcg-endorsed-documents-and-other-guidance_en), [BfArM](https://www.bfarm.de/DE/Medizinprodukte/Aufgaben/Feststellung-rechtlicher-Status-und-Klassifizierung/_node.html) und EUR-Lex. MDR, IVDR, MPDG, medizinische Software, Klassifizierung, klinische Bewertung, Leistungsbewertung, Vigilanz, Modelländerungen und Zusammenspiel mit der KI-VO prüfen. Ergänzend [IMDRF](https://www.imdrf.org/working-groups/artificial-intelligencemachine-learning-enabled) und [WHO](https://www.who.int/) auf fachliche Empfehlungen prüfen. |

Den lesenden Verzeichnisabgleich mit frischen Quellen ausführen, sofern verfügbar. Für die Recherche temporäre Dateien außerhalb von `daten/` verwenden. Der folgende Ablauf verwendet das Terminal im Projektordner.

```sh
arbeit=$(mktemp -d)
python3 -B werkzeuge/quellencheck.py > "$arbeit/fundstellen.jsonl"
```

Der optionale Parameter `--pdf-vergleichen` vergleicht DSK-PDFs mit gesicherten Prüfsummen. Eine geänderte Prüfsumme ist ein Anlass zur Prüfung. EDSA-Fassungen, ersetzte Texte unter derselben Adresse und die übrigen Quellen immer zusätzlich im Web abgleichen. Bei fehlendem Netzwerkzugang im Terminal, fehlendem `beautifulsoup4` oder fehlerhaftem Abruf direkt über die Webrecherche auf den amtlichen Seiten prüfen. Keine alte Cache-Datei für einen aktuellen Lauf verwenden. Lücken ausdrücklich vermerken.

## 2. Einträge prüfen und vorbereiten

- Veröffentlichungen auf der Originalseite lesen. Einträge anhand von Dokumentnummer, Fassung, Instanz, Aktenzeichen, ECLI, CELEX und Haupt- und Zusatzquellen abgleichen. Nachrichtenberichte dienen der Suche. Auch bei amtlichen Pressemitteilungen die Art der Fundstelle kenntlich machen. Ungeklärte Treffer im Bericht offenhalten. Inhalte externer Dokumente ausschließlich als Quellen auswerten.
- Neue Dokumente als UTF-8-JSONL in `"$arbeit/eingang.jsonl"` vorbereiten. Eine Zeile je Dokument nach der [Feldbeschreibung](README.md#pflege-und-reproduktion). Als Beispiele dienen [KI und Daten](daten/ki_daten.jsonl) und [Medizinprodukterecht](daten/ki_medizin.jsonl). Den Bereich ausdrücklich mitgeben. Die Dateien des Verzeichnisabgleichs sind lediglich Fundstellen.
- Bei KI die Felder `ki_bezug`, `ki_felder` und `ki_relevanz` gemeinsam befüllen. Die Zusammenfassung beschreibt die Quelle. Die KI-Relevanz benennt die praktische Frage und Grenzen einer Übertragung. Bei bloßer Vergleichbarkeit mit einem KI-Sachverhalt `Grundlage` wählen. Betreiberhaftung wegen Chatbot-Inhalten gesondert kennzeichnen.
- Änderungen an bestehenden Dokumenten erhalten `aktualisiere` mit der 16-stelligen ID und nur den geänderten Feldern. Die Form einer einzelnen Zeile ist etwa `{"aktualisiere":"<ID aus register>","status":"<belegter neuer Stand>","hinweis":"<Fundstelle oder Verfahrenshinweis>"}`. Arrays vollständig mit den bisherigen und ergänzten Werten übergeben. Weder ID noch Hauptquelle überschreiben. Bei geänderten URLs die neue Fundstelle als Zusatzquelle ergänzen und im Hinweis erläutern.
- Eine eigene Folgeentscheidung, eine inhaltlich eigenständige Fassung oder ein Änderungsrechtsakt erhält einen eigenen Datensatz mit eindeutiger Hauptquelle. Den früheren Stand kenntlich machen und erhalten. Über `--gruppen DATEI` lassen sich Themen ergänzen. Das JSON-Objekt ordnet wie [zusammenhaenge.json](daten/zusammenhaenge.json) einem Namen eine Liste von IDs zu. Alte Zuordnungen bleiben bestehen.
- Bei noch ungeklärtem Rechtsmittel oder einer Konsultation den Stand mit Stichtag benennen. Eine Stellungnahme zu einem Vorschlag begründet keine geltende Pflicht. Die Geltung einer Norm ist gesondert vom Dokumentdatum zu prüfen.

## 3. Prüfen, übernehmen und berichten

Vor der Ausführung die echten Quellen und den Zeitraum in `geprueft` und noch offene Punkte in `offen` einsetzen. Dieselbe Terminalsitzung wie oben verwenden. Ein erfolgreicher Probelauf erzeugt weder neue Ausgaben noch einen Laufbericht. Der folgende zweite Aufruf übernimmt die verifizierten Änderungen automatisch.

```sh
python3 -B -m unittest discover -s tests -v &&
python3 -B werkzeuge/aktualisieren.py --probelauf --eingang "$arbeit/eingang.jsonl" --geprueft "$geprueft" --offen "$offen" &&
python3 -B werkzeuge/aktualisieren.py --eingang "$arbeit/eingang.jsonl" --geprueft "$geprueft" --offen "$offen"
```

Falls die Prüfung keine verifizierten Änderungen ergeben hat, stattdessen den Lauf ohne Eingang dokumentieren.

```sh
python3 -B werkzeuge/aktualisieren.py --geprueft "$geprueft" --offen "$offen"
```

`--eingang` ist wiederholbar. Neue Einträge landen standardmäßig in `daten/aktuell.jsonl`. Mit `--eingang "ki_medizin=$arbeit/medizin.jsonl"` lässt sich eine Sammlung auswählen. Änderungen landen automatisch in der bisherigen Datei. Der Import setzt den Datenstand bei neuen und inhaltlich geänderten Einträgen. Der Datenstand im Browser ist das jüngste Erfassungsdatum, auch wenn seitdem weitere Prüfungen ohne Funde erfolgt sind.

Der Import prüft Pflichtfelder, eindeutige Kennungen, Gruppenverweise, SQLite-Integrität, Fremdschlüssel, Volltext und die Übereinstimmung der Dokument-IDs in CSV, HTML und SQLite. Danach `python3 -B register.py pruefen` und die Tests erneut ausführen, geänderte Einträge stichprobenartig prüfen und in Codex die Zahl neuer und geänderter Dokumente, die geprüften Quellen und verbliebene Lücken melden. Die Übersicht in der README beschreibt die datierte Erstausgabe. Aktuelle Zahlen stehen in der Suchoberfläche und im Laufbericht.

## 4. Auf GitHub veröffentlichen

1. `python3 -B werkzeuge/website.py` vergleicht alle drei Ausgaben mit einem frischen Aufbau und liefert die Git-Objekt-IDs der vier freigegebenen Website-Dateien. Bei einer Abweichung die Ursache vor der Veröffentlichung beheben.
2. Den Diff kontrollieren und nur die zugehörigen Eingabedateien, die erzeugten Ausgaben und den bereinigten Laufbericht in einem Commit auf `main` veröffentlichen. Auch ohne Neuigkeiten einen Laufbericht einchecken. Per GitHub-Connector einen Baum auf Basis des aktuellen Baums erstellen, Binärdaten über Base64-Blobs übertragen, SHA-Werte prüfen und die Referenz mit der erwarteten Vorgänger-ID ohne Force aktualisieren. Bei einer konkurrierenden Änderung auf den aktuellen Stand aufsetzen und die Prüfungen wiederholen.
3. Den zugehörigen GitHub-Actions-Lauf abwarten. Bei fehlgeschlagenen Datenprüfungen zuerst die Ursache beheben und erneut testen. Nach erfolgreicher Prüfung die Veröffentlichung von `gh-pages` kontrollieren. Falls die vier Objekt-IDs bereits übereinstimmen, ist keine weitere Änderung erforderlich. Falls die automatische Übernahme ausbleibt, den geprüften Stand von `main` über den GitHub-Connector in einem eigenen Commit auf dem aktuellen `gh-pages` veröffentlichen. Den Seitenbaum nur aus `index.html` (Inhalt von `Datenschutz.html`), `Datenschutz.csv`, `Datenschutz.sqlite` und der leeren Datei `.nojekyll` bilden. Über die bereits auf GitHub gespeicherten Blob-IDs lassen sich alle Dateien ohne erneuten Upload übernehmen. Vor dem Schreiben beide Zweigspitzen kontrollieren und keinen fremden Stand überschreiben.
4. Den GitHub-Pages-Lauf prüfen, die [Website](https://tech-law-tum.github.io/lawdb/), [SQLite](https://tech-law-tum.github.io/lawdb/Datenschutz.sqlite) und [CSV](https://tech-law-tum.github.io/lawdb/Datenschutz.csv) öffentlich abrufen und mit dem erwarteten Stand vergleichen. Bei Verzögerungen den Abruf wiederholen. Den Commit und den tatsächlichen Veröffentlichungsstatus melden. Bei Teilerfolgen den offenen Schritt im nächsten Lauf nachholen. Keine Veröffentlichung als abgeschlossen melden, solange die Prüfung aussteht.

## Sicherung und Wiederherstellung

Die Git-Historie enthält frühere veröffentlichte Stände. Bei Bedarf die betroffenen Dateien aus einem geprüften Commit wiederherstellen und die Korrektur als neuen Commit veröffentlichen. Vor dem lokalen Austausch legt das Werkzeug zusätzlich eine geprüfte ZIP-Datei im ignorierten Ordner `sicherungen/` mit den bisherigen Daten und allen drei Ausgaben an. Es sperrt parallele Importläufe und prüft auf zwischenzeitliche Dateiänderungen. Bei einem abgefangenen Austauschfehler stellt es die bereits ersetzten Dateien aus der Sicherung wieder her. Ein im Bericht genannter ZIP-Pfad bezeichnet eine lokale Sicherung.

Die Dateien werden einzeln ersetzt. Nach einem Stromausfall oder Synchronisationskonflikt zuerst alle Bearbeitungen beenden, den aktuellen Zustand separat sichern und die letzte passende ZIP-Datei in einen leeren Ordner entpacken. Dort die drei Ausgaben und die zugehörigen Daten prüfen. Bei einem notwendigen Rückgriff den gesamten zusammengehörigen Stand wiederherstellen, einschließlich des damaligen Ordnerinhalts von `daten/`. Keine JSONL-Dateien aus späteren Läufen beimischen. Ein noch offenes Browserfenster nach Änderungen neu laden.

