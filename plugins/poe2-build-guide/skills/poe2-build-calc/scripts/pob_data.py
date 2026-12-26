"""Lecture des données de PoB PoE2 installé (gemmes, arbre 1.0 avec positions) + calcul de chemins.

Bibliothèque utilisée par les autres scripts. Aucune dépendance externe.
Chemin PoB : %APPDATA%\\Path of Building Community (PoE2)  (surchargeable via POB_DIR).
"""
import os, re, math, collections, functools

POB_DIR = os.environ.get('POB_DIR') or os.path.expandvars(r'%APPDATA%\Path of Building Community (PoE2)')


def _read(rel):
    return open(os.path.join(POB_DIR, rel), encoding='utf-8').read()


@functools.lru_cache(None)
def gems():
    """nom anglais -> {gameId, variantId, skillId, tier, type, tags, family, lineage}. Tier = palier de la gemme (niveau requis : voir GEM_LEVEL_REQ)."""
    t = _read(r'Data\Gems.lua')
    out = {}
    for m in re.finditer(r'\n\t\["([^"]+)"\] = \{(.*?)\n\t\},', t, re.S):
        b = m.group(2)
        g = lambda k: (re.search(k + r' = "?([^",\n]+)"?,', b) or [None, None])[1]
        n = g('name')
        if n and n not in out:
            out[n] = dict(gameId=g('gameId'), variantId=g('variantId'), skillId=g('grantedEffectId'),
                          tier=g('Tier'), type=g('gemType'), tags=g('tagString'),
                          family=g('gemFamily'), lineage='lineage = true' in b)
    return out


# niveau de gemme -> niveau de personnage requis (PoB 0.26)
GEM_LEVEL_REQ = {1: 1, 2: 3, 3: 6, 4: 10, 5: 14, 6: 18, 7: 22, 8: 26, 9: 31, 10: 36, 11: 41, 12: 46,
                 13: 52, 14: 58, 15: 64, 16: 66, 17: 72, 18: 78, 19: 84, 20: 90}


# rang (Tier) d'une gemme de soutien -> niveau de zone approximatif où les gemmes de soutien brutes de ce rang tombent
# (poe2wiki « Uncut gem », jeu 1.0 : rang 2 ~16, 3 ~33, 4 ~45, 5 ~55). À revérifier si le jeu change.
SUPPORT_TIER_LEVEL = {1: 1, 2: 16, 3: 33, 4: 45, 5: 55}


def max_gem_level(char_level):
    return max(g for g, req in GEM_LEVEL_REQ.items() if req <= char_level)


def _block(t, name):
    i = t.index('\t\t' + name + '={'); depth = 0
    for j in range(i, len(t)):
        if t[j] == '{': depth += 1
        elif t[j] == '}':
            depth -= 1
            if depth == 0: return t[i:j + 1]


CLASS = None  # classe du perso (ex. 'Witch') : les nœuds « isSwitchable » prennent sa variante


def set_class(cls):
    """À appeler avant tree() : sans ça, les nœuds qui changent selon la classe gardent leur version générique."""
    global CLASS
    CLASS = cls


def tree(version='1_0', cls=None):
    return _tree(version, cls or CLASS)


