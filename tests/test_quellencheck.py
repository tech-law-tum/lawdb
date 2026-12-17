"""Offline-Tests für den optionalen Abgleich mit den amtlichen Registern."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    from werkzeuge import quellencheck as qc
except ModuleNotFoundError as e:
    if e.name!='bs4':
        raise
    qc=None


@unittest.skipIf(qc is None,'Für die Quellenprüfung wird beautifulsoup4 benötigt.')
class QuellenTest(unittest.TestCase):
    def setUp(self):
        cache=tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.pfad=Path(cache.name)

    def test_dsk(self):
        (self.pfad/'stellungnahmen.html').write_text(
            '<main><a href="../media/st/Datei mit ß.pdf">Stellungnahme</a><a href="info.html">Info</a></main>')
        d,=qc.dsk_liste('stellungnahmen',self.pfad)
        self.assertEqual(d['quelle'],qc.DSK+'media/st/Datei%20mit%20%C3%9F.pdf')

    def test_edsa(self):
        (self.pfad/'leitlinien0.html').write_text(
            '<main>1 item<div class="document-card__content"><h3>Tracking</h3>'
            '<time datetime="2024-01-02T10:00:00Z">Datum</time>'
            '<div class="document-card__document-type">Guidelines</div>'
            '<a class="document-card__link" href="/documents/abc_en">Details</a></div></main>')
        d,=qc.edsa_liste('leitlinien',self.pfad)
        self.assertEqual(d['datum'],'2024-01-02')
        self.assertEqual(d['quelle'],'https://www.edpb.europa.eu/documents/abc_en')

    def test_geaenderte_pdf(self):
        url=next(iter(qc.pruefsummen()))
        (self.pfad/'stellungnahmen.html').write_text('<main><a href="'+url+'">Text</a></main>')
        ausgabe=StringIO()
        with patch('sys.argv',['check','--cache',str(self.pfad),'--verzeichnis','stellungnahmen','--pdf-vergleichen']), \
             patch.object(qc,'pdf_hash',return_value='f'*64),redirect_stdout(ausgabe),redirect_stderr(StringIO()):
            self.assertEqual(qc.main(),0)
        self.assertEqual(json.loads(ausgabe.getvalue())['sha256_neu'],'f'*64)
