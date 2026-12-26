"""Équipement par palier : bases proposées (avec image) + lignes d'affixes à privilégier, en FRANÇAIS.

Usage : python -I gear_data.py <config.json> <dossier_du_build> <dossier_de_téléchargement_vide>
Sources :
  - bases (niveau requis, Bouclier d'énergie, implicite) : Data/Bases/*.lua de PoB
  - affixes FR (nom, préfixe/suffixe, niveau, texte) : JSON embarqué dans les pages poe2db.tw/fr/<page>
    (ex. Helmets_int, Body_Armours_int, Gloves_int, Boots_int, Foci, Wands, Belts, Amulets, Rings ;
     variantes _str, _dex, _str_int… pour d'autres bases)
  - nom FR + image d'une base : page poe2db.tw/fr/<Nom_De_Base> (og:title, og:image)
Écrit <build>/gear.json et <build>/icones/objets/<slug>.webp.

Config (cfg["gear"]) : voir poe2-build-calc/examples/demon-form-hexblast.json
  slots[] : key, label, page (poe2db), bases = {"file": "helmet.lua", "tag": "int_armour"} (auto : meilleur
            BE au niveau) ou {"names": [...]} (liste fixe, filtrée par niveau), n (nb de propositions),
            lines[] = {"family": famille poe2db, "match": regex optionnelle sur le texte FR, "why": raison, "stages": [premier, dernier] palier optionnel},
            note (texte libre), implicit_fr {nom anglais: texte FR} pour les bijoux/ceintures.
  focus[] : une phrase par palier, « lignes à privilégier » générales.
  lines[].min = [premier, dernier] palier où la ligne fait partie du « Minimum » (les autres vont dans « Si tu as les moyens »)
  cheapUntil : jusqu'à ce palier, une ligne minimum affiche le palier d'affixe juste en dessous du meilleur (objet ordinaire)
  minNote {slot: texte} : phrase affichée quand un emplacement n'a aucune ligne minimum.
  slots[].pick = [[mode, premier, dernier], …] : "first" (défaut, la 1re base proposée est prioritaire),
            "any" (au choix), "all" (à porter ensemble, ex. charmes) ; pickText {mode: raison affichée}.
  slots[].unique = {"en", "page" (poe2db), "base" (nom anglais de la base), "lvl", "stages": [premier, dernier],
            "why": [[regex sur la ligne FR, raison], …], "note", "price",
            "socket": {"page" (poe2db de la rune ou du noyau), "txt" (effet sur cette pièce), "why"}}
            remplace bases et affixes de l'emplacement sur ces paliers (nom, lignes et image lus sur poe2db).
Sinon, la valeur affichée est le meilleur palier d'affixe disponible au niveau du palier
(niveau d'objet ≈ niveau de zone). Une ligne pas encore disponible n'est pas affichée.
"""
import sys, os, re, json, html, time, urllib.request
# pob_data.py appartient au skill de calcul (poe2-build-calc), installé à côté de celui-ci
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'poe2-build-calc', 'scripts'))
import pob_data as P


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 500:
        return open(dest, 'rb').read()
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    b = urllib.request.urlopen(req, timeout=30).read()
    open(dest, 'wb').write(b); time.sleep(0.3)
    return b


def poe2db_mods(page, dl):
    t = get('https://poe2db.tw/fr/' + page, os.path.join(dl, 'mods_' + page + '.html')).decode('utf-8', 'replace')
    out = []
    for m in re.finditer(r'\{"Name":"((?:[^"\\]|\\.)*)","Level":"(\d+)","ModGenerationTypeID":"(\d)","ModFamilyList":\[([^\]]*)\],'
                         r'"DropChance":"?(\d+)"?,"str":"((?:[^"\\]|\\.)*)"', t):
        n, lv, ty, fam, _, s = m.groups()
        if ty not in '12': continue  # 1 préfixe, 2 suffixe (le reste : corrompu, essence…)
        s = re.sub(r'<br\s*/?>', ' · ', json.loads('"' + s + '"'))
        s = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(s))).replace('–', '–').strip()
        s = s.replace('more Spell Damage', 'de Dégâts des Sorts en plus (« more »)')
        out.append(dict(lvl=int(lv), name=json.loads('"' + n + '"'), ps='Préfixe' if ty == '1' else 'Suffixe',
                        fam=re.findall(r'"([^"]+)"', fam), txt=s))
    if not out:
        raise SystemExit(f'aucun affixe lu sur poe2db.tw/fr/{page} (format changé ?)')
    return out