@functools.lru_cache(None)
def _tree(version, cls):
    """id -> dict(x, y, c=[(id, orbit)], n=nom, t=type, a=ascendance, s=[stats], start=bool,
    q=récompense de quête (nœud gratuit, PoB 0.27+), opts=[{effectId, n, s}] si la récompense est à choix).
    Types : k keystone, n notable, j joyau, s départ de classe, m petit nœud,
    o image seule (« Mastery » décorative : PoB ignore ses liens, PassiveTree.lua, on l'exclut des chemins).
    Positions calculées comme PassiveTree.lua:ProcessNode."""
    t = _read(rf'TreeData\{version}\tree.lua')
    angles = [[float(x) for x in re.findall(r'\]=([-\d.e]+)', sub)]
              for sub in re.findall(r'\[\d+\]=\{(.*?)\}', _block(t, 'orbitAnglesByOrbit'), re.S)]
    radii = [float(x) for x in re.findall(r'\]=([\d.]+)', _block(t, 'orbitRadii'))]
    gi = t.index('\n\tgroups={'); gend = t.index('\n\tnodes={')
    groups = {}
    for m in re.finditer(r'\n\t\t\[(\d+)\]=\{(.*?)\n\t\t\}', t[gi:gend], re.S):
        b = m.group(2)
        groups[int(m.group(1))] = (float(re.search(r'\bx=([-\d.e]+)', b).group(1)),
                                   float(re.search(r'\by=([-\d.e]+)', b).group(1)))
    N = {}
    for m in re.finditer(r'\n\t\t\[(\d+)\]=\{(.*?)\n\t\t\}', t[gend:], re.S):
        nid = int(m.group(1)); b = m.group(2)
        g = re.search(r'\n\t\t\tgroup=(\d+)', b)
        if not g: continue
        o = int(re.search(r'\n\t\t\torbit=(\d+)', b).group(1))
        oi = int(re.search(r'\n\t\t\torbitIndex=(\d+)', b).group(1))
        gx, gy = groups[int(g.group(1))]
        a = angles[o][oi]; r = radii[o]
        cb = b.split('\n\t\t\tconnections=')[1].split('\n\t\t\t}')[0] if '\n\t\t\tconnections=' in b else ''
        typ = ('o' if 'isOnlyImage=true' in b else 'k' if 'isKeystone=true' in b else 'n' if 'isNotable=true' in b else
               'j' if 'isJewelSocket=true' in b else 's' if 'classesStart' in b else 'm')
        name = (re.search(r'\n\t\t\tname="([^"]*)"', b) or [0, ''])[1]
        stats = re.findall(r'\[\d+\]="([^"]*)"', b.split('\n\t\t\tstats=')[1]) if '\n\t\t\tstats=' in b else []
        sw = None
        quest = 'isQuestReward=true' in b
        opts = []
        if quest and 'isMultipleChoiceVariant=true' in b:  # récompense de quête à choix (PoB 0.27+)
            opts = [dict(effectId=int(e), n=nm, s=re.findall(r'"([^"]*)"', ss))
                    for e, nm, ss in re.findall(r'effectId=(\d+),.*?name="([^"]*)",\s*stats=\{(.*?)\}', b, re.S)]
        if cls and not quest and '\n\t\t\toptions={' in b:
            ob = re.search(r'\n\t\t\t\t' + re.escape(cls) + r'=\{(.*?)\n\t\t\t\t\}', b, re.S)
            if ob:  # nœud qui change selon la classe (ex. Principal Infusion -> Entropy pour la Sorcière)
                sw = name
                name = re.search(r'name="([^"]*)"', ob.group(1)).group(1)
                stats = re.findall(r'\[\d+\]="([^"]*)"', ob.group(1).split('stats=')[1]) if 'stats=' in ob.group(1) else []
        N[nid] = dict(
            x=round(gx + math.sin(a) * r), y=round(gy - math.cos(a) * r),
            c=[(int(i), int(ob)) for i, ob in re.findall(r'id=(\d+),\s*orbit=(-?\d+)', cb)],
            n=name, t=typ, sw=sw,
            a=(re.search(r'ascendancyName="([^"]*)"', b) or [0, None])[1],
            s=stats, q=quest, opts=opts,
            ascstart='isAscendancyStart=true' in b)
    return N, radii


def radii(version='1_0'):
    return tree(version)[1]


@functools.lru_cache(None)
def adjacency(version='1_0'):
    N = tree(version)[0]
    adj = collections.defaultdict(set)
    for i, n in N.items():
        if n['t'] == 'o':
            continue
        for c, _ in n['c']:
            if c in N and N[c]['t'] != 'o': adj[i].add(c); adj[c].add(i)
    return adj


def node_id(name_or_id, asc=None, version='1_0'):
    """Résout un nom de nœud ou un id. Accepte le nom générique (ex. 'Raw Power') et le nom propre à la
    classe fixée par set_class (ex. 'Raw Destruction' pour la Sorcière) : c'est ce dernier qui est affiché en jeu."""
    if isinstance(name_or_id, int) or str(name_or_id).isdigit():
        return int(name_or_id)
    N = tree(version)[0]
    r = [i for i, n in N.items() if name_or_id in (n['n'], n['sw']) and (n['a'] == asc if asc else not n['a'])]
    if not r:
        raise KeyError(f'nœud introuvable : {name_or_id!r} (asc={asc})')
    big = [i for i in r if N[i]['t'] in 'nk']
    return (big or r)[0]


def class_start(class_name, version='1_0'):
    """Id du nœud de départ d'une classe (nom tree.lua en MAJUSCULES, ex. WITCH)."""
    N = tree(version)[0]
    r = [i for i, n in N.items() if n['t'] == 's' and n['n'].upper() == class_name.upper()]
    if not r:
        raise KeyError(f'départ de classe introuvable : {class_name}')
    return r[0]


def asc_start(asc_name, version='1_0'):
    N = tree(version)[0]
    r = [i for i, n in N.items() if n['a'] == asc_name and (n['ascstart'] or n['n'] == asc_name)]
    return r[0]


def attribute_nodes(version='1_0'):
    N = tree(version)[0]
    return {i for i, n in N.items() if any('to any Attribute' in s for s in n['s'])}


def steiner(pool, roots, targets, version='1_0'):
    """Ajoute successivement le plus court chemin (dans pool) vers chaque cible, dans l'ordre.
    Retourne (ensemble des nœuds alloués, [(nom, coût)])."""
    N = tree(version)[0]; adj = adjacency(version)
    cur = set(roots); order = []
    for tg in targets:
        if tg in cur: continue
        prev = {x: None for x in cur}; q = collections.deque(cur); found = None
        while q:
            x = q.popleft()
            if x == tg: found = x; break
            for y in adj[x]:
                if (pool is None or y in pool) and y not in prev and not (N[y]['a'] and not N[tg]['a']):
                    prev[y] = x; q.append(y)
        if found is None:
            raise ValueError(f'inaccessible : {N[tg]["n"]}')
        path = []; x = found
        while x not in cur: path.append(x); x = prev[x]
        cur.update(path)
        order.append((N[tg]['n'], len(path)))
    return cur, order
