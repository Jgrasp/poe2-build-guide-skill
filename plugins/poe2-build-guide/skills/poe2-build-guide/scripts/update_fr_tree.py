"""Traductions FR officielles de tout l'arbre des passifs (noms et lignes de stats) -> assets/fr_stats.json.

Usage : python -I update_fr_tree.py <dossier_de_téléchargement_vide> [version poe2db, défaut 1.0] [version PoB, défaut 1_0]
Source : poe2db.tw/data/passive-skill-tree/<version>/data_us.json et data_fr.json (données du jeu : texte du
client anglais et du client français), appariés par id de nœud et rang de ligne, variantes de classe comprises
(skillOverrides). Tous les nœuds : petits, notables, keystones, joyaux, ascendances.
Les entrées déjà présentes que poe2db ne couvre pas sont gardées (ex. départs de classe « (départ) »).
Affiche les conflits (une même ligne anglaise traduite de deux façons) et la couverture sur l'arbre de PoB,
classe par classe. À relancer à chaque nouvelle version de l'arbre.
"""
import sys, os, re, json, urllib.request
from collections import Counter, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'poe2-build-calc', 'scripts'))
import pob_data as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'fr_stats.json')


def get(url, dest):
    if not os.path.exists(dest):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        open(dest, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    return json.load(open(dest, encoding='utf-8'))


def clean(s):
    """« [Spell|Sorts] » -> « Sorts », « [Presence] » -> « Presence », « <underline>{Scapegoat} » -> « Scapegoat »,
    puce de début de ligne retirée (PoB écrit « First Trap: … » sans « • »)."""
    s = re.sub(r'\[([^\]|]*)\|([^\]]*)\]', r'\2', s)
    s = re.sub(r'\[([^\]]*)\]', r'\1', s)
    s = re.sub(r'<[^>]*>\{([^}]*)\}', r'\1', s)
    return re.sub(r'^[\s•]+', '', s).strip()


def nums(s):
    return sorted(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(\d),(\d)', r'\1.\2', s)))


def entry_pairs(e, f):
    """Une ligne de stats poe2db peut tenir sur plusieurs lignes, coupées différemment en anglais et en français.
    Ligne à ligne seulement si les deux ont le même nombre de lignes avec les mêmes nombres ; sinon la phrase
    entière, sur la 1re ligne anglaise (les suivantes -> '' : rien à afficher en plus)."""
    el = [clean(x) for x in e.split('\n') if clean(x)]
    fl = [clean(x) for x in f.split('\n') if clean(x)]
    if not el or not fl:
        return []
    out = [(' '.join(el), ' '.join(fl)), ('\n'.join(el), ' '.join(fl))]
    if len(el) == len(fl) and all(nums(a) == nums(b) for a, b in zip(el, fl)):
        out += list(zip(el, fl))
    elif len(el) > 1:
        out += [(el[0], ' '.join(fl))] + [(x, '') for x in el[1:]]
    return out


def pairs(us, fr):
    """[(id, nom EN, nom FR, [(ligne EN, ligne FR)])] pour chaque nœud et chaque variante de classe."""
    out, bad = [], 0
    for key in ('nodes', 'skillOverrides'):
        for i, u in us[key].items():
            f = fr[key].get(i)
            if not f or not u.get('name'):
                continue
            ue, fe = u.get('stats', []), f.get('stats', [])
            ne, nf = clean(u['name']), clean(f['name'])
            if nf == ne and [clean(x) for x in fe] == [clean(x) for x in ue]:
                continue  # rien de traduit : poe2db n'a pas encore le texte français de ce nœud
            if len(ue) != len(fe):
                bad += 1; ue = fe = []
            ss = [p for e, f2 in zip(ue, fe) for p in entry_pairs(e, f2)]
            out.append((i, ne, nf, ss))
    return out, bad


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dl = sys.argv[1]; ver = sys.argv[2] if len(sys.argv) > 2 else '1.0'; pver = sys.argv[3] if len(sys.argv) > 3 else '1_0'
    os.makedirs(dl, exist_ok=True)
    base = f'https://poe2db.tw/data/passive-skill-tree/{ver}/data_'
    us = get(base + 'us.json', os.path.join(dl, f'data_{ver}_us.json'))
    fr = get(base + 'fr.json', os.path.join(dl, f'data_{ver}_fr.json'))
    pr, bad = pairs(us, fr)
    names, stats = defaultdict(Counter), defaultdict(Counter)
    for _, ne, nf, ss in pr:
        names[ne][nf] += 1
        for se, sf in ss:
            stats[se][sf] += 1
    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'names': {}, 'stats': {}}
    def best(k, c):  # un nom identique en anglais (« Intelligence ») est gardé s'il n'y a rien d'autre
        d = Counter({v: n for v, n in c.items() if v != k and v}) or Counter({v: n for v, n in c.items() if v}) or c
        return d.most_common(1)[0][0]
    new_n = {k: best(k, c) for k, c in names.items()}
    new_s = {k: v for k, c in stats.items() if (v := best(k, c)) != k}  # ligne restée en anglais : pas une traduction
    # départs de classe et d'ascendance : nom de la classe en français + « (départ) »
    t = P._read(rf'TreeData\{pver}\tree.lua')
    for cu, cf in zip(us['classes'], fr['classes']):
        new_n[cu['name'].upper()] = cf['name'] + ' (départ)'
        for au, af in zip(cu.get('ascendancies', []), cf.get('ascendancies', [])):
            if au.get('name') and af.get('name'):
                new_n[au['name']] = af['name'] + ' (départ)'
    # PoB et poe2db n'ont pas toujours la même version du texte anglais (« … Efficiency » / « … Efficiency of
    # Skills ») : pour une ligne de PoB sans traduction, ligne poe2db du même nœud avec les mêmes nombres
    # et au moins la moitié des mots en commun
    by_id = defaultdict(list)
    for i, ne, nf, ss in pr:
        by_id[int(i)] += [(ne, nf, ss)]
    classes = sorted(set(re.findall(r'\n\t\t\t\t(\w+)=\{\n\t\t\t\t\t(?:icon|id)=', t)))
    words = lambda s: set(re.findall(r'[a-z]+', s.lower()))
    drift = 0
    for cls in [None] + classes:
        N, _ = P.tree(pver, cls)
        for nid, n in N.items():
            if n['t'] == 'o' or n['q'] or nid not in by_id:
                continue
            cands = [(se, sf) for _, _, ss in by_id[nid] for se, sf in ss if sf and sf != se]
            for s in (x.strip() for x in n['s']):
                if s in new_s or not s:
                    continue
                ok = [(len(words(s) & words(se)) / max(1, len(words(s) | words(se))), sf) for se, sf in cands if nums(se) == nums(s)]
                ok = [x for x in ok if x[0] >= 0.5]
                if ok:
                    new_s[s] = max(ok)[1]; drift += 1
    conf = [(k, dict(c)) for d in (names, stats) for k, c in d.items() if len([v for v in c if v != k]) > 1]
    kept_n = {k: v for k, v in old.get('names', {}).items() if k not in new_n}
    kept_s = {k: v for k, v in old.get('stats', {}).items() if k not in new_s}
    res = {'_note': ("Noms et lignes des nœuds de l'arbre en français : texte officiel du client, tiré des données "
                     f"poe2db de l'arbre {ver} par scripts/update_fr_tree.py (à relancer à chaque nouvel arbre). "
                     "Les entrées absentes de poe2db (départs de classe) sont écrites à la main."),
           'names': dict(sorted({**kept_n, **new_n}.items())), 'stats': dict(sorted({**kept_s, **new_s}.items()))}
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(pr)} nœuds et variantes appariés ({bad} sans le même nombre de lignes, ignorés) -> '
          f'{len(res["names"])} noms, {len(res["stats"])} lignes ; gardées à la main : {sorted(kept_n)} + {len(kept_s)} lignes')
    print(f'{drift} lignes de PoB rattachées à une formulation poe2db voisine (mêmes nombres, même nœud)')
    print(f'{len(conf)} conflits (la traduction la plus fréquente est gardée)', conf[:8])
    # couverture : chaque classe de PoB (variantes de nœuds comprises), nœuds affichables
    for cls in [None] + classes:
        N, _ = P.tree(pver, cls)
        miss_n, miss_s, tot, where = Counter(), Counter(), 0, Counter()
        for n in N.values():
            if n['t'] == 'o' or n['q'] or not n['n']:
                continue
            tot += 1
            if n['n'].strip() not in res['names'] or any(s.strip() not in res['stats'] for s in n['s']):
                where[n['a'] or {'m': 'petits nœuds', 'n': 'notables', 'k': 'keystones', 'j': 'joyaux', 's': 'départs'}[n['t']]] += 1
            if n['n'].strip() not in res['names']: miss_n[n['n']] += 1
            for s in n['s']:
                if s.strip() not in res['stats']: miss_s[s] += 1
        print(f'{cls or "(générique)"} : {tot} nœuds, noms manquants {sum(miss_n.values())}, lignes manquantes {sum(miss_s.values())}',
              dict(where.most_common()) if cls is None else '')


main()
