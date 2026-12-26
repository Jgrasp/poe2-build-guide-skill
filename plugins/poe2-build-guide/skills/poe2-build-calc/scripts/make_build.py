"""Génère les codes PoB d'un build par paliers à partir d'un fichier de config JSON.

Usage : python -I make_build.py <config.json> <dossier_du_build>
Écrit : build-complet.code (tous les paliers = sets d'arbre/compétences/config nommés),
        paliers/palier-N.code (un set chacun), stages.json (nœuds par palier, pour l'arbre web),
        build-complet.xml (pour relecture).
Affiche pour chaque palier : points passifs, points d'ascendance, notables pris.

Format de config : voir ../examples/demon-form-hexblast.json.
Principe : les arbres sont des sous-ensembles emboîtés de l'arbre final (zéro respec).
Pour chaque palier, on prend, dans l'ordre de "notablePriority", tous les notables
dont le chemin tient dans le budget de points ("budget") du palier.
"""
import sys, os, json, re, zlib, base64
from xml.sax.saxutils import quoteattr as qa, escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pob_data as P


def load(cfg_path):
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    v = cfg.get('treeVersion', '1_0')
    P.set_class(cfg['className'])  # nœuds qui changent selon la classe
    N = P.tree(v)[0]
    start = P.class_start(cfg['classStart'], v)
    astart = P.asc_start(cfg['ascendClassName'], v)
    pool = None
    if cfg.get('endgameNodes'):
        pool = {int(i) for i in cfg['endgameNodes'] if not N[int(i)]['a']} | {start}
    prio = [P.node_id(x, None, v) for x in cfg['notablePriority']]
    return cfg, v, N, start, astart, pool, prio


def compute(cfg, v, N, start, astart, pool, prio):
    out = []; taken = []; rest = list(prio); asc_ids = []
    for st in cfg['stages']:
        if st.get('nodes'):  # étape « refonte » : arbre imposé (remboursement assumé), l'ascendance reste celle d'avant
            asc_ids += [P.node_id(x, cfg['ascendClassName'], v) for x in st.get('asc', [])]
            cur = {int(i) for i in st['nodes']} | {start}
            adj = P.adjacency(v); seen = {start}; q = [start]
            while q:
                for y in adj[q.pop()]:
                    if y in cur and y not in seen: seen.add(y); q.append(y)
            bad = [i for i in cur if i != start and not N[i]['s'] and N[i]['t'] != 'j']
            if seen != cur or bad:
                raise SystemExit(f'{st["title"]} : nœuds non reliés {sorted(cur - seen)} ou non allouables {bad}')
            if len(cur) - 1 > st['budget']:
                raise SystemExit(f'{st["title"]} : {len(cur) - 1} points > budget {st["budget"]}')
            ac, _ = P.steiner({i for i, n in N.items() if n['a'] == cfg['ascendClassName']}, [astart], asc_ids, v)
            out.append(dict(stage=st, nodes=sorted(cur | ac), points=len(cur) - 1, asc_points=max(len(ac) - 1, 0),
                            notables=[N[i]['n'] for i in sorted(cur) if N[i]['t'] in 'nk']))
            continue
        asc_ids += [P.node_id(x, cfg['ascendClassName'], v) for x in st.get('asc', [])]
        progress = True
        while progress:
            progress = False
            for cand in list(rest):
                cur, _ = P.steiner(pool, [start], taken + [cand], v)
                if len(cur) - 1 <= st['budget']:
                    taken.append(cand); rest.remove(cand); progress = True; break
        cur, _ = P.steiner(pool, [start], taken, v)
        ac = set()
        if asc_ids:
            ac, _ = P.steiner({i for i, n in N.items() if n['a'] == cfg['ascendClassName']}, [astart], asc_ids, v)
        out.append(dict(stage=st, nodes=sorted(cur | ac), points=len(cur) - 1, asc_points=max(len(ac) - 1, 0),
                        notables=[N[i]['n'] for i in taken]))
    if rest:
        print('ATTENTION notables jamais pris (budget trop faible) :', [N[i]['n'] for i in rest])
    return out


