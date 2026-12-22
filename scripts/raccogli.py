#!/usr/bin/env python3
"""Scarica dal sito di Textor (cesura.info) il TEI-XML di tutte le edizioni pubbliche,
le divide per fonte, scrive l'elenco e prepara un archivio .tar.gz per ogni fonte.
Uso: python3 scripts/raccogli.py <cartella di lavoro>"""
import csv, json, os, re, sys, tarfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = 'https://www.cesura.info'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
UA = {'User-Agent': 'textor-edizioni-xml (GitHub Actions; cesura.info)'}
DINAMICO = set(open(os.path.join(os.path.dirname(__file__), 'tei-dinamico.txt')).read().split())

def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    raise err

eds = json.loads(get(BASE + '/textor/api.php?v1=editions'))
eds = eds.get('editions', eds) if isinstance(eds, dict) else eds
slugs = {e['slug'] for e in eds}
# fonte di ogni edizione: dalla biblioteca del portale (data-fonte di ogni scheda)
html = get(BASE + '/textor/portale.php?pag=biblioteca').decode('utf-8', 'replace')
fonte = {}
for card in html.split('<li class="ed-card"')[1:]:
    m = re.search(r'data-fonte="([^"]*)"', card)
    hs = [h for h in re.findall(r'href="[^"]*?/(?:textor|edizioni)/([a-z0-9][a-z0-9\-]*)', card) if h in slugs]
    if m and hs and hs[0] not in fonte:
        fonte[hs[0]] = m.group(1) or 'altro'

def xml_ok(b):
    return b and len(b) > 200 and re.search(rb'<\?xml|<TEI', b[:400])

def scarica(e):
    s = e['slug']; f = fonte.get(s, 'altro')
    statico = f'{BASE}/edizioni/{s}/downloads/{s}.xml'
    dinamico = f'{BASE}/textor/sito.php?e={urllib.parse.quote(s)}&data=tei'
    for u in ([dinamico, statico] if s in DINAMICO else [statico, dinamico]):
        try:
            b = get(u, 2)
            if xml_ok(b):
                p = os.path.join(OUT, 'xml', f, s + '.xml'); os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'wb').write(b); return (s, f, len(b))
        except Exception:
            pass
    return (s, f, 0)

with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(scarica, eds))
ok = {s: (f, n) for s, f, n in res if n}
manca = [s for s, f, n in res if not n]
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'elenco.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['slug', 'fonte', 'autore', 'titolo', 'curatori', 'doi', 'file', 'byte', 'pagina'])
    for e in sorted(eds, key=lambda e: (fonte.get(e['slug'], 'altro'), e['slug'])):
        if e['slug'] in ok:
            f, n = ok[e['slug']]
            w.writerow([e['slug'], f, e.get('author') or '', re.sub(r'<[^>]+>', '', e.get('title') or ''), e.get('editors') or '', e.get('doi') or '', f'{f}/{e["slug"]}.xml', n, e.get('url') or ''])
cont = {}
for s, (f, n) in ok.items(): cont[f] = cont.get(f, 0) + 1
for f in sorted(cont):
    with tarfile.open(os.path.join(OUT, f'textor-xml-{f}.tar.gz'), 'w:gz') as t:
        t.add(os.path.join(OUT, 'xml', f), arcname=f)
json.dump({'data': time.strftime('%Y-%m-%d'), 'edizioni': len(eds), 'scaricate': len(ok), 'per_fonte': cont, 'mancanti': manca},
          open(os.path.join(OUT, 'riepilogo.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'edizioni': len(eds), 'scaricate': len(ok), 'per_fonte': cont, 'mancanti': len(manca)}))
