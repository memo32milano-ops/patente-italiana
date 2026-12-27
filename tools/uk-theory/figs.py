"""Draws every picture of the French code questions (signs, lights, markings, warning lights, situations)
into one pack: int count, then per entry: int keylen, key, int datalen, JPEG bytes (little-endian)."""
import math, io, struct, sys
import cairocffi as cairo
from PIL import Image, ImageFont, ImageDraw

W, H = 640, 480
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
SANS = 'DejaVu Sans'

RED = (0.84, 0.0, 0.11); BLUE = (0.0, 0.32, 0.65); WHITE = (1, 1, 1); BLACK = (0.05, 0.05, 0.05)
YELLOW = (1.0, 0.8, 0.0); GREY = (0.55, 0.55, 0.55); ORANGE = (1.0, 0.55, 0.0); GREEN = (0.1, 0.75, 0.3)

def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)

def rgb(c, col, a=1): c.set_source_rgba(col[0], col[1], col[2], a)

# ------------------------------------------------------------------ backgrounds
def road_bg(c, night=False, fog=False, rain=False):
    g = cairo.LinearGradient(0, 0, 0, 220)
    if night: g.add_color_stop_rgb(0, .02, .03, .08); g.add_color_stop_rgb(1, .08, .1, .18)
    else: g.add_color_stop_rgb(0, .45, .68, .92); g.add_color_stop_rgb(1, .80, .90, .98)
    c.set_source(g); c.rectangle(0, 0, W, 220); c.fill()
    rgb(c, (.12, .22, .1) if night else (.42, .62, .28)); c.rectangle(0, 210, W, H); c.fill()
    # trees on the horizon
    rgb(c, (.05, .12, .06) if night else (.25, .45, .2))
    for x in range(0, W, 46):
        c.arc(x + 20, 210, 22 + (x * 7) % 13, math.pi, 0); c.fill()
    rgb(c, (.16, .16, .18) if night else (.36, .36, .38))
    c.move_to(290, 212); c.line_to(350, 212); c.line_to(620, H); c.line_to(20, H); c.close_path(); c.fill()
    rgb(c, (.9, .9, .9) if not night else (.6, .6, .55))
    for i in range(7):
        t0 = (i / 7) ** 1.6; t1 = ((i + .45) / 7) ** 1.6
        y0, y1 = 212 + t0 * (H - 212), 212 + t1 * (H - 212)
        w0, w1 = 1 + t0 * 8, 1 + t1 * 8
        c.move_to(320 - w0, y0); c.line_to(320 + w0, y0); c.line_to(320 + w1, y1); c.line_to(320 - w1, y1); c.close_path(); c.fill()
    if fog:
        g = cairo.LinearGradient(0, 120, 0, H)
        g.add_color_stop_rgba(0, .85, .87, .9, .92); g.add_color_stop_rgba(1, .85, .87, .9, .55)
        c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    if rain:
        rgb(c, (.75, .8, .9), .55); c.set_line_width(2)
        for i in range(160):
            x = (i * 97) % W; y = (i * 53) % H
            c.move_to(x, y); c.line_to(x - 6, y + 22); c.stroke()

def pole(c, x, top, w=12):
    rgb(c, (.6, .62, .65)); c.rectangle(x - w / 2, top, w, H - top); c.fill()

def sign_scene(c, draw, r=118, x=430, y=180):
    road_bg(c)
    pole(c, x, y)
    draw(c, x, y, r)

# ------------------------------------------------------------------ sign shapes
def tri(c, x, y, r, down=False, fill=WHITE, border=RED):
    def path(rr):
        if not down:
            c.move_to(x, y - rr); c.line_to(x + rr * .866, y + rr * .5); c.line_to(x - rr * .866, y + rr * .5)
        else:
            c.move_to(x, y + rr); c.line_to(x + rr * .866, y - rr * .5); c.line_to(x - rr * .866, y - rr * .5)
        c.close_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    rgb(c, WHITE); path(r * 1.08); c.fill()
    rgb(c, border); path(r); c.fill()
    rgb(c, fill); path(r * .66); c.fill()

def disc(c, x, y, r, fill=WHITE, ring=RED, ringw=.2):
    rgb(c, WHITE); c.arc(x, y, r * 1.05, 0, 2 * math.pi); c.fill()
    if ring: rgb(c, ring); c.arc(x, y, r, 0, 2 * math.pi); c.fill(); rgb(c, fill); c.arc(x, y, r * (1 - ringw), 0, 2 * math.pi); c.fill()
    else: rgb(c, fill); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def text(c, s, x, y, size, col=BLACK, bold=True, font=SANS):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    xb, yb, w, h, _, _ = c.text_extents(s)
    rgb(c, col); c.move_to(x - xb - w / 2, y - yb - h / 2); c.show_text(s)

def thick(c, pts, w, col=BLACK, cap=cairo.LINE_CAP_BUTT):
    rgb(c, col); c.set_line_width(w); c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()

def arrow(c, pts, w, col, head=None):
    head = head or w * 2.2
    thick(c, pts, w, col)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    rgb(c, col)
    c.move_to(x1 + math.cos(a) * head * .9, y1 + math.sin(a) * head * .9)
    c.line_to(x1 + math.cos(a + 2.3) * head, y1 + math.sin(a + 2.3) * head)
    c.line_to(x1 + math.cos(a - 2.3) * head, y1 + math.sin(a - 2.3) * head)
    c.close_path(); c.fill()

# emoji silhouette (or color) pasted later with Pillow
PASTE = []
def emoji(ch, x, y, size, color=None):
    PASTE.append((ch, x, y, size, color))

