PRAGMA foreign_keys=ON;
PRAGMA user_version=2;
CREATE TABLE metadaten (schluessel TEXT PRIMARY KEY, wert TEXT NOT NULL);
CREATE TABLE dokumente (
    id TEXT PRIMARY KEY,
    titel TEXT NOT NULL CHECK (length(trim(titel)) > 0),
    datum TEXT NOT NULL CHECK(length(datum) IN (4,7,10)),
    raum TEXT NOT NULL,
    bereich TEXT NOT NULL,
    art TEXT NOT NULL CHECK(length(trim(art)) > 0),
    instanz TEXT NOT NULL CHECK(length(trim(instanz)) > 0),
    kennung TEXT,
    ecli TEXT UNIQUE,
    celex TEXT UNIQUE,
    quelle TEXT UNIQUE NOT NULL CHECK (quelle LIKE 'https://%'),
    zusammenfassung TEXT NOT NULL CHECK (length(trim(zusammenfassung)) > 0),
    status TEXT,
    hinweis TEXT,
    verzeichnis TEXT,
    datenstand TEXT NOT NULL,
    datendatei TEXT NOT NULL,
    ki_bezug TEXT CHECK(ki_bezug IN ('Direkt','Grundlage')),
    ki_relevanz TEXT,
    CHECK((ki_bezug IS NULL) = (ki_relevanz IS NULL))
);
CREATE INDEX dokumente_datum ON dokumente(datum DESC);
CREATE INDEX dokumente_instanz ON dokumente(instanz,datum DESC);
CREATE INDEX dokumente_art ON dokumente(art,datum DESC);
CREATE INDEX dokumente_kennung ON dokumente(kennung);
CREATE TABLE dokument_tags (
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    tag TEXT NOT NULL CHECK(length(trim(tag))>0),
    PRIMARY KEY (dokument_id,tag)
);
CREATE INDEX tags_suche ON dokument_tags(tag,dokument_id);
CREATE TABLE dokument_normen (
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    norm TEXT NOT NULL CHECK(length(trim(norm))>0),
    PRIMARY KEY (dokument_id,norm)
);
CREATE INDEX normen_suche ON dokument_normen(norm,dokument_id);
CREATE TABLE weitere_quellen (
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    url TEXT NOT NULL CHECK (url LIKE 'https://%'),
    PRIMARY KEY (dokument_id,url)
);
CREATE TABLE dsgvo_bezug (
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    artikel INTEGER NOT NULL CHECK (artikel BETWEEN 1 AND 99),
    PRIMARY KEY (dokument_id,artikel)
);
CREATE INDEX artikel_suche ON dsgvo_bezug(artikel,dokument_id);
CREATE TABLE ki_rechtsgebiete (
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    rechtsgebiet TEXT NOT NULL,
    PRIMARY KEY (dokument_id,rechtsgebiet)
);
CREATE INDEX ki_gebiet_suche ON ki_rechtsgebiete(rechtsgebiet,dokument_id);
CREATE VIEW register AS
SELECT d.*,
    (SELECT group_concat(rechtsgebiet,' | ') FROM ki_rechtsgebiete WHERE dokument_id=d.id) AS ki_felder,
    (SELECT group_concat(tag,' | ') FROM dokument_tags WHERE dokument_id=d.id) AS tags,
    (SELECT group_concat(norm,' | ') FROM dokument_normen WHERE dokument_id=d.id) AS normen,
    (SELECT group_concat(url,' | ') FROM weitere_quellen WHERE dokument_id=d.id) AS weitere_quellen
FROM dokumente d;
CREATE VIEW ki_register AS SELECT * FROM register WHERE ki_bezug IS NOT NULL;
CREATE VIEW quellen AS
SELECT id AS dokument_id, quelle AS url, 'Hauptquelle' AS rolle FROM dokumente
UNION ALL SELECT dokument_id,url,'Zusatzquelle' FROM weitere_quellen;
CREATE VIEW bestand AS
SELECT bereich,instanz,art,count(*) AS anzahl,min(datum) AS von,max(datum) AS bis
FROM dokumente GROUP BY bereich,instanz,art;
CREATE VIRTUAL TABLE volltext USING fts5(
    id UNINDEXED, titel, kennung, instanz, art, tags, normen, zusammenfassung, ecli, celex, hinweis,
    ki_bezug, ki_felder, ki_relevanz,
    tokenize='unicode61 remove_diacritics 2'
);

-- Historische Momentaufnahme der zwölf im Quellenscan erfassten Rubriken.
CREATE TABLE verzeichnislinks (
    datum TEXT NOT NULL,
    rubrik TEXT NOT NULL,
    position INTEGER NOT NULL,
    verzeichnis TEXT NOT NULL,
    quelle TEXT NOT NULL,
    sha256_pdf TEXT CHECK(sha256_pdf IS NULL OR length(sha256_pdf)=64),
    PRIMARY KEY (datum,rubrik,position)
);
CREATE VIEW abdeckung AS
SELECT v.datum, v.rubrik, v.verzeichnis, count(*) AS verweise,
       count(DISTINCT v.quelle) AS unterschiedliche_urls,
       sum(EXISTS(SELECT 1 FROM quellen q WHERE q.url=v.quelle)) AS zugeordnet
FROM verzeichnislinks v GROUP BY v.datum,v.rubrik,v.verzeichnis;

CREATE TABLE zusammenhaenge (
    thema TEXT NOT NULL,
    dokument_id TEXT NOT NULL REFERENCES dokumente(id) ON DELETE CASCADE,
    PRIMARY KEY (thema, dokument_id)
);
CREATE INDEX dokument_themen ON zusammenhaenge(dokument_id);
