import csv
from html import unescape
import json
from pathlib import Path
import re
import sqlite3
import tempfile
import unittest

import register


class ArchivTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ordner = tempfile.TemporaryDirectory()
        cls.ziel = Path(cls.ordner.name)
        register.bauen(cls.ziel)
        cls.db = sqlite3.connect(cls.ziel/register.DB)
        cls.docs = register.lesen(register.ROOT/'daten')

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.ordner.cleanup()

    def zahl(self, query):
        return self.db.execute(query).fetchone()[0]

    def test_sqlite(self):
        self.assertEqual(self.zahl('PRAGMA integrity_check'),'ok')
        self.assertFalse(self.db.execute('PRAGMA foreign_key_check').fetchall())
        self.assertEqual(self.zahl('SELECT count(*) FROM register'),len(self.docs))
        self.assertEqual(self.zahl('SELECT count(*) FROM volltext'),len(self.docs))
        self.assertEqual(self.zahl('SELECT count(DISTINCT quelle) FROM dokumente'),len(self.docs))
        for feld in ('quelle','art','instanz','tags','zusammenfassung','datum','titel'):
            self.assertEqual(self.zahl(f"SELECT count(*) FROM register WHERE coalesce(trim({feld}),'')=''"),0)

    def test_suche(self):
        self.assertIn('C-311/18',[r[0] for r in self.db.execute(
            "SELECT kennung FROM volltext WHERE volltext MATCH ?",('"schrems" AND "shield"',))])
        self.assertEqual(self.zahl("""SELECT count(*) FROM dokumente d JOIN dsgvo_bezug b
            ON d.id=b.dokument_id WHERE d.kennung='C-634/21' AND b.artikel=22"""),1)
        self.assertGreater(self.zahl("SELECT count(*) FROM zusammenhaenge WHERE thema LIKE 'USA%'"),4)
        self.assertTrue(self.zahl("SELECT count(*) FROM register WHERE instanz='DSK' AND art='Stellungnahme'")>=19)

    def test_abdeckung(self):
        where="WHERE datum='2026-12-15'"
        self.assertEqual(self.zahl('SELECT count(*) FROM abdeckung '+where),12)
        self.assertEqual(self.zahl('SELECT sum(verweise) FROM abdeckung '+where),384)
        self.assertEqual(self.zahl('SELECT sum(verweise-zugeordnet) FROM abdeckung '+where),0)
        self.assertEqual(self.zahl('SELECT count(DISTINCT sha256_pdf) FROM verzeichnislinks '+where),293)
        self.assertEqual(self.zahl("SELECT count(*) FROM dokumente WHERE instanz='EuGH' AND (ecli IS NULL OR celex IS NULL)"),0)

    def test_export(self):
        with (self.ziel/register.CSV).open(encoding='utf-8-sig',newline='') as f:
            zeilen=list(csv.DictReader(f,delimiter=';'))
        html=(self.ziel/register.HTML).read_text(encoding='utf-8')
        daten=json.loads(re.search(r'<script id="daten" type="application/json">(.*?)</script>',html,re.S)[1])
        self.assertEqual(daten['dokumente'],self.docs)
        self.assertEqual([x['id'] for x in zeilen],[d['id'] for d in self.docs])
        self.assertFalse(re.search(r'<script[^>]+src=',html))
        self.assertTrue(register.csv_zelle('=2+2').startswith("'"))

    def test_kopf_und_fusszeile(self):
        html=(self.ziel/register.HTML).read_text(encoding='utf-8')
        kopf=re.search(r'<header\b[^>]*>(.*?)</header>',html,re.S)
        self.assertIsNotNone(kopf)
        text=' '.join(unescape(re.sub(r'<[^>]+>', ' ', kopf[1])).split())
        self.assertRegex(text,r'Legal Database.*DE / EU.*Dr\. Hayim Malkhasy')
        for fuss in re.findall(r'<footer\b[^>]*>(.*?)</footer>',html,re.S):
            self.assertNotRegex(fuss,r'(?i)\bdownload\b|github\.com|Datenschutz\.(?:csv|sqlite|html)\b')
        self.assertRegex(html,r'<button\b[^>]*\bid="csv"')

    def test_fehlerhafte_eintraege(self):
        basis=json.loads((register.ROOT/'daten'/'eugh.jsonl').read_text(encoding='utf-8').splitlines()[0])
        for aenderung in ({'datum':'2025-02-29'},{'quelle':'javascript:void(0)'},{'tags':[]},
                          {'tags':['A','A']},{'instanz':''},{'zusammenfassung':' '},{'unbekannt':'x'}):
            with self.subTest(aenderung=aenderung), self.assertRaises(ValueError):
                register.eintrag(dict(basis,**aenderung),Path('eugh.jsonl'))
        with tempfile.TemporaryDirectory() as name:
            (Path(name)/'eugh.jsonl').write_text((json.dumps(basis)+'\n')*2)
            with self.assertRaisesRegex(ValueError,'Doppelte quelle'):
                register.lesen(Path(name))

    def test_datumsgenauigkeit(self):
        for d in ('2026','2026-07','2024-02-29'):
            self.assertEqual(register.datum(d),d)
        for d in ('2025-13','2025-00-01','2026-04-31','31.12.2020'):
            with self.assertRaises(ValueError):
                register.datum(d)


if __name__=='__main__':
    unittest.main()