def gem_xml(name, lvl, quality=0):
    G = P.gems()
    if name not in G:
        raise KeyError(f'gemme inconnue dans Gems.lua : {name!r}')
    g = G[name]; sup = g['type'] == 'Support'
    return (f'<Gem enabled="true" level="{1 if sup else lvl}" quality="{0 if sup else quality}" count="1" nameSpec={qa(name)} '
            f'gemId={qa(g["gameId"])} skillId={qa(g["skillId"])} variantId={qa(g["variantId"])} '
            f'enableGlobal1="true" enableGlobal2="true"/>')


def input_xml(k, val):
    if isinstance(val, bool): return f'<Input name={qa(k)} boolean="{str(val).lower()}"/>'
    if isinstance(val, (int, float)): return f'<Input name={qa(k)} number="{val}"/>'
    return f'<Input name={qa(k)} string={qa(str(val))}/>'


def attribute_choice(cfg, res):
    """Nœud d'attribut -> 'str' / 'dex' / 'int', dans l'ordre où les nœuds sont pris (les premiers vont en
    Dextérité puis en Force selon cfg['attributes'], les autres dans l'attribut par défaut)."""
    attr = P.attribute_nodes(cfg.get('treeVersion', '1_0'))
    forced = {int(i): a for r in res for i, a in r['stage'].get('attrNodes', {}).items()}  # imposés par une étape « nodes »
    seen = []
    for r in res:
        for i in r['nodes']:
            if i in attr and i not in seen: seen.append(i)
    a = cfg.get('attributes', {}); n_dex = a.get('dex', 0); n_str = a.get('str', 0)
    return {i: ('dex' if k < n_dex else 'str' if k < n_dex + n_str else a.get('default', 'int')) for k, i in enumerate(seen)} | forced


def quest_nodes(cfg, N):
    """Récompenses de quête (PoB 0.27+ : nœuds gratuits de l'arbre, plus l'onglet Config).
    cfg['quests'] = {"<nom EN du nœud>": {"from": <1er palier où elle est acquise>, "choice": "<nom EN de l'option>"}}.
    Toutes les récompenses de l'arbre doivent figurer dans la config (from: null pour en ignorer une, avec la raison) :
    une récompense oubliée fausse les chiffres et manque au guide."""
    Q = {n['n']: (i, n) for i, n in N.items() if n.get('q')}
    conf = cfg.get('quests', {})
    errs = [f'récompense de quête absente de cfg["quests"] : « {name} »' + (f' (options : {", ".join(o["n"] for o in n["opts"])})' if n['opts'] else '')
            for name, (i, n) in sorted(Q.items()) if name not in conf]
    out = {}
    for name, q in conf.items():
        if name not in Q:
            errs.append(f'cfg["quests"] : « {name} » n\'est pas une récompense de quête de cet arbre'); continue
        i, n = Q[name]
        if q.get('from') is None: continue
        eff = None
        if n['opts']:
            m = [o for o in n['opts'] if q.get('choice') in (o['n'], *o['s'])]  # nom de l'option ou une de ses lignes
            if len(m) != 1:
                errs.append(f'« {name} » : choice doit désigner une seule option, par son nom ou une ligne : {[(o["n"], o["s"]) for o in n["opts"]]}'); continue
            eff = m[0]['effectId']
        out[i] = (int(q['from']), eff)
    for k, st in enumerate(cfg['stages'], 1):
        old = [kk for kk in st.get('config', {}) if kk.startswith('quest')]
        if old:
            errs.append(f'palier {k} : {old} : réglage de quête de l\'onglet Config, ignoré depuis PoB 0.27 (utiliser cfg["quests"])')
    if errs:
        raise SystemExit('\n'.join(errs))
    return out