def apply_emoji(img):
    for ch, x, y, size, color in PASTE:
        tile = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((80, 80), ch, font=EMOJI, embedded_color=True, anchor='mm')
        bbox = tile.getbbox()
        if bbox: tile = tile.crop(bbox)
        k = size / max(tile.size)
        tile = tile.resize((max(1, int(tile.width * k)), max(1, int(tile.height * k))), Image.LANCZOS)
        if color is not None:
            a = tile.split()[3]
            sol = Image.new('RGBA', tile.size, tuple(int(v * 255) for v in color) + (255,))
            sol.putalpha(a); tile = sol
        img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))
    PASTE.clear()

# ------------------------------------------------------------------ signs
def s_stop(c, x, y, r):
    def octa(rr):
        for i in range(8):
            a = math.pi / 8 + i * math.pi / 4
            (c.move_to if i == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
        c.close_path()
    rgb(c, WHITE); octa(r * 1.06); c.fill(); rgb(c, RED); octa(r); c.fill()
    text(c, "STOP", x, y, r * .55, WHITE)

def s_cedez(c, x, y, r): tri(c, x, y, r, down=True)

def diamond(c, x, y, r, slash=False):
    def d(rr): c.move_to(x, y - rr); c.line_to(x + rr, y); c.line_to(x, y + rr); c.line_to(x - rr, y); c.close_path()
    rgb(c, BLACK); d(r * 1.02); c.fill(); rgb(c, WHITE); d(r * .96); c.fill(); rgb(c, YELLOW); d(r * .66); c.fill()
    if slash: thick(c, [(x - r * .62, y + r * .42), (x + r * .62, y - r * .42)], r * .12, BLACK)

def s_prio_route(c, x, y, r): diamond(c, x, y, r)
def s_fin_prio(c, x, y, r): diamond(c, x, y, r, True)
def s_prio_droite(c, x, y, r):
    tri(c, x, y, r); w = r * .1
    thick(c, [(x - r * .25, y - r * .12), (x + r * .25, y + r * .32)], w); thick(c, [(x + r * .25, y - r * .12), (x - r * .25, y + r * .32)], w)
def s_prio_ponctuelle(c, x, y, r):
    tri(c, x, y, r); thick(c, [(x, y - r * .38), (x, y + r * .36)], r * .14); thick(c, [(x - r * .26, y + r * .06), (x + r * .26, y + r * .06)], r * .05)
def round_arrows(c, x, y, rr, col, w):
    for i in range(3):
        a0 = -math.pi / 2 + i * 2 * math.pi / 3 + .35
        a1 = a0 + 1.35
        rgb(c, col); c.set_line_width(w); c.arc_negative(x, y, rr, a1, a0); c.stroke()
        hx, hy = x + rr * math.cos(a0), y + rr * math.sin(a0)
        t = a0 - math.pi / 2
        c.move_to(hx + math.cos(t) * w * 1.9, hy + math.sin(t) * w * 1.9)
        c.line_to(hx + math.cos(t + math.pi / 2) * w * 1.5, hy + math.sin(t + math.pi / 2) * w * 1.5)
        c.line_to(hx + math.cos(t - math.pi / 2) * w * 1.5, hy + math.sin(t - math.pi / 2) * w * 1.5)
        c.close_path(); c.fill()
def s_giratoire_danger(c, x, y, r): tri(c, x, y, r); round_arrows(c, x, y + r * .1, r * .22, BLACK, r * .06)
def s_sens_interdit(c, x, y, r): disc(c, x, y, r, RED, None); rgb(c, WHITE); c.rectangle(x - r * .7, y - r * .16, r * 1.4, r * .32); c.fill()
def s_circ_interdite(c, x, y, r): disc(c, x, y, r)
def s_depass_interdit(c, x, y, r):
    disc(c, x, y, r); emoji("🚘", x - r * .3, y, r * .62, RED); emoji("🚘", x + r * .3, y, r * .62, BLACK)
def s_fin_depass(c, x, y, r):
    disc(c, x, y, r, WHITE, (.5, .5, .5), .06); emoji("🚘", x - r * .3, y, r * .6, (.55, .55, .55)); emoji("🚘", x + r * .3, y, r * .6, (.25, .25, .25))
    PASTE.append(None)  # draw the band above the cars
def s_stat_interdit(c, x, y, r):
    disc(c, x, y, r, BLUE); thick(c, [(x - r * .58, y - r * .58), (x + r * .58, y + r * .58)], r * .17, RED)
def s_arret_stat_interdit(c, x, y, r):
    s_stat_interdit(c, x, y, r); thick(c, [(x + r * .58, y - r * .58), (x - r * .58, y + r * .58)], r * .17, RED)
def speed(n):
    def f(c, x, y, r): disc(c, x, y, r); text(c, str(n), x, y, r * (.85 if n < 100 else .66))
    return f
def s_fin_v70(c, x, y, r):
    disc(c, x, y, r, WHITE, (.6, .6, .6), .04); text(c, "70", x, y, r * .85, (.15, .15, .15))
    thick(c, [(x - r * .72, y + r * .72), (x + r * .72, y - r * .72)], r * .2, (.55, .55, .55))
def s_fin_interdictions(c, x, y, r):
    disc(c, x, y, r, WHITE, (.3, .3, .3), .04)
    for k in (-1, 0, 1): thick(c, [(x - r * .7 + k * r * .1, y + r * .7 + k * r * .1), (x + r * .7 + k * r * .1, y - r * .7 + k * r * .1)], r * .04, BLACK)
def blue_disc_arrow(pts):
    def f(c, x, y, r):
        disc(c, x, y, r, BLUE, None)
        arrow(c, [(x + px * r, y + py * r) for px, py in pts], r * .16, WHITE, r * .3)
    return f
s_obl_droite = blue_disc_arrow([(-.15, .6), (-.15, -.05), (.35, -.05)])
s_contournement = blue_disc_arrow([(-.4, -.4), (.25, .25)])
def s_obl_giratoire(c, x, y, r): disc(c, x, y, r, BLUE, None); round_arrows(c, x, y, r * .45, WHITE, r * .12)
def s_piste_cyclable(c, x, y, r): disc(c, x, y, r, BLUE, None); emoji("🚲", x, y, r * 1.2, WHITE)
def blue_rect(c, x, y, w, h): rgb(c, WHITE); c.rectangle(x - w / 2 - 5, y - h / 2 - 5, w + 10, h + 10); c.fill(); rgb(c, BLUE); c.rectangle(x - w / 2, y - h / 2, w, h); c.fill()
def s_sens_unique(c, x, y, r): blue_rect(c, x, y, r * 1.6, r * 1.6); arrow(c, [(x, y + r * .6), (x, y - r * .3)], r * .2, WHITE, r * .38)
def s_impasse(c, x, y, r):
    blue_rect(c, x, y, r * 1.6, r * 1.6); rgb(c, WHITE); c.rectangle(x - r * .14, y - r * .3, r * .28, r * .95); c.fill()
    rgb(c, RED); c.rectangle(x - r * .5, y - r * .58, r * 1.0, r * .28); c.fill()
def s_parking(c, x, y, r): blue_rect(c, x, y, r * 1.6, r * 1.6); text(c, "P", x, y, r * 1.2, WHITE)
def s_autoroute(c, x, y, r):
    blue_rect(c, x, y, r * 1.7, r * 1.7)
    rgb(c, WHITE); c.move_to(x - r * .14, y - r * .25); c.line_to(x - r * .55, y + r * .78); c.line_to(x - r * .2, y + r * .78); c.line_to(x - r * .04, y - r * .25); c.close_path(); c.fill()
    c.move_to(x + r * .14, y - r * .25); c.line_to(x + r * .55, y + r * .78); c.line_to(x + r * .2, y + r * .78); c.line_to(x + r * .04, y - r * .25); c.close_path(); c.fill()
    c.rectangle(x - r * .7, y - r * .5, r * 1.4, r * .2); c.fill()
def s_fin_autoroute(c, x, y, r): s_autoroute(c, x, y, r); thick(c, [(x - r * .8, y + r * .8), (x + r * .8, y - r * .8)], r * .16, RED)
def town(c, x, y, r, out=False):
    rgb(c, WHITE); c.rectangle(x - r * 1.25, y - r * .55, r * 2.5, r * 1.1); c.fill()
    rgb(c, RED); c.set_line_width(r * .09); c.rectangle(x - r * 1.18, y - r * .48, r * 2.36, r * .96); c.stroke()
    text(c, "VILLENEUVE", x, y, r * .34)
    if out: thick(c, [(x - r * 1.15, y + r * .45), (x + r * 1.15, y - r * .45)], r * .1, RED)
def s_agglo_entree(c, x, y, r): town(c, x, y, r)
def s_agglo_sortie(c, x, y, r): town(c, x, y, r, True)
def s_zone30(c, x, y, r):
    rgb(c, WHITE); c.rectangle(x - r * .9, y - r * 1.2, r * 1.8, r * 2.3); c.fill()
    rgb(c, BLACK); c.set_line_width(4); c.rectangle(x - r * .82, y - r * 1.12, r * 1.64, r * 2.14); c.stroke()
    text(c, "ZONE", x, y - r * .82, r * .36); speed(30)(c, x, y + r * .25, r * .62)
def s_zone_rencontre(c, x, y, r):
    rgb(c, WHITE); c.rectangle(x - r * 1.0, y - r * 1.2, r * 2.0, r * 2.3); c.fill()
    rgb(c, BLUE); c.set_line_width(5); c.rectangle(x - r * .92, y - r * 1.12, r * 1.84, r * 2.14); c.stroke()
    text(c, "ZONE DE", x, y - r * .88, r * .25); text(c, "RENCONTRE", x, y - r * .6, r * .25)
    speed(20)(c, x - r * .45, y + r * .3, r * .38); emoji("🚶", x + r * .42, y + r * .3, r * .7, BLACK)
def danger(symbol):
    def f(c, x, y, r): tri(c, x, y, r); symbol(c, x, y + r * .1, r)
    return f
s_virage_droite = danger(lambda c, x, y, r: thick(c, [(x - r * .1, y + r * .32), (x - r * .1, y - r * .02), (x + r * .02, y - r * .2), (x + r * .2, y - r * .3)], r * .11))
s_virages = danger(lambda c, x, y, r: thick(c, [(x + r * .05, y + r * .34), (x + r * .12, y + r * .14), (x - r * .1, y - r * .04), (x - r * .1, y - r * .16), (x + r * .02, y - r * .34)], r * .09))
def _retreci(c, x, y, r):
    thick(c, [(x - r * .28, y + r * .32), (x - r * .28, y + r * .1), (x - r * .1, y - r * .1), (x - r * .1, y - r * .3)], r * .07)
    thick(c, [(x + r * .28, y + r * .32), (x + r * .28, y + r * .1), (x + r * .1, y - r * .1), (x + r * .1, y - r * .3)], r * .07)
s_retreci = danger(_retreci)
def _glissant(c, x, y, r):
    emoji("🚘", x, y - r * .08, r * .38, BLACK)
    for k in (-1, 1): thick(c, [(x + k * r * .08, y + r * .12), (x + k * r * .18, y + r * .2), (x + k * r * .06, y + r * .28), (x + k * r * .16, y + r * .36)], r * .035)
s_glissant = danger(_glissant)
def _bump(c, x, y, r):
    rgb(c, BLACK); c.move_to(x - r * .4, y + r * .3); c.curve_to(x - r * .15, y + r * .3, x - r * .15, y - r * .05, x, y - r * .05)
    c.curve_to(x + r * .15, y - r * .05, x + r * .15, y + r * .3, x + r * .4, y + r * .3); c.close_path(); c.fill()
s_ralentisseur = danger(_bump)
def _descente(c, x, y, r):
    rgb(c, BLACK); c.move_to(x - r * .38, y - r * .1); c.line_to(x + r * .38, y + r * .3); c.line_to(x - r * .38, y + r * .3); c.close_path(); c.fill()
    text(c, "10%", x + r * .12, y - r * .14, r * .2)
s_descente = danger(_descente)
def _double(c, x, y, r):
    arrow(c, [(x - r * .14, y + r * .32), (x - r * .14, y - r * .12)], r * .07, BLACK, r * .14)
    arrow(c, [(x + r * .14, y - r * .3), (x + r * .14, y + r * .14)], r * .07, BLACK, r * .14)
s_double_sens = danger(_double)
def _feux(c, x, y, r):
    rgb(c, BLACK); c.rectangle(x - r * .12, y - r * .36, r * .24, r * .68); c.fill()
    for i, col in enumerate((RED, ORANGE, GREEN)): rgb(c, col); c.arc(x, y - r * .24 + i * r * .22, r * .08, 0, 7); c.fill()
s_feux = danger(_feux)
s_danger = danger(lambda c, x, y, r: (thick(c, [(x, y - r * .32), (x, y + r * .1)], r * .12), rgb(c, BLACK), c.arc(x, y + r * .26, r * .07, 0, 7), c.fill()))
def _pietons(c, x, y, r):
    for i in range(4): rgb(c, BLACK); c.rectangle(x - r * .4 + i * r * .22, y + r * .26, r * .14, r * .08); c.fill()
    emoji("🚶", x, y - r * .03, r * .5, BLACK)
s_pietons = danger(_pietons)
s_enfants = danger(lambda c, x, y, r: (emoji("🏃", x - r * .13, y + r * .04, r * .44, BLACK), emoji("🚶", x + r * .17, y + r * .1, r * .32, BLACK)))
def _pn(c, x, y, r):
    rgb(c, BLACK)
    for i in range(5): c.rectangle(x - r * .4 + i * r * .19, y - r * .2, r * .07, r * .5); c.fill()
    c.rectangle(x - r * .44, y - r * .14, r * .88, r * .07); c.fill(); c.rectangle(x - r * .44, y + r * .1, r * .88, r * .07); c.fill()
s_pn_barrieres = danger(_pn)
def s_travaux(c, x, y, r):
    tri(c, x, y, r, fill=YELLOW); y += r * .1
    thick(c, [(x, y - r * .32), (x, y + r * .1)], r * .12); rgb(c, BLACK); c.arc(x, y + r * .26, r * .07, 0, 7); c.fill()
def s_neige(c, x, y, r):
    disc(c, x, y, r, BLUE, None); rgb(c, WHITE); c.set_line_width(r * .14); c.arc(x, y, r * .45, 0, 7); c.stroke()
    for i in range(8):
        a = i * math.pi / 4; thick(c, [(x + math.cos(a) * r * .3, y + math.sin(a) * r * .3), (x + math.cos(a) * r * .62, y + math.sin(a) * r * .62)], r * .05, WHITE)
def s_animal(c, x, y, r): tri(c, x, y, r); emoji("🦌", x, y + r * .12, r * .55, BLACK)

# ------------------------------------------------------------------ lights
def light_scene(c, lit, blink=False, pair=False):
    road_bg(c)
    x, y = 430, 150
    pole(c, x, y)
    if pair:
        rgb(c, BLACK); c.rectangle(x - 110, y - 40, 220, 80); c.fill()
        for dx in (-55, 55):
            rgb(c, RED); c.arc(x + dx, y, 30, 0, 7); c.fill(); rays(c, x + dx, y, 34, RED)
        rgb(c, WHITE); c.rectangle(x - 6, y + 40, 12, 70); c.fill()
        return
    rgb(c, (.12, .12, .12)); rr(c, x - 52, y - 150, 104, 300, 18); c.fill()
    cols = [RED, ORANGE, GREEN]
    for i, col in enumerate(cols):
        on = (lit == i)
        rgb(c, col if on else (.25, .25, .25)); c.arc(x, y - 95 + i * 95, 36, 0, 7); c.fill()
        if on and blink: rays(c, x, y - 95 + i * 95, 42, col)

def rays(c, x, y, r0, col):
    for i in range(12):
        a = i * math.pi / 6; thick(c, [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * (r0 + 18), y + math.sin(a) * (r0 + 18))], 4, col)

