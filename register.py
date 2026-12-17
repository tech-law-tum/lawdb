#!/usr/bin/env python3
"""Baue SQLite, CSV und die lokale Suche aus den redaktionellen JSONL-Dateien."""
import argparse
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
STAND = '2026-12-15'
DB = 'Datenschutz.sqlite'
HTML = 'Datenschutz.html'
CSV = 'Datenschutz.csv'
BEREICHE = {
    'eugh': 'Rechtsprechung', 'de_gerichte': 'Rechtsprechung',
    'rechtsakte': 'Rechtsakte', 'primaerrecht': 'Rechtsakte', 'landesrecht': 'Rechtsakte',
    'dsk': 'Aufsicht und Orientierung', 'dsk_entschliessungen': 'Aufsicht und Orientierung',
    'dsk_praxis': 'Aufsicht und Orientierung', 'edsa_leitlinien': 'Aufsicht und Orientierung',
    'edsa_beschluesse_wp29': 'Aufsicht und Orientierung'
}
SPALTEN = ('id','titel','datum','raum','bereich','art','instanz','kennung','ecli','celex',
           'quelle','zusammenfassung','status','hinweis','verzeichnis','datenstand','datendatei',
           'ki_bezug','ki_relevanz')
LISTEN = ('tags','normen','weitere_quellen','ki_felder')
KI_FELDER = ('Produkthaftung','Betreiberhaftung','Datenschutz','Datenwirtschaft','MDR','IVDR','KI-Verordnung')
EXPORT = ('datum','titel','bereich','art','instanz','raum','kennung','tags','normen','zusammenfassung',
          'quelle','weitere_quellen','ecli','celex','status','hinweis','verzeichnis','datenstand','id',
          'ki_bezug','ki_felder','ki_relevanz')
PFLICHT = ('titel','datum','raum','art','instanz','quelle','zusammenfassung')


def datum(s):
    if not re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', s):
        raise ValueError(f'Ungültiges Datum: {s}')
    date.fromisoformat(s + {4:'-01-01',7:'-01',10:''}[len(s)])
    return s


def pruefe_url(url):
    if not isinstance(url,str):
        raise ValueError('URL als Text erwartet')
    teile = urlsplit(url)
    if (teile.scheme != 'https' or not teile.hostname
            or teile.username or re.search(r'[\s\x00-\x1f]',url)):
        raise ValueError(f'Keine gültige HTTPS-Adresse: {url}')


def eintrag(d, datei):
    if not isinstance(d,dict):
        raise ValueError('Ein JSON-Objekt pro Zeile erwartet')
    extra = set(d) - (set(SPALTEN + LISTEN) - {'id','datendatei'})
    if extra:
        raise ValueError(f'Unbekannte Felder: {extra}')
    for k in PFLICHT:
        if not isinstance(d.get(k),str) or not d[k].strip():
            raise ValueError(f'Fehlendes Pflichtfeld: {k}')
    for k in LISTEN:
        v = d.setdefault(k,[])
        if (not isinstance(v,list) or (k=='tags' and not v)
                or not all(isinstance(s,str) and s.strip()==s and s for s in v) or len(set(v))!=len(v)):
            raise ValueError(f'Fehlerhafte oder doppelte Werte in {k}: {v}')
    for k in set(d)-set(LISTEN):
        if not isinstance(d[k],str) or d[k].strip()!=d[k]:
            raise ValueError(f'Kein bereinigter Text in {k}: {d[k]!r}')
    if d['ki_felder'] or 'ki_bezug' in d or 'ki_relevanz' in d:
        if not d['ki_felder'] or not set(d['ki_felder']).issubset(KI_FELDER):
            raise ValueError(f"Unbekanntes oder fehlendes KI-Rechtsgebiet: {d['ki_felder']}")
        if d.get('ki_bezug') not in ('Direkt','Grundlage') or not d.get('ki_relevanz'):
            raise ValueError('KI-Bezug und Erläuterung zur KI-Relevanz erforderlich')
    datum(d['datum'])
    datum(d.setdefault('datenstand',STAND))
    if d['datum']>d['datenstand'] or len(d['datenstand'])!=10:
        raise ValueError('Dokumentdatum oder Datenstand prüfen')
    if d['quelle'] in d['weitere_quellen']:
        raise ValueError('Doppelte Hauptquelle')
    for s in [d['quelle']] + d['weitere_quellen'] + ([d['verzeichnis']] if d.get('verzeichnis') else []):
        pruefe_url(s)
    if d.get('ecli') and not re.fullmatch(r'ECLI:[A-Z]{2}:[A-Z0-9.]+:\d{4}:[A-Z0-9.]+',d['ecli'],re.I):
        raise ValueError('ECLI-Format überprüfen: ' + d['ecli'])
    d['id'] = hashlib.sha256(d['quelle'].encode('utf-8')).hexdigest()[:16]
    d['datendatei'] = datei.name
    if d['art'] in ['Verbindlicher Beschluss','Verbindlicher Eilbeschluss']:
        d['bereich'] = 'Verbindliche Aufsichtsbeschlüsse'
    d.setdefault('bereich',BEREICHE.get(datei.stem))
    if not d['bereich']:
        raise ValueError('Bei eigenen Daten den Bereich ergänzen')
    d['artikel'] = sorted({int(m[1]) for n in d['normen']
        for m in [re.match(r'Art\.\s*(\d{1,2})\b.*?\bDS-?GVO\b',n, re.I)] if m})
    return d