def build_xml(cfg, res, active, only=None):
    """only=index (1-based) -> un seul set ; sinon tous."""
    choice = attribute_choice(cfg, res)
    QN = quest_nodes(cfg, P.tree(cfg.get('treeVersion', '1_0'))[0])
    specs = []; sets = []; cfgs = []
    idx = [only] if only else range(1, len(res) + 1)
    for k, i in enumerate(idx, 1):
        r = res[i - 1]; st = r['stage']
        ch = choice
        if 'nodes' in st:  # étape de refonte : ses attrNodes font foi, les autres nœuds d'attribut vont dans l'attribut par défaut
            dft = cfg.get('attributes', {}).get('default', 'int')
            ch = {x: (st.get('attrNodes', {}).get(str(x), dft) if choice.get(x) else None) for x in r['nodes']}
        groups = {t: [x for x in r['nodes'] if ch.get(x) == t] for t in ('str', 'dex', 'int')}
        ov = ' '.join(f'{t}Nodes="{",".join(map(str, groups.get(t, [])))}"' for t in ('str', 'dex', 'int'))
        qn = [q for q, (frm, _) in sorted(QN.items()) if frm <= i]
        vo = ''.join(f'<VariantOverride nodeId="{q}" effectId="{QN[q][1]}"/>' for q in qn if QN[q][1] is not None)
        specs.append(f'<Spec title={qa(st["title"])} treeVersion="{cfg.get("treeVersion", "1_0")}" classId="{cfg["classId"]}" '
                     f'ascendClassId="{cfg["ascendClassId"]}" nodes="{",".join(map(str, r["nodes"] + qn))}" masteryEffects="">'
                     f'<Sockets/><Overrides>{vo}<AttributeOverride {ov}/></Overrides></Spec>')
        sk = ''.join(f'<Skill enabled="true" label={qa(s["label"])} mainActiveSkill="1" includeInFullDPS="nil">'
                     + ''.join(gem_xml(g, st['gemLevel'], st.get('gemQuality', 0)) for g in s['gems']) + '</Skill>' for s in st['skills'])
        sets.append(f'<SkillSet id="{k}" title={qa(st["title"])}>{sk}</SkillSet>')
        inp = [f'<CustomModifierBlock title="Equipement cible" enabled="true">{escape(chr(10).join(st["gear"]))}</CustomModifierBlock>']
        inp += [input_xml(kk, vv) for kk, vv in st.get('config', {}).items()]
        cfgs.append(f'<ConfigSet id="{k}" title={qa(st["title"])}>{"".join(inp)}</ConfigSet>')
    a_i = 1 if only else active
    st = res[(only or active) - 1]['stage']
    main_idx = [n for n, s in enumerate(st['skills'], 1) if s.get('main')][0]
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<PathOfBuilding2><Build level="{st["level"]}" targetVersion="0_1" '
            f'className={qa(cfg["className"])} ascendClassName={qa(cfg["ascendClassName"])} mainSocketGroup="{main_idx}" '
            f'characterLevelAutoMode="false" viewMode="TREE"/>\n'
            f'<Tree activeSpec="{a_i}">{"".join(specs)}</Tree>\n'
            f'<Skills activeSkillSet="{a_i}" defaultGemLevel="normalMaximum" defaultGemQuality="0" sortGemsByDPS="true" '
            f'showSupportGemTypes="ALL">{"".join(sets)}</Skills>\n'
            f'<Items activeItemSet="1"><ItemSet id="1" title="Default"/></Items>\n'
            f'<Config activeConfigSet="{a_i}">{"".join(cfgs)}</Config>\n'
            f'<Notes>{escape(cfg.get("notes", ""))}</Notes>\n</PathOfBuilding2>')


def to_code(xml):
    return base64.urlsafe_b64encode(zlib.compress(xml.encode('utf-8'))).decode()


def from_code(code):
    return zlib.decompress(base64.urlsafe_b64decode(code.strip() + '=' * (-len(code.strip()) % 4))).decode('utf-8')


def skill_types():
    """skillId -> (types de la compétence, types exigés par le soutien). Exigence lue seulement si elle n'a pas d'opérateur AND / NOT / OR."""
    import glob, re
    out = {}
    for f in glob.glob(os.path.join(P.POB_DIR, 'Data', 'Skills', '*.lua')):
        for b in re.split(r'\nskills\["', open(f, encoding='utf-8').read())[1:]:
            t = re.search(r'\n\tskillTypes = \{(.*?)\}', b); r = re.search(r'\n\trequireSkillTypes = \{(.*?)\}', b)
            req = re.findall(r'SkillType\.(\w+)', r.group(1)) if r else []
            out[b.split('"')[0]] = (set(re.findall(r'\[SkillType\.(\w+)\]', t.group(1))) if t else set(), [] if {'AND', 'OR', 'NOT'} & set(req) else req)
    return out


