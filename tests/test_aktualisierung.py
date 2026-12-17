import json
from pathlib import Path
import sqlite3
import tempfile
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

import register
from werkzeuge import aktualisieren as update


class AktualisierungTest(TestCase):
    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.root = Path(ordner.name)
        self.daten = self.root/'daten'
        self.daten.mkdir()
        self.basis = json.loads((register.ROOT/'daten'/'ki_medizin.jsonl').read_text(encoding='utf-8').splitlines()[0])
        self.datei = self.daten/'bestand.jsonl'
        self.datei.write_text(update.text(self.basis)+'\n', encoding='utf-8')
        register.bauen(self.root, self.daten)
        self.ident = next(iter(update.ausgaben_pruefen(self.root)))
        self.zugang = json.loads((register.ROOT/'daten'/'ki_europa.jsonl').read_text(encoding='utf-8').splitlines()[0])
        self.vorher = update.fingerabdruck(self.root)

    def importieren(self, *rows, **optionen):
        eingang = self.root/'test.jsonl'
        eingang.write_text(''.join(update.text(r)+'\n' for r in rows), encoding='utf-8')
        return update.lauf(self.root, [('aktuell', eingang)], 'Test mit lokaler Kopie', **optionen)

    def test_import_sicherung_wiederholung(self):
        aenderung = dict(aktualisiere=self.ident, hinweis='Neuer Verfahrensstand')
        test = self.importieren(self.zugang, aenderung, probelauf=True)
        self.assertEqual(test['neu'], 1)
        self.assertEqual(update.fingerabdruck(self.root), self.vorher)
        self.assertFalse(list((self.root/'nachweise'/'laeufe').glob('*.json')))
        bericht = self.importieren(self.zugang, aenderung)
        self.assertEqual(bericht['status'], 'Aktualisiert')
        self.assertEqual(bericht['geaenderte_ids'], [self.ident])
        self.assertEqual(bericht['gesamt'], 2)
        with ZipFile(self.root/bericht['sicherung']) as z:
            self.assertIsNone(z.testzip())
            self.assertIn('daten/bestand.jsonl', z.namelist())
            self.assertIn(register.DB, z.namelist())
        self.assertEqual(update.ausgaben_pruefen(self.root)[self.ident]['hinweis'], 'Neuer Verfahrensstand')
        jetzt = update.fingerabdruck(self.root)
        noch_einmal = self.importieren(self.zugang, aenderung)
        self.assertEqual(noch_einmal['status'], 'Unverändert')
        self.assertEqual(noch_einmal['neu'], 0)
        self.assertEqual(update.fingerabdruck(self.root), jetzt)
        self.assertEqual(len(list((self.root/'nachweise'/'laeufe').glob('*.json'))), 2)

    def test_fehler_ohne_datenverlust(self):
        for falsch in (dict(self.basis,titel='Konflikt'), dict(aktualisiere='unbekannt', status='x'),
                        dict(self.zugang,ki_felder=['unbekannt']), dict(self.zugang,ki_relevanz=''),
                        dict(aktualisiere=self.ident,quelle='https://example.org')):
            with self.subTest(falsch=falsch), self.assertRaises(ValueError):
                self.importieren(falsch)
            self.assertEqual(update.fingerabdruck(self.root), self.vorher)
        for log in (self.root/'nachweise'/'laeufe').glob('*.json'):
            self.assertEqual(json.loads(log.read_text(encoding='utf-8'))['status'], 'Fehler')

    def test_wiederherstellung_bei_abbruch(self):
        ersetzen = Path.replace
        def fehler(pfad, ziel):
            if ziel == self.root/register.HTML:
                raise OSError('Simulierter Schreibfehler nach Datenbankwechsel')
            return ersetzen(pfad, ziel)
        with patch.object(Path, 'replace', fehler), self.assertRaisesRegex(OSError, 'Simulierter'):
            self.importieren(self.zugang, dict(aktualisiere=self.ident, hinweis='Prüfung'))
        self.assertEqual(update.fingerabdruck(self.root), self.vorher)
        self.assertEqual(list(update.ausgaben_pruefen(self.root)), [self.ident])

    def test_fehlende_bestandsdaten(self):
        self.datei.write_text(update.text(self.zugang)+'\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'verloren'):
            self.importieren()
        self.assertEqual(list(update.ausgaben_pruefen(self.root)), [self.ident])

    def test_ki_filter(self):
        db = sqlite3.connect(self.root/register.DB)
        self.addCleanup(db.close)
        self.assertEqual(db.execute('SELECT count(*) FROM ki_register').fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT id FROM volltext WHERE volltext MATCH 'KI'").fetchone()[0], self.ident)
        self.assertEqual(set(self.basis['ki_felder']), {r[0] for r in db.execute(
            'SELECT rechtsgebiet FROM ki_rechtsgebiete WHERE dokument_id=?', (self.ident,))})
