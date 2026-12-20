"""Ce qui change dans les gemmes d'un palier à l'autre, et les Châsses de Gemme de soutien à débloquer.

Usage : python -I gem_changes.py <config.json> <dossier_du_build> [<dossier_de_téléchargement>]
Lit les `skills` de chaque palier de la config et <build>/fr.json (fetch_fr.py, à lancer avant).
Écrit <build>/gemmes.json, lu par assets/gem-changes.js sur la page.
Avec un dossier de téléchargement, récupère aussi les images des Orbes de joaillier (poe2db) dans
<build>/icones/objets/.

Règles du jeu (1.0) :
- une Gemme d'aptitude a 2 Châsses de Gemme de soutien au départ ;
- Orbe de joaillier mineur : passe à 3, majeur : à 4, parfait : à 5 (maximum) ;
- les châsses restent sur la gemme : seule une NOUVELLE gemme active repart de 2 ;
- chaque gemme de soutien n'existe qu'en un exemplaire sur le personnage : elle se déplace d'un groupe à l'autre.
Changements détectés par palier : gemme active ajoutée ou retirée, soutien ajouté, retiré, déplacé,
rang supérieur (I -> II), niveau des gemmes d'aptitude, châsses à ajouter (avec l'orbe correspondant).
"""
import sys, os, re, json, html, time, urllib.request

BASE_SOCKETS, MAX_SOCKETS = 2, 5
ORBS = {3: ('Lesser Jeweller\'s Orb', 'Orbe de joaillier mineur', 'Lesser_Jewellers_Orb'),
        4: ('Greater Jeweller\'s Orb', 'Orbe de joaillier majeur', 'Greater_Jewellers_Orb'),
        5: ('Perfect Jeweller\'s Orb', 'Orbe de joaillier parfait', 'Perfect_Jewellers_Orb')}
RANK = re.compile(r'\s+(I|II|III|IV|V)$')


def base(g):
    return RANK.sub('', g)


def rank(g):
    m = RANK.search(g)
    return m.group(1) if m else ''


def orb_icons(bdir, dl):
    os.makedirs(dl, exist_ok=True)
    out = os.path.join(bdir, 'icones', 'objets'); os.makedirs(out, exist_ok=True)
    for n, (_, _, slug) in ORBS.items():
        dst = os.path.join(out, slug.lower() + '.webp')
        if os.path.exists(dst):
            continue
        try:
            req = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
            page = req(f'https://poe2db.tw/fr/{slug}').decode('utf-8', 'replace')
            open(os.path.join(dl, slug + '.html'), 'w', encoding='utf-8').write(page)
            m = re.search(r'og:image" content="([^"]+)"', page)
            if m:
                open(dst, 'wb').write(req(html.unescape(m.group(1))))
            time.sleep(0.5)
        except Exception as e:
            print(f'image de {slug} non récupérée : {e}')


def main():
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); bdir = sys.argv[2]
    frp = os.path.join(bdir, 'fr.json')
    fr = json.load(open(frp, encoding='utf-8'))['gems'] if os.path.exists(frp) else {}
    names, missing = {}, set()
    sockets = {}          # gemme active -> châsses déjà ouvertes
    prev_groups, prev_lvl = None, None
    stages = []
    for si, st in enumerate(cfg['stages']):
        groups = [(g['gems'][0], g['gems'][1:], g.get('label', g['gems'][0]), bool(g.get('main'))) for g in st['skills']]
        for a, sup, _, _ in groups:
            for g in [a] + sup:
                if g in fr: names[g] = fr[g]
                else: missing.add(g)
        ch, orbs = [], {}
        cur_act = {a for a, *_ in groups}
        if prev_groups is not None:
            prev_act = {a for a, *_ in prev_groups}
            prev_sup = {s: a for a, sup, *_ in prev_groups for s in sup}
            cur_sup = {s: a for a, sup, *_ in groups for s in sup}
            for a in [a for a, *_ in prev_groups if a not in cur_act]:
                ch.append(dict(t='actOut', g=a))
                sockets.pop(a, None)
            for a, *_ in groups:
                if a not in prev_act:
                    ch.append(dict(t='actIn', g=a))
            prev_by_base = {base(s): s for s in prev_sup}
            for s, a in cur_sup.items():
                if s in prev_sup:
                    if prev_sup[s] != a:
                        ch.append(dict(t='move', g=s, frm=prev_sup[s], to=a))
                elif base(s) in prev_by_base and base(s) != s:
                    old = prev_by_base[base(s)]
                    ch.append(dict(t='rank', g=s, old=old, to=a, frm=prev_sup[old]))
                else:
                    ch.append(dict(t='supIn', g=s, to=a))
            for s, a in prev_sup.items():
                if s not in cur_sup and not any(base(x) == base(s) and x != s for x in cur_sup):
                    ch.append(dict(t='supOut', g=s, frm=a))
        lvl = st.get('gemLevel')
        if prev_lvl is not None and lvl and lvl != prev_lvl:
            ch.append(dict(t='level', old=prev_lvl, new=lvl))
        out_groups = []
        for a, sup, label, main in groups:
            need = len(sup)
            if need > MAX_SOCKETS:
                raise SystemExit(f'palier {si + 1} : {a} a {need} soutiens, {MAX_SOCKETS} châsses au maximum')
            had = sockets.get(a, BASE_SOCKETS)
            if need > had:
                for n in range(had + 1, need + 1):
                    orbs[n] = orbs.get(n, 0) + 1
                ch.append(dict(t='socket', g=a, old=had, new=need))
                had = need
            sockets[a] = had
            out_groups.append(dict(active=a, supports=sup, label=label, main=main, sockets=had))
        stages.append(dict(title=st.get('title', f'Palier {si + 1}'), level=st.get('level'), gemLevel=lvl,
                           first=prev_groups is None, changes=ch, groups=out_groups,
                           orbs=[dict(n=n, en=ORBS[n][0], fr=ORBS[n][1], icon=ORBS[n][2].lower(), count=c)
                                 for n, c in sorted(orbs.items())]))
        prev_groups, prev_lvl = groups, lvl or prev_lvl
    if len(sys.argv) > 3:
        orb_icons(bdir, sys.argv[3])
    json.dump(dict(stages=stages, names=names, maxSockets=MAX_SOCKETS),
              open(os.path.join(bdir, 'gemmes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for i, s in enumerate(stages):
        kinds = {}
        for c in s['changes']: kinds[c['t']] = kinds.get(c['t'], 0) + 1
        orb = ', '.join(f"{o['count']} × {o['fr']}" for o in s['orbs'])
        print(f"palier {i + 1} : {'départ' if s['first'] else (kinds or 'aucun changement')}{' | ' + orb if orb else ''}")
    if missing:
        print('Sans nom français (lancer fetch_fr.py ou ajouter à extraGems) :', ', '.join(sorted(missing)))


if __name__ == '__main__':
    main()
