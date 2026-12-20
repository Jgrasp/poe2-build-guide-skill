"""DPS réel d'une rotation « malédiction -> détonation » sur un boss, à partir des valeurs de PoB.

Pourquoi : le « TotalDPS » de PoB suppose qu'on lance la compétence principale en boucle. Pour une
compétence qui CONSOMME quelque chose (Hexblast retire la malédiction, détonations, charges…), c'est faux,
et PoB ignore aussi les stats qu'il ne modélise pas (bonus de mi-durée d'Hexblast, −60 % de durée
d'Imminent Doom…). On reconstruit donc le cycle complet, avec un remplissage (DoT/compétence de spam)
pendant l'attente.

Usage : python -I cycle_dps.py '<json {nom: params}>'
Paramètres (lire chacun dans PoB avec main_skill_set + stats_get) :
  H      AverageHit de la détonation (config multiplierCurseExpiredOnEnemy=50 si on attend la mi-durée)
  Shex   Speed de la détonation (lancers/s)
  Sdesp  Speed de la malédiction ; delay = CurseDelay ; dur = Duration (de la malédiction)
  D      AverageHit du Doom Blast déclenché au retrait (Imminent Doom) ; 0 sinon
  F      DPS des coups du sort de remplissage (ex. Essence Drain, stat set Projectile)
  dotED, dotC  DoT entretenus en permanence (ex. Essence Drain DoT, Contagion)
  q      qualité de la détonation (Hexblast : +2,5 % du bonus par point) ; imminent : appliquer −60 % de durée
         (PoB 0.26 ne le modélisait pas ; PoB 0.27 modélise Imminent Doom : vérifier Duration avant de l'appliquer, sinon il compte deux fois)
Sortie : imm (détonation dès l'activation), wait (attente de la mi-durée), edonly (remplissage seul).
Adapter les formules à la mécanique du build : c'est un modèle, à expliquer dans le guide.
"""
import sys, json


def cycle(H, Shex, Sdesp, delay, dur, D, F, dotED, dotC, q=20, imminent=False):
    k = 1 + 2 + 0.025 * q            # Hexblast : +200 % final (+2,5 %/qualité) si 50 % de la durée est écoulée
    if imminent:
        dur *= 0.4                   # Imminent Doom : −60 % de durée, non modélisé par PoB 0.26
    Th, Td = 1 / Shex, 1 / Sdesp
    Dh = D if imminent else 0        # Doom Blast au retrait de la malédiction (Imminent Doom)
    imm = (H + Dh + F * delay) / (Td + delay + Th)
    w = delay + dur / 2              # on remplit l'attente avec le sort de remplissage
    wait = (k * H + Dh + F * w) / (Td + w + Th)
    return dict(dur=round(dur, 2), imm=round(imm + dotED + dotC), wait=round(wait + dotED + dotC),
                edonly=round(F + dotED + dotC), cycle=round(Td + w + Th, 2))


if __name__ == '__main__':
    for name, a in json.loads(sys.argv[1]).items():
        print(name, cycle(**a))