def type_errors(st, G):
    """Un soutien sans aucun des types exigés ne fait rien : PoB l'accepte sans prévenir (ex. Hex Bloom sur Contagion)."""
    T = skill_types(); errs = []
    for s in st['skills']:
        act = T.get(G.get(s['gems'][0], {}).get('skillId'), (set(), []))[0]
        for g in s['gems'][1:]:
            req = T.get(G.get(g, {}).get('skillId'), (set(), []))[1]
            if act and req and not act & set(req):
                errs.append(f'« {g} » ne soutient pas « {s["gems"][0]} » (exige {" ou ".join(req)})')
    return errs


def check_supports(st):
    """Règles du jeu que PoB NE vérifie PAS :
    - depuis la 0.3.0, une même gemme de soutien peut servir dans plusieurs groupes (il faut une copie par groupe),
      mais une compétence ne peut pas porter deux soutiens de la même famille (`gemFamily` dans Gems.lua :
      les rangs I, II et III d'un même soutien, par exemple) ;
    - un soutien de lignée (tag `lineage`) reste limité à un exemplaire sur tout le personnage ;
    - un soutien de rang N n'est disponible qu'à partir d'un certain niveau (P.SUPPORT_TIER_LEVEL) ;
    - une Gemme d'aptitude a 5 Châsses de Gemme de soutien au maximum (2 au départ, puis Orbes de joaillier
      mineur, majeur et parfait : le guide doit dire quand les trouver)."""
    G = P.gems(); errs = []; lignee = {}
    errs += type_errors(st, G)
    for s in st['skills']:
        if len(s['gems']) - 1 > 5:
            errs.append(f'{s["label"]} : {len(s["gems"]) - 1} soutiens, 5 Châsses de Gemme de soutien au maximum')
        familles = {}
        for g in s['gems'][1:]:
            info = G.get(g)
            if not info:
                errs.append(f'gemme inconnue « {g} »'); continue
            fam = info.get('family') or g
            if fam in familles:
                errs.append(f'{s["label"]} : « {familles[fam]} » et « {g} » sont de la même famille ({fam}), une seule par compétence')
            familles[fam] = g
            if info.get('lineage'):
                if g in lignee:
                    errs.append(f'soutien de lignée « {g} » utilisé deux fois ({lignee[g]} et {s["label"]}) : un seul par personnage')
                lignee[g] = s['label']
            need = P.SUPPORT_TIER_LEVEL.get(int(info['tier'] or 1), 1)
            if need > st['level']:
                errs.append(f'« {g} » est de rang {info["tier"]} (disponible vers le niveau {need}), palier niveau {st["level"]}')
    return errs


def main():
    cfg_path, outdir = sys.argv[1], sys.argv[2]
    args = load(cfg_path); cfg = args[0]
    res = compute(*args)
    for k, st in enumerate(cfg['stages'], 1):
        lvl_max = P.max_gem_level(st['level'])
        if st['gemLevel'] > lvl_max:
            print(f'ATTENTION palier {k} : gemmes niv. {st["gemLevel"]} > max {lvl_max} au niv. {st["level"]}')
        if not any(s.get('main') for s in st['skills']):
            raise SystemExit(f'palier {k} : aucune compétence "main": true')
        errs = check_supports(st)
        if errs:
            raise SystemExit(f'palier {k} ({st["title"]}) : ' + ' ; '.join(errs))
    os.makedirs(os.path.join(outdir, 'paliers'), exist_ok=True)
    full = build_xml(cfg, res, active=len(res))
    open(os.path.join(outdir, 'build-complet.xml'), 'w', encoding='utf-8').write(full)
    open(os.path.join(outdir, 'build-complet.code'), 'w').write(to_code(full))
    for i in range(1, len(res) + 1):
        open(os.path.join(outdir, 'paliers', f'palier-{i}.code'), 'w').write(to_code(build_xml(cfg, res, i, only=i)))
    json.dump(dict(stages=[r['nodes'] for r in res], points=[r['points'] for r in res],
                   attributes={str(i): a for i, a in attribute_choice(cfg, res).items()},
                   asc_points=[r['asc_points'] for r in res], notables=[r['notables'] for r in res]),
              open(os.path.join(outdir, 'stages.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for k, r in enumerate(res, 1):
        print(f'palier {k} | budget {r["stage"]["budget"]} | {r["points"]} pts arbre + {r["asc_points"]} asc | {r["notables"]}')
    assert from_code(to_code(full)) == full
    print('codes écrits dans', outdir)


if __name__ == '__main__':
    main()
