"""Builds the question bank, the texts, the lessons, the picture pack and the 3D road signs of the British edition.
   python3 tools/uk-theory/build.py Assets/PatenteArabo/Resources/PatenteArabo"""
import json, os, re, sys, io, collections
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import figs_uk as figs
OUT = sys.argv[1]
THEMES = {1: 3, 2: 3, 3: 4, 4: 4, 5: 5, 6: 4, 7: 2, 8: 3, 9: 4, 10: 5, 11: 5, 12: 2, 13: 2, 14: 1, 15: 3}   # 47 questions + one video with 3
assert sum(THEMES.values()) == 50
TRAPS = ["only", "always", "never", "must", "must not", "may", "except", "unless", "at least", "no", "not", "nobody", "all"]
rows = []; names = {}; t = 0; clip = ''; seen = set(); n = collections.Counter()
for f in ('bank_a.txt', 'bank_b.txt', 'bank_c.txt', 'bank_v.txt'):
    for l in open(os.path.join(here, f), encoding='utf-8'):
        l = l.strip()
        if l.startswith('## '): _, a, b = l.split(' ', 2); t = int(a); names[t] = b; clip = ''; continue
        if not l or l.startswith('#'): continue
        if l.startswith('@'): clip = l[1:]; continue
        p = [x.strip() for x in l.split(' | ')]
        assert len(p) == 7 and all(p), l
        fig, q, o, ex = p[0], p[1], p[2:6], p[6]
        assert len(set(o)) == 4 and (fig, q) not in seen, l
        assert fig in figs.F.MAPS or fig in figs.F.VOY or fig in figs.F.BADGE, fig
        seen.add((fig, q)); i = n[t]; n[t] += 1
        r = (i*7 + t*3) % 4 if i % 4 else (i//4 + t) % 4; order = [(k - r) % 4 for k in range(4)]      # fixed rotation: the right answer is not always A
        s = (q + ' ' + ' '.join(o)).lower(); tr = [w for w in TRAPS if re.search(r'\b' + w + r'\b', s)]
        rows.append(dict(id=t*1000 + i + 1, q=(15000 + sorted({'ball', 'zebra', 'overtake', 'merge', 'sideroad'}).index(clip)) if clip else t*1000 + i + 1, c=t, it=q, o=[o[k] for k in order], k=1 << order.index(0), p=1, z='', f=fig, t=tr, v=clip, ex=ex))
d = os.path.join(OUT, 'data'); i18n = os.path.join(OUT, 'i18n')
def dump(p, x): json.dump(x, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
dump(os.path.join(d, 'listato_b.json'), dict(version="UK theory, own practice questions for cars, December 2026, %d questions" % len(rows),
     chapters=[dict(n=k, it=names[k], count=n[k], exam=e, sec=0, c1=0) for k, e in THEMES.items()], stmts=[{k: v for k, v in r.items() if k != 'ex'} for r in rows]))
import glob
for f in glob.glob(i18n + '/q_*.json*') + glob.glob(i18n + '/ex_*.json*') + glob.glob(i18n + '/lessons_*.json*'): os.remove(f)
dump(os.path.join(i18n, 'ex_en.json'), dict(ids=[r['id'] for r in rows], tx=[r['ex'] for r in rows]))
L = []
for b in open(os.path.join(here, 'lessons.txt'), encoding='utf-8').read().split('## ')[1:]:
    ls = [x.strip() for x in b.strip().split('\n')]; c, f, ti = ls[0].split(' ', 2); assert 6 <= len(ls) <= 10, ti
    L.append(dict(id=len(L) + 1, c=int(c), f=f, t=ti, b=ls[1:-1], m=ls[-1]))
dump(os.path.join(i18n, 'lessons_en.json'), dict(l=L))
keys = sorted({r['f'] for r in rows} | {x['f'] for x in L} | {'l_green', 's_nsl', 'b_car'})
size = figs.pack(keys, os.path.join(d, 'figures.bytes'))
# road signs of the 3D world: transparent PNG 256x256, mirrored by the app together with the picture
S = os.path.join(OUT, 'Signs'); os.makedirs(S, exist_ok=True)
W3 = dict(stop=figs.s_stop, precedenza=figs.u_giveway, attraversamento_pedonale=figs.u_zebra_sign, pericolo_pedoni=figs.u_zebra_sign, limite_30=figs.speed(30), limite_50=figs.speed(30), limite_nsl=figs.s_nsl,
          dosso=figs.u_hump, curva_pericolosa=figs.T(lambda c, x, y, r: figs.thick(c, [(x - r*.1, y + r*.32), (x - r*.1, y - r*.02), (x + r*.02, y - r*.2), (x + r*.2, y - r*.3)], r*.11)), strada_sdrucciolevole=figs.u_slippery,
          discesa_pericolosa=figs.u_hill, divieto_sorpasso=figs.u_noover, pericolo_generico=figs.u_level_gate, rotatoria=figs.s_giratoire_danger, minirotatoria=figs.u_miniround, bambini=figs.u_children, croce_s_andrea=None, lavori=figs.u_roadworks)
from PIL import Image
for k, fn in W3.items():
    s, c = figs.surface()
    if fn is None:
        for col, w in ((figs.RED, 50), (figs.WHITE, 30)):
            for q in (1, -1): figs.thick(c, [(320 - q*150, 240 - 62), (320 + q*150, 240 + 62)], w, col)
    else: fn(c, 320, 262 if k not in ('stop', 'limite_30', 'limite_50', 'limite_nsl', 'divieto_sorpasso', 'minirotatoria') else 240, 150)
    b = io.BytesIO(); s.write_to_png(b); b.seek(0); im = Image.open(b).convert('RGBA'); figs.apply_emoji(im)
    im.crop((160, 80, 480, 400)).resize((256, 256), Image.LANCZOS).save(os.path.join(S, k + '.png'))
print(len(rows), 'questions', dict(n), 'letters', collections.Counter(r['k'] for r in rows), len(L), 'lessons', len(keys), 'pictures', size//1024, 'KB')
