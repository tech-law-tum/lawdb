'use strict';
const byId=id=>document.getElementById(id);
const {dokumente,spalten,gebiete}=JSON.parse(byId('daten').textContent);
const dialog=byId('detail'), q=byId('q');
const lokal=location.protocol==='file:';
const online='https://tech-law-tum.github.io/lawdb/';
byId('offline').hidden=lokal;
if(lokal){
  for(const a of document.querySelectorAll('footer a[download]:not(#offline)')){
    a.href=new URL(a.getAttribute('href'),online).href;
  }
}
const norm=s=>String(s).toLowerCase().replace(/ß/g,'ss').normalize('NFD')
  .replace(/[\u0300-\u036f]/g,'').replace(/ds[\s-]*gvo/g,'dsgvo')
  .replace(/[^a-z0-9]+/g,' ').trim();
const strDatum=s=>s.split('-').reverse().join('.');
const zusammensetzen=(...a)=>a.filter(Boolean).join(' · ');
const namen={
  DSK:'Datenschutzkonferenz',EDSA:'Europäischer Datenschutzausschuss EDPB',
  EuGH:'Europäischer Gerichtshof Gerichtshof der Europäischen Union',
  EuG:'Gericht der Europäischen Union',BVerfG:'Bundesverfassungsgericht',
  BVerwG:'Bundesverwaltungsgericht',BGH:'Bundesgerichtshof',BAG:'Bundesarbeitsgericht',
  BFH:'Bundesfinanzhof',BfDI:'Bundesbeauftragte für den Datenschutz und die Informationsfreiheit',
  'Europäische Kommission':'EU-Kommission','Artikel-29-Datenschutzgruppe':'WP29'
};
const titelText=d=>[d.titel,d.kennung,d.ecli,d.celex,d.tags,d.normen,d.art,d.instanz,
  d.zusammenfassung,d.status,d.hinweis,d.datum,d.bereich,d.raum,namen[d.instanz],
  d.ki_bezug&&'KI Künstliche Intelligenz',d.ki_felder,d.ki_relevanz,
  ...d.artikel.map(n=>'Artikel '+n+' DSGVO')].filter(Boolean).join(' ');
const suchindex=new Map(dokumente.map(d=>[d.id,norm(titelText(d))]));
const stand=dokumente.reduce((s,d)=>s>d.datenstand?s:d.datenstand,'');
byId('stand').textContent='Stand '+strDatum(stand);
const optionen=[
  ['ki_bezug','KI-Bezug',d=>d.ki_bezug?[d.ki_bezug]:[]],
  ['bereich','Bereich',d=>[d.bereich]],['raum','Rechtsraum',d=>[d.raum]],
  ['art','Art des Dokuments',d=>[d.art]],['instanz','Instanz',d=>[d.instanz]],
  ['tags','Thema',d=>d.tags],['artikel','DSGVO-Artikel',d=>d.artikel.map(n=>'Art. '+n+' DSGVO')],
  ['jahr','Jahr',d=>[d.datum.slice(0,4)]],['gruppen','Zusammenhänge',d=>d.gruppen||[]]
];
const auswahl={}, groesse=15, kiKnopfe=new Map();
let kiWahl='';
const kiPasst=(d,feld)=>feld==='KI gesamt'?!!d.ki_bezug:!feld||d.ki_felder.includes(feld);
function themenleiste(){
  for(const feld of ['', 'KI gesamt',...gebiete]){
    const b=knopf(feld||'Gesamtbestand',()=>{
      kiWahl=feld;
      if(!feld)auswahl.ki_bezug.value='';
      aktualisieren();
    });
    const n=dokumente.filter(d=>kiPasst(d,feld)).length;
    b.append(element('span',String(n),'zahl'));
    b.title=({MDR:'Medizinprodukte',IVDR:'In-vitro-Diagnostika',Datenschutz:'KI und Datenschutz'})[feld]||feld||'Gesamtbestand';
    kiKnopfe.set(feld,b);byId('kiwahl').append(b);
  }
}
let treffer=[],seite=0;