def pob_bases(fname):
    t = open(os.path.join(P.POB_DIR, 'Data', 'Bases', fname), encoding='utf-8').read()
    out = []
    for m in re.finditer(r'itemBases\["([^"]+)"\] = \{(.*?)\n\}', t, re.S):
        b = m.group(2)
        if 'hidden = true' in b or 'runeforged' in b or 'Unique' in m.group(1): continue
        tags = re.search(r'tags = \{([^}]*)\}', b).group(1)
        lv = re.search(r'level = (\d+)', b); es = re.search(r'EnergyShield = (\d+)', b)
        imp = re.search(r'implicit = "([^"]*)"', b)
        out.append(dict(en=re.search(r'name = "([^"]+)"', b).group(1), lvl=int(lv.group(1)) if lv else 1,
                        es=int(es.group(1)) if es else 0, tags=tags, implicit=imp.group(1).replace('\\n', ' · ') if imp else ''))
    return out


def base_fr(en, bdir, dl):
    sl = en.replace("'", '').replace(' ', '_')
    t = get('https://poe2db.tw/fr/' + sl, os.path.join(dl, 'base_' + sl + '.html')).decode('utf-8', 'replace')
    ti = re.search(r'og:title" content="([^"]*)"', t); im = re.search(r'og:image" content="([^"]*\.webp)"', t)
    img = None
    if im:
        f = os.path.join(bdir, 'icones', 'objets', sl.lower() + '.webp')
        b = get(im.group(1), f)
        if b[:4] == b'RIFF' and b[8:12] == b'WEBP': img = 'icones/objets/' + sl.lower() + '.webp'
        else: os.remove(f)
    return (html.unescape(ti.group(1)).strip() if ti else en), img


def page_img(t, slug, bdir):
    """Télécharge l'og:image (webp) d'une page poe2db dans icones/objets ; renvoie le chemin relatif ou None."""
    im = re.search(r'og:image" content="([^"]*\.webp)"', t)
    if not im: return None
    f = os.path.join(bdir, 'icones', 'objets', slug.lower() + '.webp')
    b = get(im.group(1), f)
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP': return 'icones/objets/' + slug.lower() + '.webp'
    os.remove(f); return None


def unique_fr(u, bdir, dl):
    """Objet unique conseillé : nom FR (og:title moins la base), lignes FR (og:description), image, rune/noyau en châsse."""
    sl = u['page']
    t = get('https://poe2db.tw/fr/' + sl, os.path.join(dl, 'uniq_' + sl + '.html')).decode('utf-8', 'replace')
    ti = re.search(r'og:title" content="([^"]*)"', t); de = re.search(r'og:description" content="([^"]*)"', t, re.S)
    bfr, _ = base_fr(u['base'], bdir, dl)
    title = html.unescape(ti.group(1)).strip() if ti else u['en']
    name = title[:-len(bfr)].strip() if title.endswith(bfr) and title != bfr else title
    stats = [s.strip().replace('—', '–') for s in html.unescape(de.group(1)).split('\n') if s.strip()] if de else []
    if not stats: raise SystemExit(f'aucune ligne lue sur poe2db.tw/fr/{sl} (format changé ?)')
    lines = [dict(txt=s, why=next((w for rx, w in u.get('why', []) if re.search(rx, s)), '')) for s in stats]
    sock = None
    if u.get('socket'):
        so = u['socket']; ts = get('https://poe2db.tw/fr/' + so['page'], os.path.join(dl, 'uniq_' + so['page'] + '.html')).decode('utf-8', 'replace')
        tt = re.search(r'og:title" content="([^"]*)"', ts)
        sock = dict(fr=html.unescape(tt.group(1)).strip() if tt else so['page'], img=page_img(ts, so['page'], bdir),
                    txt=so.get('txt', ''), why=so.get('why', ''))
    return dict(en=u['en'], fr=name, base_en=u['base'], base_fr=bfr, img=page_img(t, sl, bdir), lvl=u.get('lvl', 0),
                lines=lines, socket=sock, price=u.get('price', ''))


