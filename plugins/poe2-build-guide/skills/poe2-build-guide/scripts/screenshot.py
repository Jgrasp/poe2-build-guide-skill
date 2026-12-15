"""Capture d'écran headless d'une page locale (Node n'est pas installé : c'est le moyen de vérifier le JS).

Usage : python -I screenshot.py <page.html> <sortie.png> [hash] [y_debut y_fin] [largeur hauteur]
  ex. : screenshot.py guide.html shot.png palier-7 1750 2700
Navigateur : ZEN (basé sur Firefox), à la demande de l'utilisateur. NE PAS lancer Brave.
Profil jetable + -no-remote pour ne pas toucher au Zen ouvert de l'utilisateur.
Recadre avec Pillow si y_debut/y_fin. Écrire la sortie dans le dossier du build seulement le temps
de la lire (Read), puis la supprimer.
"""
import sys, os, subprocess, tempfile, shutil


def zen():
    for c in [r'%LOCALAPPDATA%\Zen Browser\zen.exe', r'%ProgramFiles%\Zen Browser\zen.exe']:
        p = os.path.expandvars(c)
        if os.path.exists(p): return p
    raise SystemExit('Zen introuvable (attendu dans %LOCALAPPDATA%\\Zen Browser). Ne pas se rabattre sur Brave.')


def main():
    a = sys.argv[1:]
    page, out = os.path.abspath(a[0]), os.path.abspath(a[1])
    hsh = a[2] if len(a) > 2 else ''
    y0, y1 = (int(a[3]), int(a[4])) if len(a) > 4 else (None, None)
    w, h = (int(a[5]), int(a[6])) if len(a) > 6 else (1300, max(2400, (y1 or 0) + 100))
    url = 'file:///' + page.replace('\\', '/') + ('#' + hsh if hsh else '')
    prof = tempfile.mkdtemp(prefix='poe2-guide-zen-')
    tmp = out + '.full.png'
    try:
        for attempt in range(2):
            try:
                subprocess.run([zen(), '--headless', '-no-remote', '-profile', prof, '--window-size', f'{w},{h}',
                                '--screenshot', tmp, url], timeout=90, capture_output=True)
            except subprocess.TimeoutExpired:
                pass
            if os.path.exists(tmp): break
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    if not os.path.exists(tmp):
        raise SystemExit('capture échouée')
    if y0 is not None:
        from PIL import Image
        im = Image.open(tmp); im.crop((0, y0, im.size[0], min(im.size[1], y1))).save(out); os.remove(tmp)
    else:
        os.replace(tmp, out)
    print(out)


if __name__ == '__main__':
    main()