def lesen(pfad):
    docs = []
    eindeutig = {k:set() for k in ('quelle','ecli','celex','id')}
    for datei in sorted(pfad.glob('*.jsonl')):
        for nr,line in enumerate(datei.read_text(encoding='utf-8').splitlines(),1):
            try:
                d = eintrag(json.loads(line),datei)
                for k,werte in eindeutig.items():
                    if d.get(k) and d[k] in werte:
                        raise ValueError(f'Doppelte {k}: {d[k]}')
                    werte.add(d.get(k))
                docs.append(d)
            except (ValueError,TypeError,AttributeError,KeyError) as e:
                raise ValueError(f'{datei.name}:{nr}: {e}') from e
    if not docs:
        raise ValueError('Keine Dokumente eingelesen')
    gruppen = pfad/'zusammenhaenge.json'
    if gruppen.exists():
        index = {d['id']:d for d in docs}
        for thema, ids in json.loads(gruppen.read_text(encoding='utf-8')).items():
            if len(set(ids))!=len(ids) or len(ids)<2 or not set(ids)<=index.keys():
                raise ValueError(f'Verweise in Gruppe prüfen: {thema} {set(ids)-index.keys()}')
            for doc_id in ids:
                index[doc_id].setdefault('gruppen',[]).append(thema)
    return sorted(docs,key=lambda d:d['datum'],reverse=True)


def datenbank(pfad, docs):
    db = sqlite3.connect(pfad)
    try:
        db.executescript((ROOT/'schema.sql').read_text(encoding='utf-8'))
        with db:
            db.executemany('INSERT INTO metadaten VALUES (?,?)',[
                ('projekt','PRIVACY_DB'), ('datenstand',max(d['datenstand'] for d in docs)),
                ('herkunft','Generiert aus daten/*.jsonl. Änderungen dort pflegen.')])
            for nachweis in sorted((ROOT/'nachweise').glob('verzeichnisse_*.csv')):
                with nachweis.open(encoding='utf-8-sig',newline='') as f:
                    for zeile in csv.DictReader(f,delimiter=';'):
                        db.execute("""INSERT INTO verzeichnislinks VALUES
                            (:datum,:rubrik,:position,:verzeichnis,:quelle,NULLIF(:sha256_pdf,''))""",zeile)
            for d in docs:
                db.execute('INSERT INTO dokumente VALUES ('+','.join(['?']*len(SPALTEN))+')',
                           [d.get(k) or None for k in SPALTEN])
                db.executemany('INSERT INTO zusammenhaenge VALUES (?,?)',
                               [(thema,d['id']) for thema in d.get('gruppen',[])])
                for k,t in zip(LISTEN+('artikel',),('dokument_tags','dokument_normen','weitere_quellen','ki_rechtsgebiete','dsgvo_bezug')):
                    db.executemany(f'INSERT INTO {t} VALUES (?,?)',[(d['id'],v) for v in d[k]])
            db.execute('''INSERT INTO volltext
                SELECT id,titel,kennung,instanz,art,tags,normen,zusammenfassung,ecli,celex,hinweis,
                       CASE WHEN ki_bezug IS NOT NULL THEN 'KI Künstliche Intelligenz ' || ki_bezug END,
                       ki_felder,ki_relevanz FROM register''')
            db.execute("INSERT INTO volltext(volltext) VALUES ('integrity-check')")
        if db.execute('PRAGMA integrity_check').fetchone()!=('ok',) or db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('SQLite-Integritätsprüfung fehlgeschlagen')
        if db.execute('SELECT count(*) FROM volltext').fetchone()[0]!=len(docs):
            raise ValueError('Volltextindex unvollständig')
    finally:
        db.close()