def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()

# ------------------------------------------------------------------ top-down maps
def grass(c): rgb(c, (.42, .62, .28)); c.rectangle(0, 0, W, H); c.fill()
def hroad(c, y, w=150): rgb(c, (.33, .33, .36)); c.rectangle(0, y - w / 2, W, w); c.fill()
def vroad(c, x, w=150): rgb(c, (.33, .33, .36)); c.rectangle(x - w / 2, 0, w, H); c.fill()
def dash_h(c, y, x0=0, x1=W, col=WHITE, cont=False, w=5):
    rgb(c, col); x = x0
    while x < x1:
        c.rectangle(x, y - w / 2, (x1 - x0) if cont else 30, w); c.fill(); x += (x1 - x0) if cont else 50
def dash_v(c, x, y0=0, y1=H, col=WHITE, cont=False, w=5):
    rgb(c, col); y = y0
    while y < y1:
        c.rectangle(x - w / 2, y, w, (y1 - y0) if cont else 30); c.fill(); y += (y1 - y0) if cont else 50
def car(c, x, y, ang, col, L=78, Wd=40):
    c.save(); c.translate(x, y); c.rotate(ang)
    rgb(c, (0, 0, 0), .25); rr(c, -L / 2 + 3, -Wd / 2 + 3, L, Wd, 9); c.fill()
    rgb(c, col); rr(c, -L / 2, -Wd / 2, L, Wd, 9); c.fill()
    rgb(c, (.15, .2, .3)); rr(c, L * .08, -Wd / 2 + 5, L * .2, Wd - 10, 4); c.fill(); rr(c, -L * .38, -Wd / 2 + 6, L * .14, Wd - 12, 3); c.fill()
    c.restore()
