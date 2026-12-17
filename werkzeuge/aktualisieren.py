#!/usr/bin/env python3
"""Geprüfte Fundstellen übernehmen, alle Ausgaben vergleichen und den Lauf belegen."""
import argparse
import csv
from datetime import datetime
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import register

AUSGABEN = tuple(map(Path, [register.DB, register.CSV, register.HTML]))


def text(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def fingerabdruck(root):
    pfade = [p.relative_to(root) for p in (root/'daten').glob('*') if p.is_file()]
    return {p: hashlib.sha256((root/p).read_bytes()).digest()
            for p in pfade + list(AUSGABEN) if (root/p).is_file()}


def uebernehmen(daten, eingang, gruppen, heute):
    """Eingang ist eine Liste von Paaren aus Sammlung und externem JSONL-Pfad."""
    zeilen, index, geaendert = {}, {}, set()
    for pfad in sorted(daten.glob('*.jsonl')):
        zeilen[pfad] = pfad.read_text(encoding='utf-8').splitlines()
        for nr, line in enumerate(zeilen[pfad]):
            d = register.eintrag(json.loads(line), pfad)
            index[d['id']] = (pfad, nr, d)
    for name, datei in eingang:
        if not re.fullmatch('[a-z][a-z0-9_]*', name):
            raise ValueError('Ungültiger Sammlungsname')
        for nr, line in enumerate(datei.read_text(encoding='utf-8').splitlines(), 1):
            try:
                neu = json.loads(line)
                if not isinstance(neu, dict):
                    raise ValueError('JSON-Objekt erwartet')
                ident = neu.pop('aktualisiere', None)
                if ident is not None:
                    if ident not in index or not neu or 'quelle' in neu or 'datenstand' in neu:
                        raise ValueError('Unbekannte ID, leere Änderung oder Änderung der Hauptquelle bzw. des Datenstands')
                    ziel, i, alt = index[ident]
                    if any(not v for v in neu.values()):
                        raise ValueError('Leere Werte in der Änderung')
                    if 'weitere_quellen' in neu and not set(alt['weitere_quellen']) <= set(neu['weitere_quellen']):
                        raise ValueError('Bisherige Zusatzquellen erhalten')
                    if all(alt.get(k) == v for k,v in neu.items()):
                        continue
                    roh = json.loads(zeilen[ziel][i])
                    roh.update(neu, datenstand=heute)
                else:
                    ziel = daten/(name+'.jsonl')
                    i = len(zeilen.setdefault(ziel, []))
                    roh = dict(neu, datenstand=heute)
                d = register.eintrag(dict(roh), ziel)
                if ident is None and d['id'] in index:
                    alt = index[d['id']][2]
                    if dict(alt, datenstand=heute, datendatei=ziel.name) != d:
                        raise ValueError('Quelle bereits vorhanden. Explizite Änderung erforderlich: '+d['id'])
                    continue
                if ident is None:
                    zeilen[ziel].append(text(roh))
                else:
                    zeilen[ziel][i] = text(roh)
                index[d['id']] = (ziel, i, d)
                geaendert.add(ziel)
            except (TypeError, KeyError, ValueError) as err:
                raise ValueError(f'{datei.name}:{nr}: {err}') from err
    for pfad in geaendert:
        pfad.write_text('\n'.join(zeilen[pfad])+'\n', encoding='utf-8')
    if gruppen:
        pfad = daten/'zusammenhaenge.json'
        themen = json.loads(pfad.read_text(encoding='utf-8')) if pfad.exists() else {}
        for thema, ids in json.loads(gruppen.read_text(encoding='utf-8')).items():
            if not thema.strip() or not isinstance(ids, list):
                raise ValueError('Thema und Liste von IDs erwartet')
            themen[thema] = list(dict.fromkeys(themen.get(thema, []) + ids))
        inhalt = ',\n'.join('  '+text(k)+': '+json.dumps(v) for k,v in themen.items())
        pfad.write_text('{\n'+inhalt+'\n}\n', encoding='utf-8')


def ausgaben_pruefen(pfad):
    seite = (pfad/register.HTML).read_text(encoding='utf-8')
    daten = json.loads(seite.split('<script id="daten" type="application/json">',1)[1].split('</script>',1)[0])
    docs = {d['id']:d for d in daten['dokumente']}
    with (pfad/register.CSV).open(encoding='utf-8-sig', newline='') as f:
        ids = [r['id'] for r in csv.DictReader(f, delimiter=';')]
    db = sqlite3.connect((pfad/register.DB).as_uri()+'?mode=ro', uri=True)
    try:
        db_ids = {row[0] for row in db.execute('SELECT id FROM dokumente')}
        if db.execute('PRAGMA integrity_check').fetchone()!=('ok',) or db.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('SQLite-Integrität verletzt')
    finally:
        db.close()
    if db_ids != docs.keys() or list(docs) != ids or len(docs) != len(daten['dokumente']):
        raise ValueError('SQLite, HTML und CSV enthalten unterschiedliche Dokumente')
    return docs


def austausch(root, temp, vorher, pfade, sicherung):
    sicherung.parent.mkdir(exist_ok=True)
    archiv = temp/'vorher.zip'
    with ZipFile(archiv, 'x', compression=ZIP_DEFLATED) as z:
        for p in vorher:
            z.write(root/p, str(p))
    with ZipFile(archiv) as z:
        if z.testzip() is not None:
            raise ValueError('Sicherungsprüfung fehlgeschlagen')
    if fingerabdruck(root) != vorher:
        raise ValueError('Bestand wurde während des Laufs geändert')
    archiv.replace(sicherung)
    erledigt = []
    try:
        for p in pfade:
            (temp/p).replace(root/p)
            erledigt.append(p)
        ausgaben_pruefen(root)
    except BaseException:
        with ZipFile(sicherung) as z:
            for p in reversed(erledigt):
                if p in vorher:
                    z.extract(str(p), temp)
                    (temp/p).replace(root/p)
                else:
                    (root/p).replace(temp/p)
        raise


def lauf(root, eingang, geprueft, offen='', gruppen=None, probelauf=False):
    if not geprueft.strip():
        raise ValueError('Geprüfte Quellen dokumentieren')
    jetzt = datetime.now().astimezone()
    nr = jetzt.strftime('%Y%m%d-%H%M%S-%f')
    bericht = dict(zeit=jetzt.isoformat(), geprueft=geprueft, offen=offen, status='Fehler')
    ordner = root/'nachweise'/'laeufe'
    ordner.mkdir(parents=True, exist_ok=True)
    with (ordner/'.sperre').open('a') as lock, tempfile.TemporaryDirectory(dir=root) as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        temp = Path(tmp)
        try:
            vorher = fingerabdruck(root)
            if any((root/(register.DB+suffix)).exists() for suffix in ('-wal','-shm','-journal')):
                raise ValueError('Offene SQLite-Schreibsitzung prüfen')
            alt = ausgaben_pruefen(root)
            register.lesen(root/'daten')
            shutil.copytree(root/'daten', temp/'daten')
            uebernehmen(temp/'daten', eingang, gruppen, jetzt.date().isoformat())
            register.bauen(temp, temp/'daten')
            neu = ausgaben_pruefen(temp)
            if alt.keys() - neu.keys():
                raise ValueError('Bisherige Dokumente würden verloren gehen')
            neue_ids = sorted(neu.keys()-alt.keys())
            # Ausgaben vor Schema 2 enthielten noch kein leeres KI-Feld.
            geaendert = sorted(i for i in alt if {'ki_felder': [], **alt[i]} != neu[i])
            bericht.update(gesamt=len(neu), ki=sum(bool(d.get('ki_bezug')) for d in neu.values()),
                           neu=len(neue_ids), geaendert=len(geaendert), neue_ids=neue_ids,
                           geaenderte_ids=geaendert)
            nachher = fingerabdruck(temp)
            diff = [p for p in nachher if vorher.get(p)!=nachher[p]]
            if diff and not probelauf:
                backup = root/'sicherungen'/(nr+'.zip')
                austausch(root, temp, vorher, diff, backup)
                bericht['sicherung'] = str(backup.relative_to(root))
            bericht['status'] = 'Probelauf' if probelauf else ('Aktualisiert' if diff else 'Unverändert')
        except Exception as err:
            bericht['fehler'] = str(err)
            raise
        finally:
            if not probelauf:
                protokoll = temp/(nr+'.json')
                protokoll.write_text(json.dumps(bericht, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
                protokoll.replace(ordner/protokoll.name)
    return bericht


def quelle(arg):
    name, trenner, datei = arg.partition('=')
    return (name if trenner else 'aktuell', Path(datei if trenner else name))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--eingang', type=quelle, action='append', default=[], metavar='[SAMMLUNG=]DATEI')
    parser.add_argument('--gruppen', type=Path, help='JSON mit Themen und ergänzenden Dokument-IDs')
    parser.add_argument('--geprueft', required=True, help='Zeitraum und tatsächlich geprüfte Quellen')
    parser.add_argument('--offen', default='', help='Ausstehende Quellen und Prüffragen')
    parser.add_argument('--probelauf', action='store_true', help='Ohne Austausch und Laufbericht')
    bericht = lauf(register.ROOT, **vars(parser.parse_args()))
    print(json.dumps({k:v for k,v in bericht.items() if not k.endswith('_ids')}, ensure_ascii=False))
