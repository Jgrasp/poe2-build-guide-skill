"""Vie des boss PoE2 (en solo) et durée du combat selon le DPS.

Usage : python boss_life.py [DPS ...]
Vie = monsterLifeTable[niveau] (Data/Misc.lua de PoB) x multiplicateur du boss x bonus de rareté « unique ».
  - bonus de rareté : +2800 % final, donc x29 (poe2db.tw/us/Monster, « Monster Unique Stats »,
    monster_life_+%_final_from_rarity). +85 % par joueur supplémentaire, non compté ici.
  - multiplicateur et niveau : metabot.gg (fichiers 1.0.0b), poe2db ; boss de carte : Data/Spectres.lua de PoB.
Les versions Uber ne sont pas couvertes : ni leur niveau ni leurs bonus ne sont publiés.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pob_data as P

RARITY = 29
BOSSES = [('Boss acte 2 (Jamanra)', 31, 6), ('La Bête, acte 6', 64, 3), ('Boss de carte, niv. 65', 65, 2.5),
          ('Boss de carte, niv. 79', 79, 2.5), ('Arbiter of Ash', 74, 9.9), ('Arbiter of Divinity', 79, 9.9),
          ('Xesht', 79, 14.4), ('The Bodach', 79, 18.2)]


def life(level, mult):
    t = open(os.path.join(P.POB_DIR, 'Data', 'Misc.lua'), encoding='utf-8').read()
    tab = [float(x) for x in re.search(r'monsterLifeTable = \{([^}]*)\}', t).group(1).split(',') if x.strip()]
    return tab[level - 1] * mult * RARITY


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for n, lv, m in BOSSES:
        v = life(lv, m)
        print(f'{n} : {v:,.0f} PV', ' '.join(f'| {float(d):,.0f} DPS : {v / float(d):.0f} s' for d in sys.argv[1:]))