def mark_arrow(c, pts, col=(1, .85, .1)): arrow(c, pts, 6, col, 16)

def d_prio_droite(c):
    grass(c); hroad(c, 240); vroad(c, 320); dash_h(c, 240, 0, 240); dash_h(c, 240, 400, W); dash_v(c, 320, 0, 160); dash_v(c, 320, 320, H)
    car(c, 285, 420, -math.pi / 2, (.15, .35, .85)); car(c, 560, 205, math.pi, (.85, .1, .1))
    mark_arrow(c, [(285, 370), (285, 300)]); mark_arrow(c, [(505, 205), (430, 205)])
def d_giratoire(c):
    grass(c); vroad(c, 320, 130); hroad(c, 240, 130)
    rgb(c, (.33, .33, .36)); c.arc(320, 240, 170, 0, 7); c.fill(); rgb(c, (.42, .62, .28)); c.arc(320, 240, 85, 0, 7); c.fill()
    rgb(c, WHITE); c.set_line_width(4); c.set_dash([18, 14]); c.arc(320, 240, 170, 1.75, 1.95); c.stroke(); c.set_dash([])
    car(c, 290, 440, -math.pi / 2, (.15, .35, .85)); car(c, 420, 340, math.pi * .8, (.85, .1, .1))
    mark_arrow(c, [(470, 280), (420, 360)])
