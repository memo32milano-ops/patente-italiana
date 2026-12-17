import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import figs

OUT = sys.argv[1]  # .../Resources/PatenteArabo
THEMES = [  # n, French title, questions at the exam (sum 40)
    (1, "La circulation routière", 8), (2, "Le conducteur", 10), (3, "La route", 6), (4, "Les autres usagers", 5),
    (5, "Réglementation générale et notions diverses", 2), (6, "Les premiers secours", 2), (7, "Prendre et quitter son véhicule", 1),
    (8, "Mécanique et équipements", 2), (9, "Sécurité du passager et du véhicule", 2), (10, "L'environnement et l'écoconduite", 2)]
assert sum(t[2] for t in THEMES) == 40

allq = []
here = os.path.dirname(__file__)
for f, vs in [('bank1.py', [('Q', 1)]), ('bank2.py', [('Q', 2)]), ('bank3.py', [('Q', 3)]),
              ('bank4.py', [('Q4', 4), ('Q5', 5), ('Q6', 6)]), ('bank5.py', [('Q7', 7), ('Q8', 8), ('Q9', 9), ('Q10', 10)]),
              ('bank6.py', [('Q1', 1), ('Q2', 2), ('Q3', 3), ('Q4', 4)])]:
    g = {}; exec(open(os.path.join(here, f)).read(), g)
    for v, t in vs:
        for q in g[v]:
            fig, fr, opts, ans, ex, ar, aropts, arex = q
            assert len(opts) == len(aropts) and 2 <= len(opts) <= 4 and ans and all(ch in "ABCD"[:len(opts)] for ch in ans), fr
            assert '\n' not in fr + ''.join(opts) + ar + ''.join(aropts)
            allq.append(dict(t=t, fig=fig, fr=fr, opts=opts, ans=ans, ex=ex, ar=ar, aropts=aropts, arex=arex))

# stable ids: theme * 1000 + index in theme
cnt = {}
for q in allq:
    cnt[q['t']] = cnt.get(q['t'], 0) + 1
    q['id'] = q['t'] * 1000 + cnt[q['t']]

TRAPS = ["seulement", "uniquement", "toujours", "jamais", "interdit", "obligatoire", "sauf", "tous", "aucun", "même", "dans tous les cas", "obligatoirement"]
def traps(q):
    txt = (q['fr'] + ' ' + ' '.join(q['opts'])).lower()
    return [w for w in TRAPS if re.search(r'(?<![\w])' + re.escape(w) + r'(?![\w])', txt)]

stmts = []
for q in allq:
    k = 0
    for ch in q['ans']: k |= 1 << "ABCD".index(ch)
    stmts.append(dict(id=q['id'], q=q['id'], c=q['t'], it=q['fr'], o=q['opts'], k=k, f=q['fig'], t=traps(q)))
chapters = [dict(n=n, it=title, count=cnt.get(n, 0), exam=ex, sec=0, c1=0) for n, title, ex in THEMES]
for ch in chapters: assert ch['count'] >= ch['exam'], ch
data = dict(version="Permis France — questions d'entraînement au code de la route (ETG 2026), " + str(len(stmts)) + " questions", chapters=chapters, stmts=stmts)
d = os.path.join(OUT, 'data'); i18n = os.path.join(OUT, 'i18n')
json.dump(data, open(os.path.join(d, 'listato_b.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
def texts(name, pairs): json.dump(dict(ids=[p[0] for p in pairs], tx=[p[1] for p in pairs]), open(os.path.join(i18n, name), 'w'), ensure_ascii=False, separators=(',', ':'))
texts('q_ar.json', [(q['id'], '\n'.join([q['ar']] + q['aropts'])) for q in allq])
texts('ex_fr.json', [(q['id'], q['ex']) for q in allq])
texts('ex_ar.json', [(q['id'], q['arex']) for q in allq])

keys = sorted(set(q['fig'] for q in allq) | {'f_rouge', 'f_orange', 'f_vert', 's_v50'})
prev = sys.argv[2] if len(sys.argv) > 2 else None
if prev: os.makedirs(prev, exist_ok=True)
size = figs.pack(keys, os.path.join(d, 'figures.bytes'), prev)
print(len(stmts), 'questions,', len(keys), 'pictures,', size // 1024, 'KB')
