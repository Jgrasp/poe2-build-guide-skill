"""Assemble la page web finale : source à marqueurs + visionneuse d'arbre + code PoB.

Usage : python -I assemble_page.py <source.html> <dossier_du_build> [<sortie.html>]
Marqueurs attendus dans la source (voir assets/guide-reference.html) :
  %%GEMCHG_CSS%% / %%GEMCHG_HTML%% / %%GEMCHG_SCRIPT%% : changements de gemmes et châsses par palier (gemmes.json, gem_changes.py)
  %%GEAR_CSS%% / %%GEAR_HTML%% / %%GEAR_SCRIPT%% : équipement par palier (gear.json, optionnel)
  %%TREE_CSS%%    dans <style>         -> assets/tree-viewer.css
  %%TREE_HTML%%   sous <div id="stage"> -> assets/tree-viewer.html
  %%TREE_SCRIPT%% avant le script principal -> données arbre.json + assets/tree-viewer.js
  %%CODE%%        dans <pre id="code"> -> build-complet.code (jamais recopié à la main)
La fonction show(i) du script principal doit appeler :
  if(window.gemChangesRender)gemChangesRender(i); if(window.gearRender)gearRender(i); if(window.treeUpdate)treeUpdate(i);
Sortie par défaut : <build>/guide.html
"""
import sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda f: open(os.path.join(HERE, '..', 'assets', f), encoding='utf-8').read()


def main():
    src, bdir = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(bdir, 'guide.html')
    h = open(src, encoding='utf-8').read()
    data = open(os.path.join(bdir, 'arbre.json'), encoding='utf-8').read().replace('</', '<\\/')
    code = open(os.path.join(bdir, 'build-complet.code')).read().strip()
    gp = os.path.join(bdir, 'gear.json')
    gear = open(gp, encoding='utf-8').read().replace('</', '<\\/') if os.path.exists(gp) else None
    gc = os.path.join(bdir, 'gemmes.json')
    gem = open(gc, encoding='utf-8').read().replace('</', '<\\/') if os.path.exists(gc) else None
    if gem is None:
        print('ATTENTION : gemmes.json absent, lancer gem_changes.py (bloc « Gemmes : ce qui change » vide)')
    parts = {
        '%%GEMCHG_CSS%%': A('gem-changes.css') if gem else '',
        '%%GEMCHG_HTML%%': A('gem-changes.html') if gem else '',
        '%%GEMCHG_SCRIPT%%': (f'<script type="application/json" id="gemData">{gem}</script>\n<script>\n{A("gem-changes.js")}</script>\n') if gem else '',
        '%%GEAR_CSS%%': A('gear-viewer.css') if gear else '',
        '%%GEAR_HTML%%': A('gear-viewer.html') if gear else '',
        '%%GEAR_SCRIPT%%': (f'<script type="application/json" id="gearData">{gear}</script>\n<script>\n{A("gear-viewer.js")}</script>\n') if gear else '',
        '%%TREE_CSS%%': A('tree-viewer.css'),
        '%%TREE_HTML%%': A('tree-viewer.html'),
        '%%TREE_SCRIPT%%': f'<script type="application/json" id="treeData">{data}</script>\n<script>\n{A("tree-viewer.js")}</script>\n',
        '%%CODE%%': code,
    }
    for k, v in parts.items():
        if h.count(k) != 1:
            raise SystemExit(f'marqueur {k} absent ou en double dans {src}')
        h = h.replace(k, v)
    if 'gemChangesRender(i)' not in h:
        print('ATTENTION : show(i) n\'appelle pas gemChangesRender(i), les changements de gemmes ne suivront pas les paliers')
    if 'treeUpdate(i)' not in h:
        print('ATTENTION : show(i) n\'appelle pas treeUpdate(i), l\'arbre ne suivra pas les paliers')
    open(out, 'w', encoding='utf-8').write(h)
    print(f'{out} : {len(h) // 1024} Ko')


if __name__ == '__main__':
    main()