def csv_zelle(v):
    s = ' | '.join(v) if isinstance(v,list) else str(v)
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s


def bauen(ziel, datenpfad=None):
    docs = lesen(datenpfad or ROOT/'daten')
    ziel.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=ziel) as tmp:
        tmp = Path(tmp)
        datenbank(tmp/DB,docs)
        with (tmp/CSV).open('w',encoding='utf-8-sig',newline='') as f:
            writer = csv.writer(f,delimiter=';')
            writer.writerow(EXPORT)
            for d in docs:
                writer.writerow([csv_zelle(d.get(k,'')) for k in EXPORT])
        vorlage = (ROOT/'ansicht'/'vorlage.html').read_text(encoding='utf-8')
        for schluessel,pfad in [('/*STIL*/','stil.css'),('/*SUCHE*/','suche.js')]:
            vorlage = vorlage.replace(schluessel,(ROOT/'ansicht'/pfad).read_text(encoding='utf-8'))
        inhalt = json.dumps(dict(dokumente=docs,spalten=EXPORT,gebiete=KI_FELDER),ensure_ascii=False,separators=(',',':'))
        seite = vorlage.replace('/*KATALOG*/',inhalt.replace('<',r'\u003c'))
        (tmp/HTML).write_text(seite,encoding='utf-8')
        for name in (DB,CSV,HTML):
            (tmp/name).replace(ziel/name)
    print(f'{len(docs)} Dokumente in {ziel}')


def suchen(suchtext, grenze):
    begriffe = re.findall(r'\w+',suchtext)
    if not begriffe:
        raise ValueError('Suchbegriff angeben')
    mit = ' AND '.join('"'+b+'"' + ('' if b.isdigit() else '*') for b in begriffe)
    db = sqlite3.connect((ROOT/DB).as_uri()+'?mode=ro', uri=True)
    try:
        rows=db.execute('''SELECT d.datum,d.instanz,d.art,d.titel,d.kennung,d.quelle,d.zusammenfassung
          FROM volltext JOIN dokumente d ON d.id=volltext.id WHERE volltext MATCH ?
          ORDER BY rank, d.datum DESC LIMIT ?''',(mit,grenze))
        for tag,instanz,art,titel,kennung,quelle,kurz in rows:
            print(f'{tag} · {instanz} · {art} · {titel} {kennung or ""}\n{kurz}\n{quelle}\n')
    finally:
        db.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='aktion',required=True)
    sub.add_parser('bauen').add_argument('--ziel',type=Path,default=ROOT)
    sub.add_parser('pruefen')
    suche=sub.add_parser('suchen')
    suche.add_argument('text')
    suche.add_argument('--limit',type=int,default=10)
    args=parser.parse_args()
    if args.aktion=='bauen':
        bauen(args.ziel)
    elif args.aktion=='suchen':
        suchen(args.text,args.limit)
    else:
        print(len(lesen(ROOT/'daten')),'Dokumente geprüft')