def d_depassement(c):
    grass(c); hroad(c, 240, 170); dash_h(c, 240)
    car(c, 360, 280, 0, (.85, .6, .1), 120, 46); car(c, 200, 280, 0, (.15, .35, .85))
    mark_arrow(c, [(240, 260), (300, 200), (460, 200), (520, 260)])
def d_cycliste(c):
    grass(c); hroad(c, 240, 170); dash_h(c, 240)
    car(c, 210, 260, 0, (.15, .35, .85)); emoji("🚴", 380, 300, 70)
    rgb(c, (1, .9, .1)); c.set_line_width(3); c.move_to(380, 268); c.line_to(380, 286); c.stroke()
    text(c, "1,50 m", 470, 240, 26, (1, .95, .2))
    thick(c, [(370, 262), (370, 292)], 3, (1, .9, .1))
def d_tourner_gauche(c):
    grass(c); hroad(c, 240); vroad(c, 320); dash_h(c, 240, 0, 240); dash_h(c, 240, 400, W); dash_v(c, 320, 0, 160); dash_v(c, 320, 320, H)
    car(c, 355, 420, -math.pi / 2, (.15, .35, .85)); car(c, 285, 60, math.pi / 2, (.85, .1, .1))
    mark_arrow(c, [(355, 370), (355, 290), (300, 215), (200, 215)]); mark_arrow(c, [(285, 110), (285, 300)], (1, .4, .4))
def d_distance(c):
    grass(c); hroad(c, 240, 170); dash_h(c, 240)
    car(c, 480, 280, 0, (.85, .1, .1)); car(c, 180, 280, 0, (.15, .35, .85))
    thick(c, [(225, 330), (435, 330)], 4, (1, .9, .1)); text(c, "2 s", 330, 355, 30, (1, .95, .2))
def d_angle_mort(c):
    grass(c); hroad(c, 240, 220); dash_h(c, 240)
    car(c, 300, 290, 0, (.15, .35, .85)); car(c, 230, 190, 0, (.85, .1, .1))
    rgb(c, (1, .2, .2), .25); c.move_to(290, 270); c.line_to(140, 150); c.line_to(250, 150); c.close_path(); c.fill()
def d_autoroute_insertion(c):
    grass(c); hroad(c, 200, 190); dash_h(c, 200)
    rgb(c, (.33, .33, .36)); c.move_to(0, 330); c.line_to(420, 300); c.line_to(560, 295); c.line_to(560, 330); c.line_to(0, 400); c.close_path(); c.fill()
    dash_h(c, 296, 120, 560, WHITE, False, 4)
    car(c, 360, 250, 0, (.85, .1, .1)); car(c, 200, 335, -0.05, (.15, .35, .85))
    mark_arrow(c, [(250, 330), (420, 310), (500, 270)])
def d_autoroute_voies(c):
    grass(c); hroad(c, 240, 300); dash_h(c, 190); dash_h(c, 290)
    rgb(c, WHITE); c.rectangle(0, 93, W, 5); c.fill(); c.rectangle(0, 383, W, 5); c.fill()
    car(c, 320, 340, 0, (.15, .35, .85)); car(c, 150, 240, 0, (.85, .6, .1))
def d_triangle(c):
    road_bg(c); car_rear(c, 300, 300, 1.0)
    tri(c, 480, 420, 40, fill=WHITE)
    text(c, "≥ 30 m", 470, 350, 26, WHITE)
