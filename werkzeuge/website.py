#!/usr/bin/env python3
"""Ausgaben mit den Quelldaten abgleichen und die Dateien für GitHub Pages auswählen."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import register
from werkzeuge.aktualisieren import ausgaben_pruefen


SEITE = {'index.html': register.HTML, register.DB: register.DB, register.CSV: register.CSV}


def gleiches_sqlite(original, neu):
    """Unterschiedliche SQLite-Versionen dürfen dieselben Daten anders speichern."""
    with closing(sqlite3.connect(original.as_uri()+'?mode=ro', uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS vergleich', (neu.as_uri()+'?mode=ro',))
        if db.execute('PRAGMA main.user_version').fetchone() != db.execute('PRAGMA vergleich.user_version').fetchone():
            raise ValueError('Andere SQLite-Schemaversion')
        tabellen = ['dokumente', 'dokument_tags', 'dokument_normen', 'weitere_quellen',
                    'ki_rechtsgebiete', 'dsgvo_bezug', 'zusammenhaenge', 'verzeichnislinks',
                    'metadaten', 'volltext', 'register', 'ki_register', 'abdeckung']
        for t in tabellen:
            for a,b in [('main','vergleich'), ('vergleich','main')]:
                if db.execute(f'SELECT * FROM {a}.{t} EXCEPT SELECT * FROM {b}.{t} LIMIT 1').fetchone():
                    raise ValueError(f'Abweichung in {t}')


def pruefen(root):
    docs = ausgaben_pruefen(root)
    with tempfile.TemporaryDirectory() as tmp:
        neu = Path(tmp)
        register.bauen(neu, root/'daten')
        for name in (register.HTML, register.CSV):
            if (root/name).read_bytes() != (neu/name).read_bytes():
                raise ValueError(f'{name} ist nicht aktuell')
        gleiches_sqlite(root/register.DB, neu/register.DB)
    return len(docs)


def git_objekt(daten):
    return hashlib.sha1(b'blob '+str(len(daten)).encode()+b'\0'+daten).hexdigest()


def webdateien(root, ziel=None):
    objekte = {}
    if ziel:
        ziel.mkdir(parents=True, exist_ok=True)
        if any(ziel.iterdir()):
            raise ValueError('Bitte ein leeres Ziel für die Website verwenden')
    for name, quelle in SEITE.items():
        pfad = root/quelle
        objekte[name] = git_objekt(pfad.read_bytes())
        if ziel:
            shutil.copyfile(pfad, ziel/name)
    if ziel:
        (ziel/'.nojekyll').touch()
    objekte['.nojekyll'] = git_objekt(b'')
    return objekte


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ziel', type=Path, help='Statische Website in einen leeren Ordner kopieren')
    args = parser.parse_args()
    print(pruefen(register.ROOT), 'Dokumente geprüft')
    print(json.dumps(webdateien(register.ROOT, args.ziel), indent=2))
