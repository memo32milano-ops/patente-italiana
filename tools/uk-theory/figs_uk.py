"""British signs, markings and situations (traffic keeps LEFT), on top of the shared drawing kit in figs.py.
Sign shapes are drawn from the public description of the UK traffic signs; no official artwork is copied."""
import math, io
import figs as F
from figs import *
from PIL import Image, ImageOps
P = math.pi
ME = (.15, .35, .85); RD = (.85, .1, .1); YL = (.92, .65, .1); GN = (.1, .5, .28); GY = (.55, .55, .6); LT = (.85, .85, .88)
N, S_, E_, W_ = -P/2, P/2, 0, P          # headings
UKG = (0, .42, .25); BROWN = (.42, .24, .1)
PEOPLE = '🚶🏃🚴🧒🏇🐕🛴🧍🧓🚜'

# ---- emoji that can look to the right ("flip")
_ap = F.apply_emoji
def apply_emoji(img):
    keep = list(F.PASTE); F.PASTE.clear()
    for p in keep:
        if not p: continue
        if p[4] == 'flip':
            m = ImageOps.mirror(img); F.PASTE.append((p[0], img.width - p[1], p[2], p[3], None)); _ap(m); img.paste(ImageOps.mirror(m), (0, 0))
        else: F.PASTE.append(p); _ap(img)
F.apply_emoji = apply_emoji
def right(ch, x, y, s): emoji(ch, x, y, s, 'flip')

def fit(c, s, x, y, size, maxw, col=BLACK):
    c.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = c.text_extents(s)[2]; text(c, s, x, y, size * min(1, maxw / w), col)
def plate(c, x, y, w, h, fill=WHITE, edge=None):
    rgb(c, WHITE); rr(c, x - w/2 - 5, y - h/2 - 5, w + 10, h + 10, 10); c.fill(); rgb(c, fill); rr(c, x - w/2, y - h/2, w, h, 7); c.fill()
    if edge: rgb(c, edge); c.set_line_width(4); rr(c, x - w/2 + 5, y - h/2 + 5, w - 10, h - 10, 5); c.stroke()
def bar(c, x, y, r): thick(c, [(x - r*.62, y - r*.62), (x + r*.62, y + r*.62)], r*.17, RED)
def poly(c, pts, col): rgb(c, col); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.fill()

# ================================================================= signs
def u_giveway(c, x, y, r): tri(c, x, y - r*.1, r*1.1, down=True); text(c, "GIVE", x, y - r*.42, r*.27); text(c, "WAY", x, y - r*.12, r*.27)
def s_nsl(c, x, y, r): disc(c, x, y, r, WHITE, (.75, .75, .75), .03); thick(c, [(x - r*.66, y + r*.66), (x + r*.66, y - r*.66)], r*.26)
def u_nomotor(c, x, y, r): disc(c, x, y, r); emoji("🏍️", x, y - r*.32, r*.72, BLACK); emoji("🚘", x, y + r*.32, r*.68, BLACK)
def u_noright(c, x, y, r):
    disc(c, x, y, r); arrow(c, [(x - r*.22, y + r*.5), (x - r*.22, y - r*.12), (x + r*.22, y - r*.12)], r*.17, BLACK, r*.3); bar(c, x, y, r)
def u_nouturn(c, x, y, r):
    disc(c, x, y, r); rgb(c, BLACK); c.set_line_width(r*.17); c.move_to(x + r*.25, y + r*.5); c.line_to(x + r*.25, y - r*.12); c.arc_negative(x, y - r*.12, r*.25, 0, P); c.line_to(x - r*.25, y + r*.1); c.stroke()
    poly(c, [(x - r*.5, y + r*.08), (x, y + r*.08), (x - r*.25, y + r*.42)], BLACK); bar(c, x, y, r)
def u_noover(c, x, y, r): disc(c, x, y, r); emoji("🚘", x - r*.32, y, r*.62, BLACK); emoji("🚘", x + r*.32, y, r*.62, RED)
def u_noover_prio(c, x, y, r):
    disc(c, x, y, r); arrow(c, [(x - r*.27, y + r*.5), (x - r*.27, y - r*.2)], r*.17, RED, r*.3); arrow(c, [(x + r*.27, y - r*.5), (x + r*.27, y + r*.2)], r*.17, BLACK, r*.3)
def u_prio_over(c, x, y, r):
    blue_rect(c, x, y, r*1.7, r*1.7); arrow(c, [(x - r*.35, y + r*.6), (x - r*.35, y - r*.25)], r*.25, WHITE, r*.42); arrow(c, [(x + r*.4, y - r*.6), (x + r*.4, y + r*.3)], r*.15, RED, r*.28)
def T(fn):
    def f(c, x, y, r): r *= 1.12; tri(c, x, y, r); fn(c, x, y + r*.08, r)
    return f
