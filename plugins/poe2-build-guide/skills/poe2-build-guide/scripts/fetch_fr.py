"""Noms officiels FRANÇAIS (poe2db.tw/fr) des gemmes et passifs d'un build + icônes des gemmes.

Usage : python -I fetch_fr.py <config.json> <dossier_du_build> <dossier_de_téléchargement_vide>
  - gemmes : toutes celles des paliers + cfg["extraGems"] (ex. compétence donnée par l'ascendance)
  - passifs : notables de stages.json (lancer make_build.py avant) + ascendance + cfg["extraNodes"]
    (pièges, alternatives citées dans le guide…)
Écrit <build>/fr.json et <build>/icones/<clé>.webp (clé = slug en minuscules sans suffixe I/II/III,
ex. "Swift Affliction II" -> swift_affliction). Les pages HTML téléchargées vont dans le 3e dossier
(données non fiables : ne jamais exécuter de code depuis ce dossier).

La page poe2db d'un élément : https://poe2db.tw/fr/<Nom_anglais_avec_underscores> (apostrophes retirées).
Nom FR = og:title ; stats FR = og:description ; icône de gemme = 1er lien .../skillicons/....webp.
"""
import sys, os, json, re, html, time, urllib.request


def slug(name):
    return name.replace("'", '').replace(' ', '_')


def icon_key(name):
    return re.sub(r'_(i|ii|iii|iv)$', '', slug(name).lower())


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return open(dest, 'rb').read()
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    b = urllib.request.urlopen(req, timeout=30).read()
    open(dest, 'wb').write(b); time.sleep(0.3)
    return b


def page(name, dl):
    t = get('https://poe2db.tw/fr/' + slug(name), os.path.join(dl, slug(name) + '.html')).decode('utf-8', 'replace')
    ti = re.search(r'og:title" content="([^"]*)"', t)
    de = re.search(r'og:description" content="([^"]*)"', t, re.S)
    ic = re.search(r'cdn\.poe2db\.tw/image/art/2dart/skillicons/[^"\' ]+?\.webp', t, re.I)
    if not ti or 'PoE2DB' in ti.group(1):
        return None
    return dict(fr=html.unescape(ti.group(1)).strip(),
                stats=[l.strip() for l in html.unescape(de.group(1)).split('\n') if l.strip()] if de else [],
                icon='https://' + ic.group(0) if ic else None)


def main():
    cfg = json.load(open(sys.argv[1], encoding='utf-8'))
    bdir, dl = sys.argv[2], sys.argv[3]
    os.makedirs(dl, exist_ok=True); os.makedirs(os.path.join(bdir, 'icones'), exist_ok=True)
    gems = []
    for st in cfg['stages']:
        for s in st['skills']:
            for g in s['gems']:
                if g not in gems: gems.append(g)
    gems += [g for g in cfg.get('extraGems', []) if g not in gems]
    stages = json.load(open(os.path.join(bdir, 'stages.json'), encoding='utf-8'))
    nodes = []
    for lst in stages['notables']:
        nodes += [n for n in lst if n not in nodes]
    for st in cfg['stages']:
        nodes += [n for n in st.get('asc', []) if n not in nodes]
    nodes += [n for n in cfg.get('extraNodes', []) if n not in nodes]
    out = {'gems': {}, 'nodes': {}}; miss = []
    for g in gems:
        p = page(g, dl)
        if not p: miss.append(g); continue
        k = icon_key(g); f = os.path.join(bdir, 'icones', k + '.webp')
        if p['icon']:
            b = get(p['icon'], f)
            if not (b[:4] == b'RIFF' and b[8:12] == b'WEBP'):
                os.remove(f); print('icône non webp :', g); k = None
        out['gems'][g] = dict(fr=p['fr'], icon=k)
    for n in nodes:
        p = page(n, dl)
        if not p: miss.append(n); continue
        out['nodes'][n] = dict(fr=p['fr'], stats=cfg.get('frOverrides', {}).get(n, p['stats']))  # page homonyme : corriger à la main
    json.dump(out, open(os.path.join(bdir, 'fr.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in {**out['gems'], **out['nodes']}.items():
        print(f'{k} -> {v["fr"]}')
    if miss:
        print('\nINTROUVABLES sur poe2db (chercher le bon slug à la main, ex. via la page Skill_Gems) :', miss)


if __name__ == '__main__':
    main()
