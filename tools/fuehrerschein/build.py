"""Builds the question bank, the texts and the picture pack of the German edition.
   python3 tools/fuehrerschein/build.py Assets/PatenteArabo/Resources/PatenteArabo [preview folder]"""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import figs_de as figs
OUT = sys.argv[1]
THEMES = [(1, "Gefahrenlehre", 7), (2, "Verhalten im Straßenverkehr", 8), (3, "Vorfahrt und Vorrang", 4), (4, "Verkehrszeichen", 4),
          (5, "Umweltschutz", 1), (6, "Vorschriften über den Betrieb der Fahrzeuge", 2), (7, "Technik", 3), (8, "Eignung und Befähigung", 1)]
assert sum(t[2] for t in THEMES) == 30
g = {}
for f in ('bank1.py', 'bank2.py', 'bank3.py', 'bank4.py'): exec(open(os.path.join(here, f), encoding='utf-8').read(), g)
AR = re.compile('[\u0600-\u06ff]'); allq = []; seen = set()
for t, *_ in THEMES:
    for i, q in enumerate(g['Q%d' % t]):
        fig, pts, de, o, ans, ex, ar, ao, ax = q[:9]; num = q[9] if len(q) > 9 else ''
        w = de[:60]
        assert len(o) == len(ao) == 3 and ans and all(c in 'ABC' for c in ans) and list(ans) == sorted(set(ans)), w
        assert 2 <= pts <= 5 and not AR.search(de + ''.join(o) + ex) and AR.search(ar) and AR.search(ax), w
        assert '\n' not in de + ''.join(o) + ar + ''.join(ao), w
        assert de not in seen or fig, w
        if num:
            assert ans == 'A' and num in o[0], (w, num)      # the number typed at the exam is option A
        # the right answer must not always be A: rotate the options in a fixed way (numbers and letters stay in step)
        r = (i * 7 + t) % 3; order = [(k - r) % 3 for k in range(3)]
        o2 = [o[k] for k in order]; ao2 = [ao[k] for k in order]
        mask = sum(1 << order.index('ABC'.index(c)) for c in ans)
        allq.append(dict(id=t * 1000 + i + 1, t=t, fig=fig, p=pts, de=de, o=o2, k=mask, ex=ex, ar=ar, ao=ao2, ax=ax, z=num)); seen.add(de)
TRAPS = ["nur", "immer", "nie", "niemals", "höchstens", "mindestens", "nicht", "kein", "keine", "verboten", "außer", "alle", "jeder", "sofort"]
def traps(q):
    s = (q['de'] + ' ' + ' '.join(q['o'])).lower(); return [w for w in TRAPS if re.search(r'\b' + w + r'\b', s)]
stm = [dict(id=q['id'], q=q['id'], c=q['t'], it=q['de'], o=q['o'], k=q['k'], p=q['p'], z=q['z'], f=q['fig'], t=traps(q)) for q in allq]
ch = [dict(n=n, it=ti, count=sum(q['t'] == n for q in allq), exam=e, sec=0, c1=0) for n, ti, e in THEMES]
d = os.path.join(OUT, 'data'); i18n = os.path.join(OUT, 'i18n')
def dump(p, x): json.dump(x, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
dump(os.path.join(d, 'listato_b.json'), dict(version="Führerschein Deutschland, eigene Übungsfragen Klasse B, Stand Dezember 2026, %d Fragen" % len(stm), chapters=ch, stmts=stm))
def texts(n, pairs): dump(os.path.join(i18n, n), dict(ids=[p[0] for p in pairs], tx=[p[1] for p in pairs]))
texts('q_ar.json', [(q['id'], '\n'.join([q['ar']] + q['ao'])) for q in allq]); texts('ex_de.json', [(q['id'], q['ex']) for q in allq]); texts('ex_ar.json', [(q['id'], q['ax']) for q in allq])
extra = set()
lp = os.path.join(here, 'lessons.py')
if os.path.exists(lp):
    L = {}; exec(open(lp, encoding='utf-8').read(), L); L['write'](i18n, dump); extra = {x['f'] for x in L['LESSONS'] if x.get('f')}
keys = sorted({q['fig'] for q in allq} | extra | {'f_rouge', 'f_orange', 'f_vert', 's_v50'})
prev = sys.argv[2] if len(sys.argv) > 2 else None
if prev: os.makedirs(prev, exist_ok=True)
size = figs.pack(keys, os.path.join(d, 'figures.bytes'), prev)
import collections
print(len(stm), 'questions', [c['count'] for c in ch], 'points', collections.Counter(q['p'] for q in allq), 'right letter', collections.Counter(q['k'] for q in allq), len(keys), 'pictures', size // 1024, 'KB', sum(1 for q in allq if q['z']), 'number questions')