u_crossroads = T(lambda c, x, y, r: (thick(c, [(x, y - r*.36), (x, y + r*.34)], r*.15), thick(c, [(x - r*.3, y + r*.06), (x + r*.3, y + r*.06)], r*.08)))
u_tjunction = T(lambda c, x, y, r: (thick(c, [(x - r*.3, y - r*.08), (x + r*.3, y - r*.08)], r*.15), thick(c, [(x, y - r*.05), (x, y + r*.34)], r*.09)))
def s_giratoire_danger(c, x, y, r): c.save(); c.translate(2*x, 0); c.scale(-1, 1); F.s_giratoire_danger(c, x, y, r*1.12); c.restore()
def u_miniround(c, x, y, r): disc(c, x, y, r, BLUE, None); c.save(); c.translate(2*x, 0); c.scale(-1, 1); round_arrows(c, x, y, r*.5, WHITE, r*.13); c.restore()
u_slippery = T(lambda c, x, y, r: F._glissant(c, x, y, r))
s_double_sens = T(lambda c, x, y, r: (arrow(c, [(x - r*.14, y - r*.28), (x - r*.14, y + r*.16)], r*.07, BLACK, r*.14), arrow(c, [(x + r*.14, y + r*.32), (x + r*.14, y - r*.1)], r*.07, BLACK, r*.14)))
u_twoway_cross = T(lambda c, x, y, r: (arrow(c, [(x - r*.24, y - r*.06), (x + r*.16, y - r*.06)], r*.07, BLACK, r*.14), arrow(c, [(x + r*.34, y + r*.22), (x - r*.24, y + r*.22)], r*.07, BLACK, r*.14)))
u_hump = T(lambda c, x, y, r: F._bump(c, x, y, r))
def _hill(c, x, y, r): poly(c, [(x - r*.4, y - r*.02), (x + r*.4, y + r*.32), (x - r*.4, y + r*.32)], BLACK); text(c, "10%", x + r*.13, y - r*.06, r*.2)
u_hill = T(_hill)
u_level_gate = T(lambda c, x, y, r: F._pn(c, x, y, r))
u_level_nogate = T(lambda c, x, y, r: emoji("🚂", x, y + r*.08, r*.62, BLACK))
u_children = T(lambda c, x, y, r: (emoji("🏃", x - r*.15, y + r*.04, r*.46, BLACK), emoji("🏃", x + r*.17, y + r*.12, r*.34, BLACK)))
def _zeb(c, x, y, r): [ (rgb(c, BLACK), c.rectangle(x - r*.4 + i*r*.18, y + r*.24, r*.1, r*.09), c.fill()) for i in range(5)]; emoji("🚶", x, y - r*.05, r*.5, BLACK)
u_zebra_sign = T(_zeb)
def _dig(c, x, y, r):
    rgb(c, BLACK); c.arc(x - r*.02, y - r*.24, r*.075, 0, 7); c.fill(); thick(c, [(x - r*.06, y - r*.15), (x - r*.14, y + r*.08)], r*.12)
    thick(c, [(x - r*.14, y + r*.06), (x - r*.05, y + r*.18), (x - r*.08, y + r*.34)], r*.07); thick(c, [(x - r*.16, y + r*.06), (x - r*.24, y + r*.2), (x - r*.3, y + r*.34)], r*.07)
    thick(c, [(x - r*.08, y - r*.12), (x + r*.08, y + r*.04)], r*.05); thick(c, [(x - r*.06, y - r*.04), (x + r*.2, y + r*.2)], r*.035); rgb(c, BLACK); c.arc(x + r*.27, y + r*.34, r*.16, P, 0); c.fill()
u_roadworks = T(_dig)
u_cycleroute = T(lambda c, x, y, r: emoji("🚲", x, y + r*.08, r*.62, BLACK))
def u_nowait(c, x, y, r): disc(c, x, y, r, BLUE); bar(c, x, y, r)
def u_clearway(c, x, y, r): u_nowait(c, x, y, r); thick(c, [(x + r*.62, y - r*.62), (x - r*.62, y + r*.62)], r*.17, RED)
def u_keepleft(c, x, y, r): disc(c, x, y, r, BLUE, None); arrow(c, [(x + r*.42, y - r*.42), (x - r*.22, y + r*.22)], r*.2, WHITE, r*.38)
def u_oneway(c, x, y, r): blue_rect(c, x, y, r*1.3, r*1.8); arrow(c, [(x, y + r*.65), (x, y - r*.25)], r*.24, WHITE, r*.42)
def u_deadend(c, x, y, r):
    blue_rect(c, x, y, r*1.6, r*1.6); rgb(c, WHITE); c.rectangle(x - r*.12, y - r*.25, r*.24, r*.9); c.fill(); rgb(c, RED); c.rectangle(x - r*.4, y - r*.5, r*.8, r*.27); c.fill()
def u_brown(c, x, y, r): plate(c, x - r*.2, y, r*2.7, r*1.1, BROWN); emoji("🏰", x - r*1.1, y, r*.7, WHITE); fit(c, "Old Castle", x + r*.05, y - r*.15, r*.33, r*1.5, WHITE); fit(c, "2 miles", x + r*.05, y + r*.28, r*.22, r*1.4, WHITE)
def u_bluecircle(c, x, y, r): disc(c, x, y, r, BLUE, None); arrow(c, [(x + r*.55, y), (x - r*.3, y)], r*.2, WHITE, r*.38)
def u_circle_red(c, x, y, r): speed(30)(c, x, y, r)
def u_triangle(c, x, y, r): F.s_danger(c, x, y, r*1.12)
def s_mway(c, x, y, r):
    blue_rect(c, x, y, r*1.6, r*1.7); rgb(c, WHITE); w = r*.13
    for s in (-1, 1): poly(c, [(x + s*r*.1, y - r*.62), (x + s*r*.26, y - r*.62), (x + s*r*.62, y + r*.7), (x + s*r*.3, y + r*.7)], WHITE)
    rgb(c, WHITE); c.rectangle(x - r*.62, y - r*.2, r*1.24, r*.17); c.fill(); rgb(c, BLUE); c.rectangle(x - r*.05, y - r*.62, r*.1, r*1.3); c.fill()
def gantry(c, draw):
    road_mway(c); rgb(c, (.5, .52, .55)); c.rectangle(60, 88, 520, 12); c.fill(); c.rectangle(60, 88, 12, 240); c.fill(); c.rectangle(568, 88, 12, 240); c.fill()
    for i in range(3): x = 170 + i*150; rgb(c, (.06, .06, .07)); rr(c, x - 52, 92, 104, 96, 8); c.fill(); draw(c, x, 140, i)