function element(tag,txt='',cls=''){
  const e=document.createElement(tag);e.className=cls;e.textContent=txt;return e;
}
function knopf(txt,fn,cls=''){
  const e=element('button',txt,cls);e.type='button';e.addEventListener('click',fn);return e;
}
function link(txt,url,cls=''){
  const e=element('a',txt+' ↗',cls);e.href=url;e.rel='noopener noreferrer';e.target='_blank';return e;
}
function klasse(d){
  const t=element('span',d.art,'typ');t.dataset.b=d.bereich;return t;
}
function kopf(d){
  const k=element('div','','zeilenkopf'),datum=element('time',strDatum(d.datum));
  datum.dateTime=d.datum;k.append(datum,klasse(d),element('span',d.instanz));
  if(d.kennung)k.append(element('span',d.kennung,'az'));
  return k;
}
function oben(){
  if(window.innerWidth<=760)byId('ergebnisse').scrollIntoView();else window.scrollTo(0,0);
}
function setze(key,wert){
  if(dialog.open)dialog.close();
  if(key==='q')q.value=wert;else auswahl[key].value=wert;
  aktualisieren();oben();
}
function tags(d){
  const el=element('div','','tags');
  d.tags.forEach(t=>el.append(knopf(t,()=>setze('tags',t))));
  return el;
}
function kiInfo(d){
  const grundlage=d.ki_bezug==='Grundlage';
  const el=element('div','',grundlage?'kiinfo basis':'kiinfo');
  el.append(element('strong',zusammensetzen(grundlage?'Allgemeine Grundlage':'Direkter KI-Bezug',d.ki_felder.join(' · '))),d.ki_relevanz);
  return el;
}
function karte(d){
  const a=element('article'),h=element('h3'),t=tags(d);
  h.append(knopf(d.titel,()=>zeige(d)));
  a.append(kopf(d),h);
  if(d.status&&!['Endfassung','Veröffentlicht'].includes(d.status))a.append(element('span',d.status,'hinweis'));
  a.append(element('p',d.zusammenfassung));
  if(d.ki_bezug)a.append(kiInfo(d));
  t.append(link('Quelle',d.quelle));a.append(t);return a;
}
function details(label,titel){
  const body=byId('inhalt');byId('kopf').textContent=label;
  const h=element('h2',titel);h.id='modalTitel';body.replaceChildren(h);return body;
}
function anzeigen(){dialog.showModal();dialog.scrollTop=0;}
function zeige(d){
  const b=details(zusammensetzen(d.bereich,d.raum),d.titel);
  b.append(kopf(d));
  if(d.status)b.append(element('div',d.status,'hinweis'));
  b.append(element('p',d.zusammenfassung));
  if(d.ki_bezug)b.append(kiInfo(d));
  b.append(tags(d));
  const dl=element('dl');
  for(const [k,v] of [['Normbezüge',d.normen.join(' · ')],['ECLI',d.ecli],['CELEX',d.celex],['Hinweis',d.hinweis],['Datenstand',strDatum(d.datenstand)]]){
    if(v)dl.append(element('dt',k),element('dd',v));
  }
  b.append(dl,element('h3','Quellen'));
  [d.quelle,...d.weitere_quellen].forEach((url,i)=>{
    const u=new URL(url);
    const prefix=i?'Zusatzquelle '+i:'Hauptquelle';
    const a=link(prefix+' · '+u.hostname.replace(/^www\./,'')+(/\.pdf$/i.test(u.pathname)?' (PDF)':''),url,'quelle');
    a.title=url;b.append(a);
  });
  if(d.verzeichnis)b.append(link('Amtliches Verzeichnis',d.verzeichnis,'quelle'));
  if(d.artikel.length){
    const t=element('div','','tags');
    d.artikel.forEach(n=>t.append(knopf('Art. '+n+' DSGVO',()=>setze('artikel','Art. '+n+' DSGVO'))));
    b.append(element('h3','Nach Artikel filtern'),t);
  }
  if(d.gruppen){
    b.append(element('h3','Zusammenhänge'));
    for(const gruppe of d.gruppen){
      const pfad=element('div');
      pfad.append(knopf(gruppe+' →',()=>{reset();setze('gruppen',gruppe);byId('sort').value='alt';aktualisieren();},'link'));
      b.append(pfad);
    }
  }
  anzeigen();
}
function bestand(){
  const b=details('Quellenarchiv · '+strDatum(stand),'Zum Bestand');
  b.append(element('p','Diese Sammlung enthält '+dokumente.length+' Dokumente zu Datenschutz und künstlicher Intelligenz mit Schwerpunkt Deutschland und EU. '+dokumente.filter(d=>d.ki_bezug).length+' davon sind für die KI-Recherche eingeordnet. Ein Dokument kann mehrere Rechtsgebiete betreffen.'));
  b.append(element('p','Die KI-Leiste filtert nach Rechtsgebiet. „Direkt“ bedeutet, dass die Quelle KI selbst behandelt. „Grundlage“ kennzeichnet übertragbare Regeln und Entscheidungen. Die Erläuterung zur KI-Relevanz ist eine redaktionelle Einordnung. MDR betrifft Medizinprodukte, IVDR die In-vitro-Diagnostik.'));
  const bezug=element('div','','downloads');
  bezug.append(link('SQLite herunterladen',online+'Datenschutz.sqlite'),link('Alle Dokumente als CSV',online+'Datenschutz.csv'));
  for(const a of bezug.children)a.download='';
  b.append(bezug);
  const dl=element('dl');
  for(const bereich of new Set(dokumente.map(d=>d.bereich))){
    dl.append(element('dt',String(dokumente.filter(d=>d.bereich===bereich).length)),element('dd',bereich));
  }
  b.append(dl,element('h3','Quellen einordnen'),
    element('p','Titel und Zusammenfassungen sind redaktionelle Kurzfassungen. Eine Stellungnahme kann einen Entwurf betreffen. Auch ältere Fassungen und aufgehobene Regelungen bleiben recherchierbar. Fehlende Statusangaben belegen keine aktuelle Gültigkeit.'),
    element('p','Das Datum bezeichnet je nach Quelle Entscheidung, Erlass, Dokumentstand oder Veröffentlichung. Einige Links führen zu amtlichen Pressemitteilungen. Übersetzungen und Anlagen finden sich bei den Zusatzquellen.'),
    element('h3','Suche und Export'),
    element('p','Die Suche kombiniert die eingegebenen Begriffe. Ein Klick auf einen Titel öffnet die Details. Unter „Zusammenhänge“ finden Sie thematisch verbundene Entscheidungen, Stellungnahmen und Rechtsakte. Der Artikelfilter erfasst ausdrücklich hinterlegte Normbezüge. CSV exportiert alle Treffer der aktuellen Auswahl.'),
    element('p','Die Suche verarbeitet Ihre Eingaben im Browser. Über die Links am Seitenende können Sie SQLite und CSV herunterladen. Die gespeicherte HTML-Datei funktioniert auch offline. Für externe Quellen ist eine Internetverbindung erforderlich.'),
    link('Dokumentation und Aktualisierung auf GitHub','https://github.com/tech-law-tum/lawdb#readme'));
  anzeigen();
}
function aufbauen(){
  for(const [key,label,feld] of optionen){
    const div=element('div'),lab=element('label',label),sel=element('select');
    lab.htmlFor=sel.id=key;
    const werte=[...new Set(dokumente.flatMap(feld))].sort((a,b)=>a.localeCompare(b,'de',{numeric:true}));
    if(key==='jahr')werte.reverse();
    sel.add(new Option('Alle',''));
    werte.forEach(t=>sel.add(new Option(({DE:'Deutschland',EU:'Europäische Union',INT:'International',FR:'Frankreich',IT:'Italien',AT:'Österreich',NL:'Niederlande',ES:'Spanien',IE:'Irland'})[t]||t,t)));
    sel.onchange=aktualisieren;
    auswahl[key]=sel;div.append(lab,sel);byId('filter').append(div);
  }
}
function reset(){
  kiWahl='';
  Object.values(auswahl).forEach(s=>s.value='');q.value='';byId('sort').value='neu';aktualisieren();
}
function aktualisieren(){
  const text=norm(q.value).replace(/\bgdpr\b/g,'dsgvo');
  const artikelWunsch=text.match(/(?:^| )(?:art|artikel) (\d{1,2}) dsgvo(?: |$)/);
  const worte=text.replace(/\bauskunftsrecht\b/g,'auskunft').split(' ').filter(Boolean);
  const aktiv=byId('aktiv');aktiv.replaceChildren();
  for(const [k,b] of kiKnopfe)b.setAttribute('aria-pressed',String(k===kiWahl));
  if(kiWahl)aktiv.append(knopf((kiWahl==='KI gesamt'?kiWahl:'KI · '+kiWahl)+'  ×',()=>{kiWahl='';aktualisieren();}));
  treffer=dokumente.filter(d=>{
    if(!kiPasst(d,kiWahl))return false;
    if(artikelWunsch&&!d.artikel.includes(Number(artikelWunsch[1])))return false;
    const text=suchindex.get(d.id);
    return worte.every(w=>{
      if(w==='ki')return text.includes('kunstliche intelligenz')||/\bki\b/.test(text);
      if(/^\d+$/.test(w)||w.length<=2)return text.split(' ').includes(w);
      return text.includes(w);
    });
  });
  for(const [key,label,feld] of optionen){
    const sel=auswahl[key],v=sel.value;sel.classList.toggle('an',!!v);
    if(!v)continue;
    treffer=treffer.filter(d=>feld(d).includes(v));
    const k=knopf(v+'  ×',()=>setze(key,''));k.setAttribute('aria-label',label+' entfernen: '+v);aktiv.append(k);
  }
  if(byId('sort').value==='alt')treffer.reverse();
  if(byId('sort').value==='az')treffer.sort((a,b)=>a.titel.localeCompare(b.titel,'de'));
  byId('anzahl').textContent=treffer.length+' Treffer';
  byId('csv').disabled=!treffer.length;
  blaettern(0,false);
}
function blaettern(n,scroll=true){
  seite=n;
  const liste=byId('liste'),nav=byId('seiten');nav.replaceChildren();liste.replaceChildren();
  treffer.slice(n*groesse,(n+1)*groesse).forEach(d=>liste.append(karte(d)));
  if(!treffer.length){
    liste.append(element('p','Keine Dokumente für diese Auswahl. Versuchen Sie weniger Suchbegriffe oder Filter.'),knopf('Suche zurücksetzen',reset,'link'));
  }
  const seiten=Math.ceil(treffer.length/groesse);
  if(seiten>1){
    const vor=knopf('Zurück',()=>blaettern(seite-1),'weiter'),nach=knopf('Weiter',()=>blaettern(seite+1),'weiter');
    vor.disabled=seite===0;nach.disabled=seite+1===seiten;
    nav.append(vor,element('span','Seite '+(seite+1)+' von '+seiten),nach);
  }
  if(scroll)oben();
}
function zelle(v){
  let s=Array.isArray(v)?v.join(' | '):String(v??'');
  if(/^\s*[=+@-]/.test(s))s="'"+s;
  return '"'+s.replace(/"/g,'""')+'"';
}
function exportieren(){
  const zeilen=[spalten,...treffer.map(d=>spalten.map(k=>d[k]))];
  const inhalt=zeilen.map(row=>row.map(zelle).join(';')).join('\r\n');
  const url=URL.createObjectURL(new Blob(['\ufeff',inhalt],{type:'text/csv;charset=utf-8'}));
  const a=element('a');a.href=url;a.download='Datenschutz-Auswahl.csv';document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),2000);
}
byId('csv').onclick=exportieren;byId('reset').onclick=reset;byId('sort').onchange=aktualisieren;
byId('info').onclick=bestand;byId('schliessen').onclick=()=>dialog.close();
dialog.onclick=e=>{if(e.target===dialog)dialog.close();};
q.oninput=aktualisieren;
document.addEventListener('keydown',e=>{
  if(e.key==='/'&&!dialog.open&&e.target!==q&&!e.altKey&&!e.ctrlKey&&!e.metaKey){e.preventDefault();q.focus();}
});
aufbauen();themenleiste();aktualisieren();