def car_rear(c, x, y, k):
    rgb(c, (.2, .3, .7)); rr(c, x - 110 * k, y - 60 * k, 220 * k, 110 * k, 22 * k); c.fill()
    rgb(c, (.15, .18, .25)); rr(c, x - 80 * k, y - 105 * k, 160 * k, 60 * k, 18 * k); c.fill()
    rgb(c, (1, .55, 0)); c.rectangle(x - 105 * k, y - 35 * k, 28 * k, 18 * k); c.fill(); c.rectangle(x + 77 * k, y - 35 * k, 28 * k, 18 * k); c.fill()
    rgb(c, (.1, .1, .1)); c.rectangle(x - 95 * k, y + 50 * k, 40 * k, 25 * k); c.fill(); c.rectangle(x + 55 * k, y + 50 * k, 40 * k, 25 * k); c.fill()
def d_chaussee_cvcb(c):
    grass(c); hroad(c, 240, 230); dash_h(c, 160); dash_h(c, 320)
    car(c, 320, 240, 0, (.15, .35, .85)); emoji("🚴", 160, 360, 60); emoji("🚴", 470, 125, 60)
def d_sas_velo(c):
    grass(c); vroad(c, 320, 260); rgb(c, WHITE); c.rectangle(190, 300, 260, 6); c.fill(); c.rectangle(190, 200, 260, 6); c.fill()
    emoji("🚲", 390, 250, 60, WHITE); car(c, 260, 380, -math.pi / 2, (.15, .35, .85))
    rgb(c, RED); c.arc(530, 140, 26, 0, 7); c.fill()
def d_pieton(c):
    grass(c); hroad(c, 240, 190)
    rgb(c, WHITE)
    for i in range(6): c.rectangle(280 + i * 0, 150 + i * 32, 90, 18); c.fill()
    emoji("🚶", 325, 200, 70); car(c, 140, 285, 0, (.15, .35, .85))
def d_stationnement(c):
    grass(c); hroad(c, 240, 190); rgb(c, (.75, .75, .72)); c.rectangle(0, 330, W, 70); c.fill()
    rgb(c, WHITE)
    for i in range(6): c.rectangle(380, 150 + i * 30, 90, 16); c.fill()
    car(c, 425, 300, 0, (.85, .1, .1)); emoji("🚫", 520, 210, 70)
def d_position_droite(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240)
    car(c, 320, 285, 0, (.15, .35, .85)); mark_arrow(c, [(380, 285), (560, 285)])
def d_croisement_etroit(c):
    road_bg(c); emoji("⛰️", 140, 120, 160); emoji("🚗", 250, 330, 120); emoji("🚙", 430, 280, 100)
def d_double_sens_cyclable(c):
    grass(c); vroad(c, 320, 180)
    arrow(c, [(290, 420), (290, 300)], 10, WHITE, 26); emoji("🚲", 370, 160, 60, WHITE); arrow(c, [(370, 220), (370, 300)], 8, WHITE, 20)
    s_sens_unique(c, 560, 120, 50)

MAPS = {k: v for k, v in globals().items() if k.startswith('d_') and callable(v)}

# ------------------------------------------------------------------ road markings (top-down)
def mk(kind):
    def f(c):
        grass(c); hroad(c, 240, 220)
        if kind == 'continue': dash_h(c, 240, cont=True)
        elif kind == 'discontinue': dash_h(c, 240)
        elif kind == 'mixte': dash_h(c, 234, cont=True, w=5); dash_h(c, 250, w=5); car(c, 200, 300, 0, (.15, .35, .85))
        elif kind == 'rabattement':
            dash_h(c, 240, 0, 380); dash_h(c, 240, 400, W, WHITE, True)
            for x in (120, 260): mark_arrow(c, [(x, 190), (x + 70, 205), (x + 110, 225)], WHITE)
        elif kind == 'stop':
            rgb(c, (.33, .33, .36)); c.rectangle(250, 0, 140, H); c.fill(); rgb(c, WHITE); c.rectangle(250, 330, 140, 12); c.fill(); text(c, "STOP", 320, 395, 40, WHITE)
        elif kind == 'jaune_continue':
            rgb(c, (.75, .75, .72)); c.rectangle(0, 350, W, 60); c.fill(); rgb(c, YELLOW); c.rectangle(0, 342, W, 8); c.fill()
        elif kind == 'zigzag':
            rgb(c, (.75, .75, .72)); c.rectangle(0, 350, W, 60); c.fill()
            thick(c, [(60 + i * 40, 340 if i % 2 else 300) for i in range(14)], 6, YELLOW)
        if kind in ('continue', 'discontinue', 'rabattement'): car(c, 200, 290, 0, (.15, .35, .85))
    return f

# ------------------------------------------------------------------ warning lights
def dash_panel(c):
    g = cairo.RadialGradient(320, 240, 40, 320, 240, 400); g.add_color_stop_rgb(0, .14, .15, .18); g.add_color_stop_rgb(1, .02, .02, .03)
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
def v_huile(c):
    dash_panel(c); rgb(c, RED)
    c.move_to(170, 300); c.line_to(400, 300); c.line_to(470, 220); c.line_to(400, 240); c.line_to(360, 200); c.line_to(240, 200); c.line_to(240, 250); c.line_to(170, 250); c.close_path(); c.fill()
    c.arc(500, 280, 12, 0, 7); c.fill()
def v_temp(c):
    dash_panel(c); rgb(c, RED); c.rectangle(305, 130, 30, 150); c.fill(); c.arc(320, 300, 36, 0, 7); c.fill()
    for i in range(3): c.rectangle(345, 150 + i * 40, 40, 10); c.fill()
    for k in (0, 1): thick(c, [(200 + k * 0, 360 + k * 26), (240, 350 + k * 26), (280, 370 + k * 26), (320, 350 + k * 26), (360, 370 + k * 26), (400, 350 + k * 26), (440, 370 + k * 26)], 7, RED)
