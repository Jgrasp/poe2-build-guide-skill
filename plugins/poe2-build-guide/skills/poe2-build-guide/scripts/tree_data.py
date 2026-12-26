"""Données de l'arbre interactif de la page web (arbre.json).

Usage : python -I tree_data.py <config.json> <dossier_du_build>
Lit <build>/stages.json (make_build.py) et <build>/fr.json (fetch_fr.py, optionnel) +
assets/fr_stats.json (texte français officiel de tous les nœuds, produit par update_fr_tree.py).
Écrit <build>/arbre.json : zone de l'arbre autour des nœuds du build (marge 1400) + ascendance
+ nœuds par palier + rayons d'orbites (pour dessiner les arcs).
Affiche les lignes de stats des nœuds PRIS encore sans traduction (poe2db n'a pas encore le texte français
de quelques nœuds récents) : relancer update_fr_tree.py, sinon les ajouter à la main dans
assets/fr_stats.json (tournures du client FR) puis relancer.
"""
import sys, os, json, zlib, base64, re
# pob_data.py appartient au skill de calcul (poe2-build-calc), installé à côté de celui-ci
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'poe2-build-calc', 'scripts'))
import pob_data as P

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); bdir = sys.argv[2]
    v = cfg.get('treeVersion', '1_0')
    P.set_class(cfg['className'])  # nœuds qui changent selon la classe
    N, R = P.tree(v)
    st = json.load(open(os.path.join(bdir, 'stages.json'), encoding='utf-8'))
    frp = os.path.join(bdir, 'fr.json')
    fr = json.load(open(frp, encoding='utf-8'))['nodes'] if os.path.exists(frp) else {}
    shared = json.load(open(os.path.join(HERE, '..', 'assets', 'fr_stats.json'), encoding='utf-8'))
    final = set().union(*st['stages'])  # tous les paliers : une refonte peut rendre des nœuds
    main_ids = [i for i in final if not N[i]['a']]
    xs = [N[i]['x'] for i in main_ids]; ys = [N[i]['y'] for i in main_ids]
    M = cfg.get('treeMargin', 1400)
    box = (min(xs) - M, min(ys) - M, max(xs) + M, max(ys) + M)
    keep = {i for i, n in N.items() if not n['a'] and not n.get('q') and n['n'] and box[0] <= n['x'] <= box[2] and box[1] <= n['y'] <= box[3]}
    ascn = {i for i, n in N.items() if n['a'] == cfg['ascendClassName']}
    missing = set()

    def pack(ids):
        d = {}
        for i in ids:
            n = N[i]
            e = dict(x=n['x'], y=n['y'], t=n['t'], n=n['n'], s=n['s'], c=[[c, o] for c, o in n['c'] if c in ids])
            if n['n'] in fr:
                e['fr'] = fr[n['n']]['fr']; e['fs'] = fr[n['n']]['stats']
            elif n['n'].strip() in shared['names'] and all(s.strip() in shared['stats'] for s in n['s']):
                # '' = suite d'une phrase que le français écrit en entier sur la ligne précédente
                e['fr'] = shared['names'][n['n'].strip()]; e['fs'] = [x for x in (shared['stats'][s.strip()] for s in n['s']) if x]
            elif i in final:
                missing.update(s for s in n['s'] if s.strip() not in shared['stats'])
                if n['n'].strip() not in shared['names']: missing.add('NOM: ' + n['n'])
            d[str(i)] = e
        return d

    # attribut de chaque nœud « +5 » palier par palier, lu dans paliers/palier-N.code (un nœud peut changer
    # d'attribut à une refonte : Dextérité aux paliers 8-9, Intelligence au palier 10, par exemple)
    attrS = []
    for k in range(1, len(st['stages']) + 1):
        f = os.path.join(bdir, 'paliers', f'palier-{k}.code')
        if not os.path.exists(f): attrS = None; break
        c = open(f).read().strip()
        x = zlib.decompress(base64.urlsafe_b64decode(c + '=' * (-len(c) % 4))).decode('utf-8')
        m = re.search(r'<AttributeOverride([^>]*)/?>', x); d = {}
        for a in ('str', 'dex', 'int'):
            v = re.search(a + r'Nodes="([^"]*)"', m.group(1)) if m else None
            d.update({i: a for i in (v.group(1).split(',') if v else []) if i})
        attrS.append(d)
    out = dict(box=box, radii=R, nodes=pack(keep), asc=pack(ascn), stages=st['stages'],
               attr=st.get('attributes', {}), attrS=attrS,
               classFr=cfg.get('classFr', cfg['className']), ascFr=cfg.get('ascendFr', cfg['ascendClassName']))  # nœud d'attribut -> int / str / dex (à afficher : PoB et le jeu demandent de choisir)
    json.dump(out, open(os.path.join(bdir, 'arbre.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'arbre.json : {len(keep)} nœuds, {len(ascn)} ascendance, {os.path.getsize(os.path.join(bdir, "arbre.json")) // 1024} Ko')
    if missing:
        print('\nÀ TRADUIRE dans assets/fr_stats.json (nœuds pris sans texte FR) :')
        for s in sorted(missing): print('  ', s)


if __name__ == '__main__':
    main()