def main():
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); bdir, dl = sys.argv[2], sys.argv[3]
    os.makedirs(dl, exist_ok=True); os.makedirs(os.path.join(bdir, 'icones', 'objets'), exist_ok=True)
    G = cfg['gear']; mods_cache = {}; base_cache = {}; uniq_cache = {}; out = []
    for si, st in enumerate(cfg['stages']):
        L = st['level']; slots = []
        for sl in G['slots']:
            u = sl.get('unique')
            if u and u['stages'][0] <= si + 1 <= u['stages'][1]:
                # unique conseillé à ce palier : il remplace les bases et les affixes de l'emplacement
                if u['page'] not in uniq_cache: uniq_cache[u['page']] = unique_fr(u, bdir, dl)
                slots.append(dict(key=sl['key'], label=sl['label'], bases=[], lines=[], unique=uniq_cache[u['page']],
                                  note=u.get('note', ''), minNote='', pick='first', pickText=''))
                continue
            if sl['page'] not in mods_cache: mods_cache[sl['page']] = poe2db_mods(sl['page'], dl)
            M = mods_cache[sl['page']]
            bs = sl['bases']; cand = pob_bases(bs['file'])
            if 'names' in bs:
                cand = [next(b for b in cand if b['en'] == n) for n in bs['names'] if any(b['en'] == n for b in cand)]
            else:
                cand = [b for b in cand if f"{bs['tag']} = true" in b['tags'] and not re.search(r'\b(str|dex|int)_(str|dex|int)', b['tags'])
                        and not (bs['tag'] == 'int_armour' and re.search(r'\b(str|dex)_', b['tags']))]
            ok = [b for b in cand if b['lvl'] <= L]
            if 'names' in bs: pick = ok[-sl.get('n', 3):][::-1] if bs.get('latest') else ok[:sl.get('n', 3)]
            else: pick = sorted(ok, key=lambda b: (-b['es'], -b['lvl']))[:sl.get('n', 3)]
            bases = []
            for b in pick:
                if b['en'] not in base_cache: base_cache[b['en']] = base_fr(b['en'], bdir, dl)
                fr, img = base_cache[b['en']]
                bases.append(dict(en=b['en'], fr=fr, img=img, lvl=b['lvl'], es=b['es'],
                                  implicit=sl.get('implicit_fr', {}).get(b['en'], '')))
            lines = []
            for ln in sl['lines']:
                if not ln.get('stages', [1, 99])[0] <= si + 1 <= ln.get('stages', [1, 99])[1]: continue
                cands = [m for m in M if ln['family'] in m['fam'] and m['lvl'] <= L
                         and (not ln.get('match') or re.search(ln['match'], m['txt']))]
                if not cands: continue
                cands.sort(key=lambda m: -m['lvl'])
                mn = ln.get('min', [0, 0])
                is_min = mn[0] <= si + 1 <= mn[1]
                pick = cands[0]
                # minimum : palier d'affixe juste en dessous du meilleur (objet ordinaire), jusqu'au palier cheapUntil
                if is_min and si + 1 <= G.get('cheapUntil', 0):
                    pick = next((m for m in cands if m['lvl'] < cands[0]['lvl']), cands[0])
                lines.append(dict(txt=pick['txt'], ps=pick['ps'], lvl=pick['lvl'], why=ln.get('why', ''), min=is_min))
            # choix de la base : "first" (la 1re est prioritaire), "any" (au choix), "all" (à porter ensemble)
            mode = 'first'
            for m, a, z in sl.get('pick', []):
                if a <= si + 1 <= z: mode = m
            slots.append(dict(key=sl['key'], label=sl['label'], bases=bases, lines=lines, note=sl.get('note', ''),
                              minNote=G.get('minNote', {}).get(sl['key'], ''), pick=mode,
                              pickText=sl.get('pickText', {}).get(mode, '')))
        out.append(dict(focus=G.get('focus', [''] * len(cfg['stages']))[si], slots=slots))
    json.dump(dict(stages=out), open(os.path.join(bdir, 'gear.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for si, s in enumerate(out, 1):
        print(f'— palier {si}')
        for sl in s['slots']:
            if sl.get('unique'):
                print(f'  {sl["label"]}: UNIQUE {sl["unique"]["fr"]} ({sl["unique"]["base_fr"]}) | ' + ' ; '.join(l['txt'] for l in sl['unique']['lines']))
                continue
            print(f'  {sl["label"]}: {", ".join(b["fr"] for b in sl["bases"])} | ' + ' ; '.join(l['txt'] for l in sl['lines'] if l['min']))
    print('images :', len(os.listdir(os.path.join(bdir, 'icones', 'objets'))))


if __name__ == '__main__':
    main()
