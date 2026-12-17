"""Vergleiche öffentlich gelistete Dokumente mit dem lokalen Katalog (nur lesend)."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import quote, unquote, urlencode, urljoin, urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DSK = 'https://www.datenschutzkonferenz-online.de/'
EDSA = 'https://www.edpb.europa.eu/documents_en'
SEITEN = ['stellungnahmen', 'beschluesse-dsk', 'kurzpapiere', 'entschliessungen',
          'orientierungshilfen', 'anwendungshinweise', 'wp29-leitlinien', 'beschluesse-dk']
TYPEN = {'enforcement': 'enforcement', 'leitlinien': 'guidance|guideline',
         'empfehlungen': 'guidance|recommendation',
         'gutachten': 'compliance_instruments|opinion_board|general'}


def edsa_url(typ, nummer):
    wert = TYPEN[typ]
    return EDSA + '?' + urlencode({'type[' + wert + ']': wert, 'page': nummer})


def abrufen(url, name, cache):
    pfad = cache / (name + '.html') if cache else None
    if pfad and pfad.is_file():
        html = pfad.read_bytes()
    else:
        time.sleep(0.65)
        html = subprocess.check_output(['curl', '--fail', '--silent', '--show-error', '--location',
                                       '--max-time', '45', '--retry', '2', '--proto', '=https', url])
        if pfad:
            pfad.write_bytes(html)
    return BeautifulSoup(html.decode('utf-8'), 'html.parser')


def dsk_liste(typ, cache=None):
    url = DSK + typ + '.html'
    html = abrufen(url, typ, cache)
    for a in html.select('main a[href]'):
        href = urljoin(url, a['href'].strip())
        if urlsplit(href).path.lower().endswith('.pdf'):
            yield dict(verzeichnis=typ, titel=' '.join(a.stripped_strings),
                       quelle=quote(unquote(href), safe=":/?&=,()-_."), fundstelle=url)


def edsa_liste(typ, cache=None):
    anzahl = None
    gesehen = set()
    for seite in range(100):
        url = edsa_url(typ, seite)
        html = abrufen(url, typ + str(seite), cache)
        if anzahl is None:
            m = re.search(r'(\d+) items?\b', ' '.join(html.select_one('main').stripped_strings))
            if not m:
                raise ValueError('Keine Trefferzahl unter ' + url)
            anzahl = int(m[1])
        karten = html.select('.document-card__content')
        for k in karten:
            link = urljoin(url, k.select_one('a.document-card__link')['href'])
            if link in gesehen:
                raise ValueError('Doppelter Link im EDSA-Verzeichnis, Seiten prüfen: ' + link)
            gesehen.add(link)
            yield dict(verzeichnis=typ, titel=' '.join(k.select_one('h3').stripped_strings),
                       quelle=link, datum=k.select_one('time')['datetime'][:10],
                       art=k.select_one('.document-card__document-type').get_text(strip=True),
                       tags=[s.get_text(strip=True).strip('#') for s in k.select('.document-card__topics span')],
                       fundstelle=edsa_url(typ, 0))
        if len(gesehen) == anzahl:
            return
        if not karten:
            break
    raise ValueError(f'{typ} enthält {anzahl} Treffer, gelesen wurden {len(gesehen)}.')


def bekannt():
    urls = set()
    for pfad in (ROOT / 'daten').glob('*.jsonl'):
        for zeile in pfad.read_text(encoding='utf-8').splitlines():
            d = json.loads(zeile)
            urls.update(unquote(s) for s in [d['quelle']] + d.get('weitere_quellen', []))
    return urls


def pruefsummen():
    stand = {}
    for pfad in sorted((ROOT / 'nachweise').glob('verzeichnisse_*.csv')):
        with pfad.open(encoding='utf-8-sig',newline='') as f:
            for zeile in csv.DictReader(f,delimiter=';'):
                if zeile['sha256_pdf']:
                    stand[zeile['quelle']] = zeile['sha256_pdf']
    return stand


def pdf_hash(url):
    if urlsplit(url).netloc != urlsplit(DSK).netloc:
        raise ValueError('Keine DSK-Adresse: ' + url)
    time.sleep(0.65)
    data = subprocess.check_output(['curl','--fail','--silent','--show-error','--location',
                                    '--max-time','60','--retry','2','--max-filesize','50000000',
                                    '--proto','=https',url])
    if not data.startswith(b'%PDF'):
        raise ValueError('Unerwartetes Format unter ' + url)
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, help='Vorhandene HTML-Seiten im Ordner wiederverwenden')
    parser.add_argument('--alle', action='store_true', help='Auch bereits erfasste Links ausgeben')
    parser.add_argument('--pdf-vergleichen', action='store_true',
                        help='Bekannte DSK-PDFs erneut laden und abweichende SHA-256-Werte melden')
    parser.add_argument('--verzeichnis', nargs='+', choices=SEITEN + list(TYPEN), default=SEITEN + list(TYPEN))
    args = parser.parse_args()
    if args.cache:
        args.cache.mkdir(exist_ok=True, parents=True)
    urls = bekannt()
    hashes = pruefsummen() if args.pdf_vergleichen else {}
    geladen = {}
    fehler = 0
    for typ in args.verzeichnis:
        try:
            docs = list((dsk_liste if typ in SEITEN else edsa_liste)(typ, args.cache))
            if not docs:
                raise ValueError('Keine Dokumente gefunden. Seitenaufbau prüfen.')
            neu = [d for d in docs if unquote(d['quelle']) not in urls]
            geaendert = []
            for d in docs:
                url = d['quelle']
                if url not in hashes:
                    continue
                try:
                    if url not in geladen:
                        geladen[url] = pdf_hash(url)
                    if hashes[url] != geladen[url]:
                        d.update(sha256_bisher=hashes[url],sha256_neu=geladen[url])
                        geaendert.append(d)
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    fehler = 1
                    print(f'PDF nicht geprüft: {url} ({exc})', file=sys.stderr)
            print(f'{typ}: {len(docs)} Links, {len(neu)} offen'
                  + (f', {len(geaendert)} PDF-Abweichungen' if hashes and typ in SEITEN else ''), file=sys.stderr)
            for d in docs:
                if args.alle or d in neu or d in geaendert:
                    print(json.dumps(d, ensure_ascii=False))
        except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as exc:
            fehler = 1
            print(f'Verzeichnis {typ} unvollständig: {exc}', file=sys.stderr)
    return fehler


if __name__ == '__main__':
    sys.exit(main())