def v_batterie(c):
    dash_panel(c); rgb(c, RED); c.set_line_width(14); c.rectangle(200, 180, 240, 150); c.stroke()
    c.rectangle(230, 150, 40, 30); c.fill(); c.rectangle(370, 150, 40, 30); c.fill()
    thick(c, [(240, 250), (290, 250)], 12, RED); thick(c, [(350, 250), (400, 250)], 12, RED); thick(c, [(375, 225), (375, 275)], 12, RED)
def v_frein(c):
    dash_panel(c); rgb(c, RED); c.set_line_width(14); c.arc(320, 240, 90, 0, 7); c.stroke()
    c.arc(320, 240, 130, 2.3, 3.98); c.stroke(); c.arc(320, 240, 130, -0.84, 0.84); c.stroke()
    thick(c, [(320, 185), (320, 255)], 18, RED); c.arc(320, 290, 11, 0, 7); c.fill()
def v_route(c):
    dash_panel(c); col = (.2, .45, 1)
    rgb(c, col); c.move_to(330, 150); c.curve_to(470, 150, 470, 330, 330, 330); c.close_path(); c.fill()
    for i in range(5): thick(c, [(170, 170 + i * 37), (290, 170 + i * 37)], 14, col)
def v_brouillard_ar(c):
    dash_panel(c); col = ORANGE
    rgb(c, col); c.move_to(310, 150); c.curve_to(170, 150, 170, 330, 310, 330); c.close_path(); c.fill()
    for i in range(3): thick(c, [(350, 190 + i * 50), (470, 190 + i * 50)], 14, col)
    thick(c, [(400, 150), (390, 240), (410, 330)], 8, col)
def v_couleurs(c):
    dash_panel(c)
    for i, col in enumerate((RED, ORANGE, GREEN, (.2, .45, 1))): rgb(c, col); c.arc(140 + i * 120, 240, 44, 0, 7); c.fill()

# ------------------------------------------------------------------ situations with a pictogram (road + round badge)
BADGE = {
 'd_alcool': '🍷', 'd_drogue': '🚬', 'd_medicament': None, 'd_medicament3': None, 'd_telephone': '📱', 'd_ecouteurs': '🎧', 'd_fatigue': '😴',
 'd_vision': '👓', 'd_gps': '🗺️', 'd_emotion': '😠', 'd_vitesse': '📸', 'd_pieton_choc': '🚶', 'd_vitesse_adaptee': '🌦️', 'd_regard': '👀',
 'd_nuit': None, 'd_ceinture': '🔒', 'd_repas': '🥗', 'd_somnolence_medic': '💊', 'd_permis_points': '🪪', 'd_pluie': None, 'd_brouillard': None,
 'd_virage': '↪️', 'd_aquaplaning': '💦', 'd_verglas': '🧊', 'd_tunnel': '🚇', 'd_autoroute_panne': '🦺', 'd_autoroute_sortie': '🛣️',
 'd_montagne': '⛰️', 'd_neige': None, 'd_vent': '🌬️', 'd_chantier_route': '🚧', 'd_nuit_animal': None, 'd_pieton_age': '🧓', 'd_bus_scolaire': '🚌',
 'd_cycliste_portiere': '🚪', 'd_trottinette': '🛴', 'd_moto': '🏍️', 'd_camion': '🚛', 'd_tram': '🚋', 'd_cavalier': '🏇', 'd_agricole': '🚜',
 'd_handicap': '♿', 'd_pieton_canne': '🦯', 'd_documents': '📄', 'd_assurance': '📋', 'd_constat': '✍️', 'd_controle_technique': '🔧',
 'd_carte_grise': '🏠', 'd_permis_etranger': '🌍', 'd_delit_fuite': '🚨', 'd_fourriere': '🚚', 'd_age_permis': '🎂', 'd_code_valide': '✅',
 'd_secours': '🚑', 'd_pls': '🛌', 'd_massage': '❤️', 'd_installation': '💺', 'd_quitter': '🔑', 'd_demarrer': '🔄', 'd_pneus': '🛞',
 'd_abs': '🛑', 'd_adas': '🤖', 'd_limiteur': '⏱️', 'd_electrique': '🔌', 'd_equipement': '🦺', 'd_feux_stop': '💡', 'd_essuie_glace': '🌧️',
 'd_enfant': '👶', 'd_chargement': '🧳', 'd_airbag': '🎈', 'd_securite_portes': '🚸', 'd_eco': '🌱', 'd_critair': '🏭', 'd_covoiturage': '👥',
 'd_agent': '👮', 'd_vehicule_prioritaire': '🚒', 'd_bus_arret': '🚌', 'd_klaxon': '📯', 'd_distance_autoroute': None,
}