def road_mway(c):
    road_bg(c); rgb(c, (.36, .36, .38)); c.move_to(210, 212); c.line_to(430, 212); c.line_to(W + 60, H); c.line_to(-60, H); c.close_path(); c.fill()
    for a, b in ((283, 186), (357, 454)):
        for i in range(6):
            t0 = (i/6)**1.6; t1 = ((i + .5)/6)**1.6; w0, w1 = 1 + t0*5, 1 + t1*5; xa, xb = a + (b - a)*t0, a + (b - a)*t1; ya, yb = 212 + t0*268, 212 + t1*268
            poly(c, [(xa - w0, ya), (xa + w0, ya), (xb + w1, yb), (xb - w1, yb)], WHITE)
def u_redx(c): gantry(c, lambda c, x, y, i: (thick(c, [(x - 28, y - 28), (x + 28, y + 28)], 13, RED), thick(c, [(x + 28, y - 28), (x - 28, y + 28)], 13, RED)) if i == 0 else (text(c, "40", x, y, 48, WHITE), rgb(c, RED), c.set_line_width(7), c.arc(x, y, 40, 0, 7), c.stroke()))
def u_smart50(c): gantry(c, lambda c, x, y, i: (text(c, "50", x, y, 48, WHITE), rgb(c, RED), c.set_line_width(7), c.arc(x, y, 40, 0, 7), c.stroke()))
def studs(col, x0):
    def f(c):
        road_mway(c)
        for i in range(7):
            t = ((i + .4)/7)**1.5; xa, xb = x0; x = xa + (xb - xa)*t; y = 212 + t*268; k = 3 + t*14
            rgb(c, col, .35); c.arc(x, y, k*1.8, 0, 7); c.fill(); rgb(c, col); rr(c, x - k, y - k*.45, k*2, k*.9, 3); c.fill()
    return f
SG = {k: v for k, v in list(globals().items()) if (k.startswith('u_') or k in ('s_nsl', 's_giratoire_danger', 's_double_sens', 's_mway')) and callable(v) and k not in ('u_redx', 'u_smart50')}
SG.update(s_stop=s_stop, s_sens_interdit=s_sens_interdit)
M = {}
def m(f): M[f.__name__] = f; return f
def _roadm(c, w=200):          # a road with a kerb and a pavement seen from above, car keeps left (top)
    grass(c); hroad(c, 240, w); dash_h(c, 240); rgb(c, (.76, .76, .73)); c.rectangle(0, 240 - w/2 - 44, W, 44); c.fill(); c.rectangle(0, 240 + w/2, W, 44); c.fill()
def two(c): _roadm(c, 190)
Yn, Ys = 192, 288              # lane centres: east-bound (top, left side), west-bound (bottom)
def dead(c, *a): car(c, *a)
def cross(c, w=170):
    grass(c); hroad(c, 240, w); vroad(c, 320, w); a = w/2; dash_h(c, 240, 0, 320 - a - 8); dash_h(c, 240, 320 + a + 8, W); dash_v(c, 320, 0, 240 - a - 8); dash_v(c, 320, 240 + a + 8, H)
Xn, Xs = 278, 362              # north-bound lane is the left one
def gw(c, x0, x1, y, vert=False):   # double broken give-way line
    for k in (0, 9): (dash_v if vert else dash_h)(c, y + k, x0, x1, WHITE, False, 4)
def teej(c, w=170):            # main road at the top, side road from the bottom
    grass(c); hroad(c, 170, w); dash_h(c, 170); vroadpart(c, 320, 170 + w/2, 150); dash_v(c, 320, 170 + w/2 + 26, H); gw(c, 250, 318, 170 + w/2 + 4)