def badge_scene(c, key):
    night = key in ('d_nuit', 'd_nuit_animal', 'd_fatigue')
    road_bg(c, night=night, fog=key == 'd_brouillard', rain=key in ('d_pluie', 'd_aquaplaning', 'd_essuie_glace'))
    if key == 'd_nuit':
        rgb(c, (1, 1, .8), .35); c.move_to(300, 215); c.line_to(80, H); c.line_to(560, H); c.line_to(340, 215); c.close_path(); c.fill()
        for dx in (-30, 30): rgb(c, (1, 1, .85)); c.arc(320 + dx, 230, 8, 0, 7); c.fill()
        return
    if key == 'd_nuit_animal': pole(c, 470, 180); s_animal(c, 470, 180, 100); return
    if key == 'd_neige': pole(c, 470, 180); s_neige(c, 470, 180, 100); return
    if key == 'd_distance_autoroute':
        rgb(c, WHITE)
        for i in range(4):
            yy = 260 + i * 55; ww = 30 + i * 14
            thick(c, [(320 - ww, yy + 18), (320, yy), (320 + ww, yy + 18)], 6 + i * 2, WHITE)
        return
    if key in ('d_medicament', 'd_medicament3'):
        rgb(c, (1, 1, 1)); rr(c, 170, 130, 300, 260, 20); c.fill()
        col = ORANGE if key == 'd_medicament' else RED
        tri(c, 320, 270, 100, fill=WHITE, border=col); emoji("🚘", 320, 280, 70, BLACK)
        text(c, "Niveau " + ("2" if key == 'd_medicament' else "3"), 320, 165, 26, col)
        return
    ch = BADGE.get(key)
    if ch:
        rgb(c, (1, 1, 1), .92); c.arc(450, 170, 105, 0, 7); c.fill()
        rgb(c, (.1, .25, .55)); c.set_line_width(8); c.arc(450, 170, 105, 0, 7); c.stroke()
        emoji(ch, 450, 170, 130)

SIGNS = {
 's_stop': s_stop, 's_cedez': s_cedez, 's_prio_route': s_prio_route, 's_fin_prio': s_fin_prio, 's_prio_droite': s_prio_droite,
 's_prio_ponctuelle': s_prio_ponctuelle, 's_giratoire_danger': s_giratoire_danger, 's_sens_interdit': s_sens_interdit,
 's_circ_interdite': s_circ_interdite, 's_depass_interdit': s_depass_interdit, 's_fin_depass': s_fin_depass, 's_stat_interdit': s_stat_interdit,
 's_arret_stat_interdit': s_arret_stat_interdit, 's_v50': speed(50), 's_v110': speed(110), 's_fin_v70': s_fin_v70,
 's_fin_interdictions': s_fin_interdictions, 's_obl_droite': s_obl_droite, 's_contournement': s_contournement, 's_obl_giratoire': s_obl_giratoire,
 's_piste_cyclable': s_piste_cyclable, 's_sens_unique': s_sens_unique, 's_impasse': s_impasse, 's_parking': s_parking, 's_autoroute': s_autoroute,
 's_fin_autoroute': s_fin_autoroute, 's_agglo_entree': s_agglo_entree, 's_agglo_sortie': s_agglo_sortie, 's_zone30': s_zone30,
 's_zone_rencontre': s_zone_rencontre, 's_virage_droite': s_virage_droite, 's_virages': s_virages, 's_retreci': s_retreci, 's_glissant': s_glissant,
 's_ralentisseur': s_ralentisseur, 's_descente': s_descente, 's_double_sens': s_double_sens, 's_feux': s_feux, 's_danger': s_danger,
 's_pietons': s_pietons, 's_enfants': s_enfants, 's_pn_barrieres': s_pn_barrieres, 's_travaux': s_travaux,
}
LIGHTS = {'f_rouge': (0, False), 'f_orange': (1, False), 'f_vert': (2, False), 'f_orange_cli': (1, True)}
MARKS = {'m_ligne_continue': 'continue', 'm_ligne_discontinue': 'discontinue', 'm_ligne_mixte': 'mixte', 'm_rabattement': 'rabattement',
         'm_stop_ligne': 'stop', 'm_jaune_continue': 'jaune_continue', 'm_zigzag_jaune': 'zigzag'}
VOY = {'v_huile': v_huile, 'v_temp': v_temp, 'v_batterie': v_batterie, 'v_frein': v_frein, 'v_route': v_route, 'v_brouillard_ar': v_brouillard_ar, 'v_couleurs': v_couleurs}

def render(key):
    s, c = surface()
    band_after = False
    if key in SIGNS:
        r = 118
        if key in ('s_agglo_entree', 's_agglo_sortie'): r = 100
        sign_scene(c, SIGNS[key], r)
        if key == 's_fin_depass': band_after = True
    elif key in LIGHTS: light_scene(c, *LIGHTS[key])
    elif key == 'f_pn_rouge_cli': light_scene(c, 0, True, True)
    elif key in MARKS: mk(MARKS[key])(c)
    elif key in VOY: VOY[key](c)
    elif key in MAPS: MAPS[key](c)
    elif key in BADGE: badge_scene(c, key)
    else: raise KeyError(key)
    buf = io.BytesIO(); s.write_to_png(buf); buf.seek(0)
    img = Image.open(buf).convert('RGBA')
    paste = [p for p in PASTE if p is not None]; PASTE.clear(); PASTE.extend(paste)
    apply_emoji(img)
    if band_after:
        d = ImageDraw.Draw(img); x, y, r = 430, 180, 118
        d.line([(x - r * .72, y + r * .72), (x + r * .72, y - r * .72)], fill=(140, 140, 140, 255), width=int(r * .18))
    out = io.BytesIO(); img.convert('RGB').save(out, 'JPEG', quality=82)
    return out.getvalue()

def pack(keys, path, preview_dir=None):
    entries = []
    for k in keys:
        data = render(k); entries.append((k, data))
        if preview_dir: open(f"{preview_dir}/{k}.jpg", 'wb').write(data)
    with open(path, 'wb') as f:
        f.write(struct.pack('<i', len(entries)))
        for k, d in entries:
            kb = k.encode('ascii'); f.write(struct.pack('<i', len(kb))); f.write(kb); f.write(struct.pack('<i', len(d))); f.write(d)
    return sum(len(d) for _, d in entries)