def vroadpart(c, x, y0, w): rgb(c, (.33, .33, .36)); c.rectangle(x - w/2, y0 - 2, w, H - y0 + 2); c.fill()
def zebra(c, x=320, w=190, bw=80, y=240):
    rgb(c, WHITE); n = int(w // 32)
    for i in range(n): c.rectangle(x - bw/2, y - w/2 + 8 + i*32, bw, 17); c.fill()
def zig(c, x0, x1, y):
    n = int((x1 - x0)//24); thick(c, [(x0 + i*24, y + (6 if i % 2 else -6)) for i in range(n + 1)], 4, WHITE)
def stopd(v, think, brake):
    def f(c):
        two(c); car(c, 80, Yn, E_, ME); tot = think + brake; L = 430*tot/96 + 20; a = L*think/tot
        rgb(c, (1, .8, .1)); c.rectangle(125, 276, a, 30); c.fill(); rgb(c, RD); c.rectangle(125 + a, 276, L - a, 30); c.fill()
        text(c, "%d mph" % v, 320, 410, 50, WHITE); text(c, "thinking", 165, 455, 22, (1, .85, .2)); text(c, "braking", 300, 455, 22, (1, .6, .55)); text(c, "= ? metres", 470, 455, 26, WHITE)
    return f
for v, a, b in ((20, 6, 6), (30, 9, 14), (40, 12, 24), (50, 15, 38), (60, 18, 55), (70, 21, 75)): M['k_stop%d' % v] = stopd(v, a, b)
@m
def k_long_vehicle(c): cross(c, 190); lorry(c, 290, 400, N); arrow(c, [(290, 320), (330, 250), (290, 190), (150, 190)], 6, (1, .85, .1), 16); car(c, 268, 462, N, ME, 60)
def lorry(c, x, y, a, L=170, col=(.9, .9, .92), cab=RD):
    c.save(); c.translate(x, y); c.rotate(a); rgb(c, (0, 0, 0), .25); rr(c, -L/2 + 4, -24, L, 56, 6); c.fill(); rgb(c, col); rr(c, -L/2, -28, L*.74, 56, 5); c.fill()
    rgb(c, cab); rr(c, L*.27, -26, L*.23, 52, 9); c.fill(); rgb(c, (.15, .2, .3)); c.rectangle(L*.42, -21, L*.05, 42); c.fill(); c.restore()
def bus(c, x, y, a, L=170):
    lorry(c, x, y, a, L, RD, RD)
@m
def k_junction_view(c): teej(c); [car(c, x, 232, W_, GY) for x in (110, 200)]; [car(c, x, 232, W_, GY) for x in (440, 530)]; car(c, 284, 330, N, ME); car(c, 60, 130, E_, RD); mark_arrow(c, [(284, 285), (284, 250)])
@m
def k_bus(c): two(c); bus(c, 380, 172, E_); rgb(c, ORANGE); c.arc(460, 200, 9, 0, 7); c.arc(300, 200, 9, 0, 7); c.fill(); car(c, 120, Yn, E_, ME); mark_arrow(c, [(470, 185), (540, 205)])
@m
def k_emergency(c): two(c); car(c, 420, Yn, E_, ME); right("🚑", 200, 200, 86); [ (rgb(c, (.2, .5, 1), .5), c.arc(170, 160, r, 0, 7), c.fill()) for r in (10, 20)]; mark_arrow(c, [(465, 190), (540, 165)])
@m
def k_zebra(c): two(c); zebra(c); zig(c, 380, 620, 158); zig(c, 20, 260, 158); emoji("🧍", 320, 122, 56); emoji("🧍", 350, 122, 50); car(c, 130, Yn, E_, ME); [ (rgb(c, (1, .6, 0)), c.arc(x, y, 15, 0, 7), c.fill()) for x, y in ((268, 122), (372, 358))]
@m
def k_two_second(c): two(c); car(c, 520, Yn, E_, RD); car(c, 140, Yn, E_, ME); thick(c, [(185, 245), (478, 245)], 4, (1, .9, .1)); thick(c, [(185, 232), (185, 258)], 4, (1, .9, .1)); thick(c, [(478, 232), (478, 258)], 4, (1, .9, .1)); text(c, "? seconds", 330, 290, 34, (1, .95, .3))
@m
def k_queue_junction(c): teej(c); [car(c, x, 212, W_, GY) for x in (20, 110, 200)]; car(c, 460, 212, W_, ME); car(c, 284, 330, N, YL); mark_arrow(c, [(415, 212), (260, 212)], (1, .5, .4))
@m
def k_amber(c): light_uk(c, 2)
@m
def k_slow_tractor(c): two(c); right("🚜", 480, 188, 92); [car(c, x, Yn, E_, k) for x, k in ((370, RD), (270, YL), (170, GY), (70, GN))]; mark_arrow(c, [(525, 180), (600, 145)])
@m
def k_tyre_grip(c): two(c); car(c, 100, Yn, E_, ME); rgb(c, (1, .8, .1)); c.rectangle(145, 180, 170, 24); c.fill(); text(c, "thinking distance", 330, 285, 30, WHITE); emoji("🧠", 230, 122, 60)
def kids(c): emoji("⚽", 400, 205, 32); emoji("🧒", 410, 122, 54)
@m
def k_ball(c): two(c); [car(c, x, 165, E_, GY) for x in (300, 500, 590)]; car(c, 110, 205, E_, ME); kids(c)
@m
def k_parked(c): two(c); [car(c, x, 168, E_, k) for x, k in ((270, GY), (370, YL), (470, GN), (570, GY))]; thick(c, [(395, 190), (420, 222)], 7, YL); emoji("🧍", 440, 215, 44); car(c, 120, 215, E_, ME)
@m
def k_cyclist_shoulder(c): two(c); right("🚴", 390, 175, 64); car(c, 160, Yn, E_, ME); mark_arrow(c, [(425, 185), (480, 225), (560, 232)]); emoji("👀", 392, 122, 40)
@m
def k_ice_van(c): two(c); right("🚐", 420, 165, 90); emoji("🍦", 420, 112, 44); emoji("🧒", 500, 215, 50); car(c, 130, Yn, E_, ME)
@m
def k_bus_stop(c): two(c); bus(c, 400, 312, W_); emoji("🧍", 510, 255, 50); car(c, 120, Yn, E_, ME); mark_arrow(c, [(510, 225), (510, 175)], (1, .5, .4))
@m
def k_bend(c): road_bg(c); pole(c, 200, 180); F.s_virage_droite(c, 200, 180, 118)
@m
def k_side_road(c):
    grass(c); hroad(c, 300, 170); dash_h(c, 300); rgb(c, (.33, .33, .36)); c.rectangle(330, 0, 150, 216); c.fill(); dash_v(c, 405, 0, 190);  gw(c, 408, 478, 200)
    car(c, 443, 150, S_, RD); car(c, 130, 258, E_, ME); mark_arrow(c, [(180, 258), (320, 258)])
@m
def k_roadworks(c):
    road_bg(c); pole(c, 150, 170); u_roadworks(c, 150, 170, 96); pole(c, 150, 300); speed(30)(c, 150, 300, 48)
    for i in range(5): x, y = 360 + i*42, 250 + i*44; poly(c, [(x, y - 34), (x + 15, y + 10), (x - 15, y + 10)], ORANGE); thick(c, [(x - 8, y - 10), (x + 8, y - 10)], 6, WHITE)
@m
def k_level(c):
    road_bg(c); pole(c, 210, 170); rgb(c, BLACK); rr(c, 120, 120, 180, 130, 10); c.fill()
    for x in (165, 255): rgb(c, RED); c.arc(x, 180, 26, 0, 7); c.fill(); rays(c, x, 180, 30, RED)
    rgb(c, (.3, .2, .02)); c.arc(210, 228, 14, 0, 7); c.fill(); thick(c, [(240, 330), (620, 300)], 14, WHITE)
    for i in range(5): thick(c, [(270 + i*75, 327.6 - i*6), (305 + i*75, 325 - i*6)], 14, RED)
@m
def k_overtake_blind(c):
    road_bg(c); rgb(c, (.42, .62, .28)); c.move_to(0, 235); c.curve_to(200, 175, 440, 175, W, 235); c.line_to(W, 262); c.line_to(0, 262); c.close_path(); c.fill(); emoji("🚛", 250, 370, 130)
@m
def k_sun(c): road_bg(c); rgb(c, (1, .95, .5), .35); c.arc(320, 170, 170, 0, 7); c.fill(); rgb(c, (1, .97, .7)); c.arc(320, 170, 62, 0, 7); c.fill()
@m
def k_school(c):
    road_bg(c); pole(c, 200, 170); u_children(c, 200, 150, 100); plate(c, 200, 238, 150, 44, WHITE, BLACK); text(c, "School", 200, 238, 28)
    for x in (165, 235): rgb(c, (1, .65, 0)); c.arc(x, 300, 20, 0, 7); c.fill(); rays(c, x, 300, 23, (1, .7, 0))
@m
def k_reverse_lights(c): rgb(c, (.36, .36, .38)); c.paint(); [thick(c, [(x, 120), (x, 420)], 6, WHITE) for x in (130, 510)]; car_rear(c, 320, 300, 1.35); [ (rgb(c, WHITE), c.rectangle(x, 282, 34, 20), c.fill()) for x in (218, 388)]; [rays(c, x, 292, 24, WHITE) for x in (235, 405)]
@m
def k_puddle(c): two(c); rgb(c, (.45, .62, .8)); c.save(); c.translate(400, 195); c.scale(1.9, .8); c.arc(0, 0, 45, 0, 7); c.fill(); c.restore(); car(c, 130, Yn, E_, ME); emoji("🚶", 420, 122, 54)
@m
def k_dog(c): two(c); right("🐕", 380, 128, 62); emoji("🏃", 250, 122, 54, 'flip'); car(c, 110, Yn, E_, ME); mark_arrow(c, [(420, 140), (470, 190)], (1, .5, .4))
@m
def k_overtake_bike(c): two(c); right("🚴", 360, 172, 58); car(c, 360, 262, E_, ME); thick(c, [(360, 194), (360, 238)], 4, (1, .9, .1)); text(c, "?", 395, 216, 36, (1, .95, .3)); car(c, 80, Yn, E_, GY)
def left_turn(c, who):
    grass(c); hroad(c, 330, 170); dash_h(c, 330); rgb(c, (.33, .33, .36)); c.rectangle(330, 0, 150, 246); c.fill(); dash_v(c, 405, 0, 220); car(c, 170, 288, E_, ME); mark_arrow(c, [(215, 288), (330, 285), (366, 250), (366, 170)]); who(c)
@m
def k_turn_left_ped(c): left_turn(c, lambda c: (right("🚶", 300, 200, 64), mark_arrow(c, [(335, 205), (470, 205)], (1, .5, .4))))
@m
def k_turn_left_bike(c): left_turn(c, lambda c: (right("🚴", 270, 258, 56), mark_arrow(c, [(310, 258), (560, 258)], (1, .5, .4))))
@m
def k_lollipop(c):
    two(c); emoji("🧒", 300, 190, 50); emoji("🧒", 345, 190, 50); emoji("🧍", 395, 185, 66); thick(c, [(430, 230), (430, 120)], 6, WHITE); disc(c, 430, 95, 40, (1, .85, 0), RED, .14); text(c, "STOP", 430, 95, 21); car(c, 110, Yn, E_, ME)
@m
def k_ped_road(c): road_bg(c); emoji("🚶", 470, 330, 110); emoji("🚗", 210, 400, 110)
@m
def k_cycle_group(c): two(c); right("🚴", 380, 172, 58); right("🚴", 380, 218, 58); car(c, 150, Yn, E_, ME)
def rab(c, R=175, r=70):
    grass(c); hroad(c, 240, 170); vroad(c, 320, 170); rgb(c, (.33, .33, .36)); c.arc(320, 240, R, 0, 7); c.fill(); rgb(c, (.42, .62, .28)); c.arc(320, 240, r, 0, 7); c.fill(); rgb(c, WHITE); c.set_line_width(3); c.arc(320, 240, r, 0, 7); c.stroke()
    dash_v(c, 320, 0, 60); dash_v(c, 320, 420, H); dash_h(c, 240, 0, 140); dash_h(c, 240, 500, W)
    rgb(c, WHITE); c.set_line_width(5); c.set_dash([14, 9]); c.arc(320, 240, R, S_ + .03, S_ + .5); c.stroke(); c.set_dash([])
@m
def k_round(c): rab(c); car(c, 280, 445, N, ME); car(c, 440, 285, S_ + .45, RD); mark_arrow(c, [(425, 325), (370, 360), (310, 365)], (1, .5, .4)); mark_arrow(c, [(280, 400), (275, 372)])
@m
def k_cyclist_round(c): rab(c); emoji("🚴", 255, 420, 54); car(c, 292, 452, N, ME, 60)
@m
def k_lorry_round(c): rab(c); lorry(c, 200, 270, N + .2, 150); car(c, 262, 420, N, ME)
@m
def k_miniround(c): cross(c); rgb(c, WHITE); c.arc(320, 240, 34, 0, 7); c.fill(); car(c, Xn, 420, N, ME); mark_arrow(c, [(Xn, 372), (268, 250), (290, 195), (340, 180), (400, 200), (520, 205)])
@m
def k_toucan(c): two(c); [thick(c, [(x, 146), (x, 334)], 4, WHITE) for x in (270, 370)]; emoji("🚶", 300, 205, 58); emoji("🚲", 345, 205, 54); car(c, 110, Yn, E_, ME)
@m
def k_asl(c): grass(c); vroad(c, 320, 220); dash_v(c, 320, 260, H, WHITE, True); rgb(c, (.65, .2, .16)); c.rectangle(212, 178, 106, 84); c.fill(); rgb(c, WHITE); c.rectangle(212, 170, 106, 9); c.fill(); c.rectangle(212, 262, 106, 9); c.fill(); emoji("🚲", 265, 220, 66, WHITE); car(c, 265, 340, N, ME)
def rails(c, y=190):
    for d in (-16, 16): thick(c, [(0, y + d), (W, y + d)], 4, (.75, .75, .78))
@m
def k_tram(c): two(c); rails(c); rgb(c, (.1, .55, .5)); rr(c, 330, 160, 280, 62, 12); c.fill(); rgb(c, (.85, .92, .95)); [ (c.rectangle(350 + i*42, 168, 30, 14), c.fill()) for i in range(6)]; car(c, 130, Yn, E_, ME)
@m
def k_tram_lane(c): two(c); thick(c, [(180, 340), (480, 140)], 4, (.75, .75, .78)); thick(c, [(214, 340), (514, 140)], 4, (.75, .75, .78)); right("🚴", 270, 190, 66)
@m
def k_overtake(c): two(c); lorry(c, 330, Yn, E_, 150); car(c, 160, Yn, E_, ME); mark_arrow(c, [(205, 200), (250, 280), (430, 285), (500, 205)])
@m
def k_single_track(c): grass(c); hroad(c, 240, 90); rgb(c, (.33, .33, .36)); c.move_to(170, 200); c.line_to(200, 150); c.line_to(350, 150); c.line_to(380, 200); c.close_path(); c.fill(); car(c, 90, 240, E_, ME); car(c, 540, 240, W_, RD); mark_arrow(c, [(135, 235), (200, 180), (290, 175)]); plate(c, 275, 90, 130, 60, WHITE, BLACK); fit(c, "Passing place", 275, 90, 24, 110)
def mway(c):
    grass(c); hroad(c, 230, 330); rgb(c, WHITE); c.rectangle(0, 118, W, 5); c.fill(); dash_h(c, 208); dash_h(c, 298); rgb(c, (.6, .62, .65)); c.rectangle(0, 396, W, 10); c.fill(); c.rectangle(0, 52, W, 6); c.fill()
L1, L2, L3 = 164, 253, 345     # left, middle, right lane, traffic goes right
@m
def k_mway_lanes(c): mway(c); car(c, 160, L2, E_, ME); text(c, "1", 600, L1, 40, WHITE); text(c, "2", 600, L2, 40, WHITE); text(c, "3", 600, L3, 40, WHITE)
@m
def k_mway_join(c): mway(c); rgb(c, (.33, .33, .36)); c.move_to(0, 0); c.line_to(110, 0); c.line_to(470, 116); c.line_to(200, 120); c.line_to(0, 60); c.close_path(); c.fill(); car(c, 160, 52, .32, ME); car(c, 330, L1, E_, RD); mark_arrow(c, [(200, 66), (320, 108), (470, 150)])
@m
def k_mway_breakdown(c): mway(c); car(c, 330, 88, E_, ME); [ (rgb(c, ORANGE), c.arc(x, y, 8, 0, 7), c.fill()) for x in (293, 367) for y in (70, 106)]; emoji("🧍", 440, 28, 46); lorry(c, 160, L1, E_, 150)
@m
def k_era(c): mway(c); rgb(c, (.93, .5, .12)); c.move_to(150, 116); c.line_to(210, 62); c.line_to(480, 62); c.line_to(540, 116); c.close_path(); c.fill(); plate(c, 340, 28, 150, 42, BLUE); text(c, "SOS", 340, 28, 28, WHITE); car(c, 330, 90, E_, ME)
@m
def k_mway_miss(c): mway(c); rgb(c, (.33, .33, .36)); c.move_to(120, 116); c.line_to(330, 0); c.line_to(430, 0); c.line_to(330, 116); c.close_path(); c.fill(); car(c, 480, L1, E_, ME); plate(c, 520, 30, 160, 46, BLUE); text(c, "Exit 12", 520, 30, 28, WHITE)
@m
def k_mway_right(c): mway(c); [car(c, x, L2, E_, k) for x, k in ((120, GY), (230, YL), (340, GY), (450, RD))]; car(c, 250, L1, E_, ME); mark_arrow(c, [(295, L1), (400, L1)])
@m
def k_mway_right_lane(c): mway(c); car(c, 380, L3, E_, ME); rgb(c, LT); rr(c, 215, L3 - 26, 112, 52, 6); c.fill(); thick(c, [(327, L3), (342, L3)], 6)
@m
def k_hazard_mway(c): mway(c); [car(c, x, y, E_, GY) for x in (430, 530, 625) for y in (L1, L2, L3)]; car(c, 180, L2, E_, ME); [ (rgb(c, ORANGE), c.arc(x, y, 9, 0, 7), c.fill()) for x in (143, 217) for y in (L2 - 18, L2 + 18)]
@m
def k_boxj(c):
    cross(c, 180); rgb(c, YELLOW); c.save(); c.rectangle(232, 152, 176, 176); c.clip(); c.set_line_width(4)
    for i in range(-8, 16): c.move_to(232 + i*30, 152); c.line_to(232 + i*30 + 176, 328); c.move_to(408 - i*30, 152); c.line_to(408 - i*30 - 176, 328)
    c.stroke(); c.restore(); c.set_line_width(5); rgb(c, YELLOW); c.rectangle(232, 152, 176, 176); c.stroke(); car(c, 276, 420, N, ME); car(c, 276, 105, N, RD); car(c, 276, 30, N, GY)
@m
def k_equal(c): cross(c); car(c, Xn, 420, N, ME); car(c, 100, 198, E_, YL); car(c, 545, 282, W_, RD); car(c, Xs, 60, S_, GN)
@m
def k_right_turn(c): cross(c); car(c, 298, 372, N, ME); car(c, Xs, 60, S_, RD); mark_arrow(c, [(298, 325), (305, 262), (400, 205), (520, 200)]); mark_arrow(c, [(Xs, 108), (Xs, 330)], (1, .5, .4))
@m
def k_dual_cross(c): grass(c); hroad(c, 110, 130); hroad(c, 270, 130); dash_h(c, 110); dash_h(c, 270); vroadpart(c, 320, 330, 150); rgb(c, (.33, .33, .36)); c.rectangle(265, 172, 110, 36); c.fill(); gw(c, 250, 318, 340); car(c, 284, 410, N, ME); car(c, 560, 238, W_, RD); car(c, 90, 78, E_, YL); mark_arrow(c, [(284, 362), (290, 190), (340, 140 - 0), (560, 80)]) if False else mark_arrow(c, [(284, 362), (290, 180), (360, 80), (520, 78)])
@m
def k_park_junction(c): teej(c); car(c, 430, 232, W_, RD); thick(c, [(395, 275), (470, 275)], 4, (1, .9, .1)); text(c, "? m", 432, 305, 34, (1, .95, .3)); car(c, 284, 340, N, ME)
def kerb(c, col, n):
    road_bg(c); rgb(c, (.76, .76, .73)); c.move_to(290, 212); c.line_to(20, H); c.line_to(-260, H); c.line_to(262, 212); c.close_path(); c.fill()
    for k in range(n): a = 8 + k*26; poly(c, [(291 + k*2, 212), (293 + k*2, 212), (20 + a + 14, H), (20 + a, H)], col)
@m
def k_doubleyellow(c): kerb(c, YELLOW, 2)
@m
def u_redroute(c): kerb(c, RED, 2)
@m
def k_zigzag(c): two(c); zebra(c, 440); zig(c, 20, 380, 158); zig(c, 20, 380, 322); zig(c, 20, 380, 240); car(c, 250, 195, E_, RD); car(c, 90, 195, E_, ME); mark_arrow(c, [(135, 205), (190, 280), (330, 280)], (1, .5, .4))
@m
def k_reverse(c): grass(c); hroad(c, 170, 170); dash_h(c, 170); rgb(c, (.5, .5, .52)); c.rectangle(270, 254, 100, 230); c.fill(); car(c, 320, 360, S_, ME); mark_arrow(c, [(320, 312), (320, 250)]); emoji("🧒", 400, 235, 46); emoji("❓", 320, 215, 40)
@m
def k_onecoming(c): two(c); car(c, 330, 172, E_, GY); car(c, 120, Yn, E_, ME); car(c, 540, Ys, W_, RD); mark_arrow(c, [(495, Ys), (400, Ys)], (1, .5, .4))
@m
def k_buslane(c): grass(c); hroad(c, 240, 260); dash_h(c, 240, 0, W, WHITE, True); rgb(c, (.62, .22, .18)); c.rectangle(0, 111, W, 62); c.fill(); rgb(c, WHITE); c.rectangle(0, 173, W, 7); c.fill(); text(c, "BUS LANE", 430, 143, 34, WHITE); car(c, 160, 210, E_, ME); blue_rect(c, 540, 50, 160, 76); emoji("🚌", 495, 40, 40, WHITE); text(c, "7 - 10 am", 540, 74, 20, WHITE)
@m
def k_cyclelane(c): two(c); rgb(c, WHITE); c.rectangle(0, 180, W, 5); c.fill(); [emoji("🚲", x, 163, 34, WHITE) for x in (120, 420)]; car(c, 260, 212, E_, ME)
@m
def k_uturn(c): two(c); car(c, 160, Yn, E_, ME); mark_arrow(c, [(205, Yn), (330, 195), (380, 240), (330, 285), (190, 288)]); emoji("❓", 460, 240, 60)
@m
def k_solidlines(c): grass(c); hroad(c, 240, 190); dash_h(c, 234, 0, W, WHITE, True, 5); dash_h(c, 248, 0, W, WHITE, False, 5); car(c, 150, Yn, E_, ME); car(c, 330, Yn, E_, YL); mark_arrow(c, [(195, 200), (240, 285), (420, 288)], (1, .5, .4))
@m
def k_lane_arrows(c):
    grass(c); vroad(c, 320, 330); dash_v(c, 210 + 0); dash_v(c, 320); rgb(c, WHITE); c.rectangle(155, 60, 165, 9); c.fill()
    arrow(c, [(185, 230), (185, 150), (170, 150)], 9, WHITE, 22); arrow(c, [(265, 230), (265, 135)], 9, WHITE, 24); car(c, 183, 370, N, ME)
@m
def k_give_ped_junction(c): teej(c); car(c, 284, 400, N, ME); right("🚶", 215, 300, 60); mark_arrow(c, [(250, 310), (390, 310)], (1, .5, .4))
@m
def k_triangle(c): road_bg(c); car_rear(c, 240, 262, .55); tri(c, 170, 420, 48); arrow(c, [(215, 415), (240, 320)], 5, (1, .85, .1), 14); text(c, "? m", 320, 400, 40, WHITE)
SIGN_SCENES = {}
def light_uk(c, lit, both=None, blink=False, arrow_=False, off=False):
    road_bg(c); x, y = 210, 150; pole(c, x, y); rgb(c, WHITE); rr(c, x - 60, y - 158, 120, 316, 20); c.fill(); rgb(c, (.08, .08, .08)); rr(c, x - 54, y - 152, 108, 304, 18); c.fill()
    for i, col in enumerate((RED, ORANGE, GREEN)):
        on = not off and (lit == i or both == i); rgb(c, col if on else (.24, .24, .24)); c.arc(x, y - 95 + i*95, 36, 0, 7); c.fill()
        if on and blink: rays(c, x, y - 95 + i*95, 42, col)
    if arrow_: rgb(c, (.08, .08, .08)); rr(c, x - 158, y + 48, 100, 96, 16); c.fill(); arrow(c, [(x - 82, y + 95), (x - 118, y + 95)], 14, (.1, .95, .4), 26)
M['l_green'] = lambda c: light_uk(c, 2)
M.update(l_redamber=lambda c: light_uk(c, 0, 1), l_amber=lambda c: light_uk(c, 1), l_amber_flash=lambda c: (light_uk(c, 1, blink=True), emoji("🚶", 420, 330, 90)), l_green_arrow=lambda c: light_uk(c, 0, arrow_=True), l_off=lambda c: light_uk(c, 0, off=True),
         u_redx=u_redx, u_smart50=u_smart50, u_studs_red=studs(RED, (212, -50)), u_studs_amber=studs((1, .65, 0), (428, W + 50)))
# ---- warning lights and the tyre
def v_abs(c): dash_panel(c); rgb(c, ORANGE); c.set_line_width(14); c.arc(320, 240, 95, 0, 7); c.stroke(); text(c, "ABS", 320, 240, 66, ORANGE)
def v_tyre(c): rgb(c, (.9, .93, .97)); c.paint(); rgb(c, (.1, .1, .11)); c.arc(300, 240, 170, 0, 7); c.fill(); rgb(c, (.75, .77, .8)); c.arc(300, 240, 105, 0, 7); c.fill(); rgb(c, (.4, .42, .45)); [ (c.arc(300 + 62*math.cos(i*P/2.5), 240 + 62*math.sin(i*P/2.5), 17, 0, 7), c.fill()) for i in range(5)]; emoji("🧭", 520, 330, 120)
def v_tread(c):
    rgb(c, (.9, .93, .97)); c.paint(); rgb(c, (.12, .12, .13)); rr(c, 90, 150, 460, 250, 26); c.fill(); rgb(c, (.9, .93, .97))
    for i in range(4): c.rectangle(150 + i*100, 150, 34, 110); c.fill()
    thick(c, [(167, 120), (167, 258)], 4, RED); text(c, "? mm", 235, 100, 44, RED)
VO = dict(v_abs=v_abs, v_tyre=v_tyre, v_tread=v_tread, v_oil=v_huile, v_battery=v_batterie, v_brake=v_frein, v_temp=v_temp)
B = dict(b_mirror='🪞', b_phone='📱', b_tired='😴', b_satnav='🗺️', b_radio='💬', b_glasses='👓', b_eyes='👀', b_music='🎧', b_eat='🍔', b_tailgate='🚗', b_horn='📯', b_flash='💡', b_angry='😠', b_horse='🏇', b_dazzle='🔦', b_middle='🛣️', b_thanks='👋', b_test='🎓',
    b_headrest='💺', b_belt='🔒', b_child='👶', b_airbag='🎈', b_lock='🔑', b_eco='🌱', b_ev='🔌', b_oilcan='🛢️', b_light='🔴', b_catalytic='🏭', b_steer='🛞', b_parknight='🅿️', b_ice='🧊', b_aqua='💦', b_flood='🌊', b_wind='🌬️', b_fog='🌫️', b_snow='❄️', b_heat='🌡️', b_abs='🛑', b_skid='↪️', b_lorrybig='🚛',
    b_drink='🍺', b_pills='💊', b_drugs='🚫', b_ill='🩺', b_hierarchy='⚖️', b_cane='🦯', b_elderly='🧓', b_motorbike='🏍️', b_wheelchair='♿', b_dogs='🦮', b_door='🚪', b_night_ped='🚶', b_scooter='🛴', b_lorry='🚚', b_bus='🚌', b_spray='🌧️', b_tractor='🚜', b_greenlight='🟢', b_caravan='🚙', b_moto_wind='🏍️', b_night='🌙',
    b_coast='⚙️', b_hill='⛰️', b_hump='🐢', b_rain='🌧️', b_skidcause='🧑', b_box='🚦', b_ford='🌊', b_cruise='⏱️', b_adas='🤖', b_learner='🔰', b_who='🚲', b_prepare='⛽', b_sos='🆘', b_30='🏘️', b_disabled='♿', b_police='👮', b_armup='✋', b_mot='🔧', b_insure='📋', b_sorn='🏠', b_v5='📄', b_newdriver='🪪', b_supervise='👥', b_tax='💷',
    b_999='🚨', b_cpr='❤️', b_aed='⚡', b_bleed='🩹', b_helmet='⛑️', b_burn='🔥', b_shock='🫂', b_stop='💥', b_tunnel='🚇', b_levelstuck='🚂', b_hazmat='☣️', b_fire='🔥', b_hazardlights='⚠️', b_load='📦', b_tyreload='🧳', b_dog='🐕', b_trailer='🔗', b_noseweight='⚖️', b_passengers='🙅',
    b_way='🎯', b_book='📅', b_card='🪪', b_clock='⏰', b_click='🖱️', b_car='🚘', b_star='⭐', b_brain='🧠')
def badge(c, key):
    fog, night, rain = key == 'b_fog', key in ('b_night', 'b_tired', 'b_night_ped', 'b_dazzle', 'b_parknight'), key in ('b_rain', 'b_spray', 'b_aqua', 'b_flood', 'b_ford')
    road_bg(c, night=night, fog=fog, rain=rain); rgb(c, WHITE, .94); c.arc(320, 215, 130, 0, 7); c.fill(); rgb(c, (.05, .2, .5)); c.set_line_width(9); c.arc(320, 215, 130, 0, 7); c.stroke(); emoji(B[key], 320, 215, 158)
F.SIGNS.clear(); F.LIGHTS.clear(); F.MARKS.clear()
F.MAPS.clear(); F.MAPS.update({k: v for k, v in M.items() if callable(v)}); F.VOY.clear(); F.VOY.update(VO)
for _k, _f in SG.items():
    def _mk(f): return lambda c: (road_bg(c), pole(c, 215, 185), f(c, 215, 185, 122))
    F.MAPS[_k] = _mk(_f)
F.BADGE.clear(); F.BADGE.update(B); F.badge_scene = badge
KEYS = sorted(list(F.MAPS) + list(VO) + list(B))
def pack(*a): return F.pack(*a)
