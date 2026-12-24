"""German signs and situations, on top of the shared drawing kit in figs.py."""
import math
import figs as F
from figs import *
P = math.pi
BL = (.15, .35, .85); RD = (.85, .1, .1); YL = (.85, .6, .1)
OY = (1.0, .82, .0)

def plate(c, x, y, w, h, fill=WHITE, edge=BLACK, lw=4):
    rgb(c, WHITE); rr(c, x - w/2 - 4, y - h/2 - 4, w + 8, h + 8, 10); c.fill()
    rgb(c, fill); rr(c, x - w/2, y - h/2, w, h, 8); c.fill()
    if edge: rgb(c, edge); c.set_line_width(lw); rr(c, x - w/2 + 5, y - h/2 + 5, w - 10, h - 10, 6); c.stroke()
def fit(c, s, x, y, size, maxw, col=BLACK):
    c.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = c.text_extents(s)[2]
    text(c, s, x, y, size * min(1, maxw / w), col)

def g_ort(c, x, y, r):
    plate(c, x, y, r*2.9, r*1.35, OY); fit(c, "Musterstadt", x, y - r*.18, r*.4, r*2.5); fit(c, "Kreis Musterland", x, y + r*.35, r*.2, r*2.2)
def g_ort_ende(c, x, y, r):
    plate(c, x, y, r*2.9, r*1.35, OY); fit(c, "Neudorf 5 km", x, y - r*.33, r*.3, r*2.3); fit(c, "Musterstadt", x, y + r*.33, r*.34, r*2.3)
    thick(c, [(x - r*1.3, y + r*.58), (x + r*1.3, y + r*.08)], r*.09, RED)
def g_zone30(c, x, y, r):
    plate(c, x, y, r*1.7, r*2.1); speed(30)(c, x, y - r*.25, r*.66); text(c, "ZONE", x, y + r*.72, r*.36)
def g_zone30_ende(c, x, y, r):
    plate(c, x, y, r*1.7, r*2.1); g = (.6, .6, .6); disc(c, x, y - r*.25, r*.66, WHITE, g); text(c, "30", x, y - r*.25, r*.55, g); text(c, "ZONE", x, y + r*.72, r*.36, g)
    for k in (-.12, 0, .12): thick(c, [(x - r*.75, y + r*(.75+k)), (x + r*.75, y - r*(.75-k))], r*.05)
def vb(c, x, y, r):
    plate(c, x, y, r*2.6, r*1.7, BLUE, WHITE); emoji("🚶", x - r*.75, y - r*.1, r*.85, WHITE); emoji("🏃", x - r*.05, y + r*.2, r*.55, WHITE)
    emoji("🏠", x + r*.8, y - r*.25, r*.75, WHITE); emoji("🚘", x + r*.72, y + r*.42, r*.5, WHITE); rgb(c, WHITE); c.arc(x + r*.3, y + r*.5, r*.08, 0, 7); c.fill()
g_vb = vb
def g_vb_ende(c, x, y, r): vb(c, x, y, r)          # red bar added after the pictograms (see OVER)
def g_fahrradstr(c, x, y, r):
    plate(c, x, y, r*2.0, r*2.0); rgb(c, BLUE); c.arc(x, y - r*.18, r*.68, 0, 7); c.fill(); emoji("🚲", x, y - r*.18, r*.85, WHITE); fit(c, "Fahrradstraße", x, y + r*.78, r*.25, r*1.7)
def g_umwelt(c, x, y, r):
    plate(c, x, y, r*1.8, r*1.9); disc(c, x, y - r*.15, r*.72, WHITE, RED, .16); fit(c, "Umwelt", x, y - r*.15, r*.32, r*1.0); text(c, "ZONE", x, y + r*.76, r*.28)
    plate(c, x, y + r*1.32, r*1.8, r*.56); rgb(c, GREEN); c.arc(x - r*.45, y + r*1.32, r*.2, 0, 7); c.fill(); text(c, "4", x - r*.45, y + r*1.32, r*.24); fit(c, "frei", x + r*.3, y + r*1.32, r*.28, r*.7)
def g_haltestelle(c, x, y, r):
    rgb(c, WHITE); c.arc(x, y, r*1.05, 0, 7); c.fill(); rgb(c, (0, .55, .25)); c.arc(x, y, r, 0, 7); c.fill(); rgb(c, OY); c.arc(x, y, r*.8, 0, 7); c.fill(); text(c, "H", x, y, r*1.1, (0, .5, .22))
def g_fussg(c, x, y, r):
    blue_rect(c, x, y, r*1.7, r*1.7); rgb(c, WHITE); c.move_to(x, y - r*.72); c.line_to(x + r*.72, y + r*.6); c.line_to(x - r*.72, y + r*.6); c.close_path(); c.fill()
    emoji("🚶", x, y + r*.1, r*.62, BLACK)
    for i in range(5): rgb(c, BLACK); c.rectangle(x - r*.5 + i*r*.21, y + r*.44, r*.12, r*.09); c.fill()
def g_kraftfahr(c, x, y, r): blue_rect(c, x, y, r*1.7, r*1.7); emoji("🚘", x, y, r*1.25, WHITE)
def andreas(c, x, y, r):
    for s in (1, -1):
        for w, col in ((r*.5, BLACK), (r*.44, RED)): thick(c, [(x - s*r, y - r*.62), (x + s*r, y + r*.62)], w, col)
    for s in (1, -1): thick(c, [(x - s*r*.72, y - r*.45), (x + s*r*.72, y + r*.45)], r*.44, WHITE)
def g_andreas(c, x, y, r): andreas(c, x, y, r)
def g_einbahn(c, x, y, r):
    blue_rect(c, x, y, r*2.6, r*.95); arrow(c, [(x - r*1.1, y), (x + r*.75, y)], r*.52, WHITE, r*.42); fit(c, "Einbahnstraße", x - r*.12, y, r*.26, r*1.55, BLUE)
def g_208(c, x, y, r): disc(c, x, y, r); arrow(c, [(x - r*.27, y - r*.5), (x - r*.27, y + r*.3)], r*.17, BLACK, r*.3); arrow(c, [(x + r*.27, y + r*.5), (x + r*.27, y - r*.3)], r*.17, RED, r*.3)
def g_308(c, x, y, r): blue_rect(c, x, y, r*1.7, r*1.7); arrow(c, [(x - r*.35, y - r*.6), (x - r*.35, y + r*.3)], r*.16, RED, r*.3); arrow(c, [(x + r*.3, y + r*.6), (x + r*.3, y - r*.3)], r*.24, WHITE, r*.42)
def g_mind30(c, x, y, r): disc(c, x, y, r, BLUE, None); text(c, "30", x, y, r*.95, WHITE)
def g_277(c, x, y, r): disc(c, x, y, r); emoji("🚛", x - r*.32, y, r*.66, RED); emoji("🚘", x + r*.42, y + r*.02, r*.5, BLACK)
def zusatz_lauf(c, x, y, r, pts, thin):
    plate(c, x, y + r*1.5, r*1.1, r*1.0)
    cy = y + r*1.5
    for t in thin: thick(c, [(x + a*r, cy + b*r) for a, b in t], r*.05)
    thick(c, [(x + a*r, cy + b*r) for a, b in pts], r*.17)
def g_abknick(c, x, y, r):
    y -= r*.35; diamond(c, x, y, r*.9); zusatz_lauf(c, x, y, r*.95, [(0, .36), (0, 0), (-.38, 0)], [[(0, -.36), (0, 0)], [(0, 0), (.38, 0)]])
def g_umleitung(c, x, y, r):
    rgb(c, BLACK); c.rectangle(x - r*1.35, y - r*.45, r*2.7, r*.9); c.fill(); rgb(c, OY); c.rectangle(x - r*1.3, y - r*.4, r*2.6, r*.8); c.fill()
    fit(c, "Umleitung", x - r*.25, y, r*.36, r*1.7); arrow(c, [(x + r*.72, y), (x + r*.95, y)], r*.12, BLACK, r*.26)
def g_parkscheibe(c, x, y, r):
    blue_rect(c, x, y - r*.4, r*1.5, r*1.5); text(c, "P", x, y - r*.4, r*1.1, WHITE); plate(c, x, y + r*.85, r*1.6, r*.8)
    rgb(c, BLUE); c.rectangle(x - r*.6, y + r*.58, r*.5, r*.55); c.fill(); rgb(c, WHITE); c.arc(x - r*.35, y + r*.98, r*.2, P, 0); c.fill(); text(c, "2 Std.", x + r*.33, y + r*.86, r*.24)
def g_busspur(c, x, y, r): disc(c, x, y, r, BLUE, None); emoji("🚌", x, y, r*1.2, WHITE)
def g_gehrad(c, x, y, r):
    disc(c, x, y, r, BLUE, None); emoji("🚶", x, y - r*.42, r*.72, WHITE); thick(c, [(x - r*.7, y), (x + r*.7, y)], r*.05, WHITE); emoji("🚲", x, y + r*.42, r*.72, WHITE)
def g_tunnel(c, x, y, r):
    blue_rect(c, x, y, r*1.7, r*1.7); rgb(c, WHITE); c.arc(x, y + r*.1, r*.62, P, 0); c.line_to(x + r*.62, y + r*.62); c.line_to(x - r*.62, y + r*.62); c.close_path(); c.fill()
    rgb(c, BLACK); c.arc(x, y + r*.15, r*.45, P, 0); c.line_to(x + r*.45, y + r*.62); c.line_to(x - r*.45, y + r*.62); c.close_path(); c.fill(); emoji("🚘", x, y + r*.35, r*.42, WHITE)
def g_kreis(c, x, y, r):
    y -= r*.45; s_obl_giratoire(c, x, y, r*.72); s_cedez(c, x, y + r*1.45, r*.72)
def g_verengt(c, x, y, r):
    tri(c, x, y, r); y += r*.1; thick(c, [(x - r*.2, y + r*.34), (x - r*.2, y - r*.28)], r*.08); thick(c, [(x + r*.24, y + r*.34), (x + r*.24, y + r*.12), (x + r*.06, y - r*.08), (x + r*.06, y - r*.28)], r*.08)
def g_rad(c, x, y, r): tri(c, x, y, r); emoji("🚲", x, y + r*.14, r*.6, BLACK)
def g_stau(c, x, y, r):
    tri(c, x, y, r)
    for a, b, k in ((-.22, .24, .3), (.2, .24, .3), (0, -.06, .26)): emoji("🚘", x + r*a, y + r*b, r*k, BLACK)
def g_wind(c, x, y, r):
    tri(c, x, y, r); thick(c, [(x - r*.3, y + r*.4), (x - r*.3, y - r*.05)], r*.05); rgb(c, RED); c.move_to(x - r*.3, y - r*.08); c.line_to(x + r*.3, y + r*.02); c.line_to(x + r*.3, y + r*.14); c.line_to(x - r*.3, y + r*.18); c.close_path(); c.fill()
def g_bue(c, x, y, r):
    tri(c, x, y - r*.2, r*.95); emoji("🚂", x, y - r*.08, r*.55, BLACK)
def g_masse(c, x, y, r): disc(c, x, y, r); text(c, "3,5 t", x, y, r*.52)
def g_hoehe(c, x, y, r):
    disc(c, x, y, r); text(c, "2,2 m", x, y, r*.42)
    for s in (-1, 1): rgb(c, BLACK); c.move_to(x, y + s*r*.36); c.line_to(x - r*.16, y + s*r*.62); c.line_to(x + r*.16, y + s*r*.62); c.close_path(); c.fill()
def g_behindert(c, x, y, r):
    s_parking(c, x, y - r*.4, r*.85); plate(c, x, y + r*.7, r*1.4, r*.72); emoji("♿", x, y + r*.7, r*.55)
def g_130(c, x, y, r):
    blue_rect(c, x, y, r*1.7, r*1.7); text(c, "130", x, y, r*.75, WHITE)
def g_ladestation(c, x, y, r):
    s_parking(c, x, y - r*.4, r*.85); plate(c, x, y + r*.75, r*2.1, r*.95); emoji("🔌", x - r*.6, y + r*.75, r*.5); fit(c, "während des", x + r*.3, y + r*.58, r*.19, r*1.1); fit(c, "Ladevorgangs", x + r*.3, y + r*.88, r*.19, r*1.1)
F.SIGNS.update({k: v for k, v in list(globals().items()) if k.startswith('g_') and callable(v)})

# ---------------------------------------------------------------- situations (seen from above)
def cross(c, w=150):
    grass(c); hroad(c, 240, w); vroad(c, 320, w)
    a = w/2
    dash_h(c, 240, 0, 320 - a); dash_h(c, 240, 320 + a, W); dash_v(c, 320, 0, 240 - a); dash_v(c, 320, 240 + a, H)
def mini(c, fn, x, y, r=34): fn(c, x, y, r)
def k_abknick(c):
    cross(c); mini(c, g_abknick, 480, 372, 42)
    rgb(c, (1, 1, 1), .25); c.set_line_width(60); c.move_to(320, H); c.line_to(320, 240); c.line_to(0, 240); c.stroke()
    car(c, 355, 420, -P/2, BL); car(c, 290, 60, P/2, RD); mark_arrow(c, [(355, 370), (355, 215), (190, 205)]); mark_arrow(c, [(290, 105), (290, 160)], (1, .4, .4))
def k_dreier(c):
    cross(c); car(c, 355, 420, -P/2, BL); car(c, 560, 205, P, RD); car(c, 285, 55, P/2, (.1, .55, .25))
    mark_arrow(c, [(355, 372), (355, 300)]); mark_arrow(c, [(512, 205), (430, 205)]); mark_arrow(c, [(285, 100), (285, 158)])
def k_rechts_rad(c):
    cross(c, 170); rgb(c, (.72, .25, .2)); c.rectangle(412, 325, 26, 155); c.fill()
    car(c, 365, 420, -P/2, BL); emoji("🚴", 425, 400, 54); mark_arrow(c, [(365, 372), (365, 290), (440, 280), (500, 280)]); mark_arrow(c, [(425, 365), (425, 150)], (1, .4, .4))
def k_rechts_fuss(c):
    cross(c, 170); car(c, 365, 420, -P/2, BL); emoji("🚶", 445, 330, 60); mark_arrow(c, [(365, 372), (365, 285), (500, 280)]); mark_arrow(c, [(445, 300), (445, 190)], (1, .4, .4))
def k_kreis(c):
    d_giratoire(c); mini(c, g_kreis, 440, 400, 34)
def k_rettung(c):
    grass(c); hroad(c, 240, 330); dash_h(c, 190); dash_h(c, 290); rgb(c, WHITE); c.rectangle(0, 78, W, 5); c.fill(); c.rectangle(0, 397, W, 5); c.fill()
    for x in (130, 260, 400, 530): car(c, x, 108, 0, YL); car(c, x + 20, 270, 0, BL); car(c, x - 10, 345, 0, (.5, .5, .55))
    emoji("🚑", 330, 190, 74)
def k_reiss(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240, 0, 420)
    rgb(c, (.42, .62, .28)); c.move_to(400, 336); c.line_to(540, 246); c.line_to(W, 246); c.line_to(W, 336); c.close_path(); c.fill()
    car(c, 340, 290, 0, BL); car(c, 420, 195, 0, YL); car(c, 230, 195, 0, RD); mark_arrow(c, [(385, 288), (470, 225), (520, 200)])
def k_bus(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240); rgb(c, (.75, .75, .72)); c.rectangle(0, 337, W, 40); c.fill()
    rgb(c, (.95, .75, .1)); rr(c, 300, 262, 190, 62, 8); c.fill(); rgb(c, (.2, .25, .3)); c.rectangle(462, 268, 18, 50); c.fill()
    for a, b in ((302, 264), (302, 312), (478, 264), (478, 312)): rgb(c, ORANGE); c.arc(a + 5, b + 5, 9, 0, 7); c.fill()
    emoji("🧒", 505, 350, 50); car(c, 120, 290, 0, BL); car(c, 560, 192, P, RD); mini(c, g_haltestelle, 400, 415, 28)
def k_ball(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240); rgb(c, (.75, .75, .72)); c.rectangle(0, 337, W, 60); c.fill()
    for x in (300, 400, 560): car(c, x, 315, 0, (.55, .55, .6))
    car(c, 110, 280, 0, BL); emoji("⚽", 478, 260, 34); emoji("🧒", 480, 350, 54)
def k_engstelle(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240); car(c, 340, 295, 0, (.55, .55, .6)); car(c, 400, 300, 0, (.4, .4, .45), 60); car(c, 130, 290, 0, BL); car(c, 540, 190, P, RD); mark_arrow(c, [(495, 190), (420, 190)], (1, .4, .4)); mark_arrow(c, [(175, 285), (250, 240)])
def k_feldweg(c):
    grass(c); hroad(c, 200, 160); dash_h(c, 200); rgb(c, (.62, .48, .32)); c.rectangle(270, 280, 100, 200); c.fill()
    car(c, 130, 240, 0, BL); emoji("🚜", 320, 390, 90); mark_arrow(c, [(175, 240), (260, 240)])
def k_bordstein(c):
    grass(c); hroad(c, 200, 160); dash_h(c, 200); rgb(c, (.75, .75, .72)); c.rectangle(0, 280, W, 60); c.fill(); rgb(c, (.45, .45, .47)); c.rectangle(270, 280, 100, 200); c.fill(); rgb(c, (.8, .8, .78)); c.rectangle(260, 280, 120, 14); c.fill()
    car(c, 320, 410, -P/2, BL); car(c, 520, 240, P, RD); car(c, 110, 240, 0, YL)
def k_links_gegen(c): d_tourner_gauche(c)
def k_uebhol_verbot(c):
    road_bg(c); rgb(c, (.25, .45, .2)); c.arc(320, 330, 0, 0, 7); c.fill()
    rgb(c, (.42, .62, .28)); c.move_to(0, 230); c.curve_to(200, 170, 440, 170, W, 230); c.line_to(W, 262); c.line_to(0, 262); c.close_path(); c.fill()
    emoji("🚛", 420, 370, 130)
def k_dreieck(c):
    road_bg(c); car_rear(c, 330, 250, .55); emoji("🦺", 420, 250, 50); tri(c, 470, 420, 46, fill=WHITE); arrow(c, [(420, 440), (390, 300)], 5, (1, .85, .1), 14); text(c, "100 m", 330, 405, 34, WHITE)
def k_tram(c):
    grass(c); hroad(c, 240, 230)
    for y in (225, 255): rgb(c, (.7, .7, .72)); c.rectangle(0, y, W, 4); c.fill()
    rgb(c, (.8, .15, .15)); rr(c, 270, 210, 260, 62, 10); c.fill(); rgb(c, (.85, .9, .95)); c.rectangle(500, 216, 20, 50); c.fill()
    emoji("🧍", 380, 315, 50); emoji("🧍", 430, 320, 50); car(c, 130, 318, 0, BL); mini(c, g_haltestelle, 480, 400, 30); rgb(c, (.75, .75, .72)); c.rectangle(0, 355, W, 14); c.fill()
def k_stauende(c):
    grass(c); hroad(c, 240, 250); dash_h(c, 200); dash_h(c, 285)
    for x in (400, 510, 610):
        for y in (155, 242, 328): car(c, x, y, 0, (.6, .6, .65))
    car(c, 150, 328, 0, BL)
    for y in (308, 348): rgb(c, ORANGE); c.arc(112, y, 9, 0, 7); c.fill()
def k_anhaenger(c):
    grass(c); hroad(c, 240, 190); dash_h(c, 240); car(c, 380, 290, 0, BL); rgb(c, (.6, .6, .62)); rr(c, 210, 266, 100, 48, 6); c.fill(); thick(c, [(310, 290), (342, 290)], 6, (.15, .15, .15))
def k_abstand(c):
    grass(c); hroad(c, 240, 170); dash_h(c, 240); car(c, 500, 280, 0, RD); car(c, 130, 280, 0, BL); thick(c, [(175, 335), (455, 335)], 4, (1, .9, .1))
    for x in (175, 455): thick(c, [(x, 322), (x, 348)], 4, (1, .9, .1))
    text(c, "100 km/h  →  ? m", 315, 372, 28, WHITE)
def k_bremsweg(c, v="50"):
    grass(c); hroad(c, 240, 170); dash_h(c, 240); car(c, 130, 280, 0, BL); rgb(c, (.12, .12, .13)); c.rectangle(175, 264, 270, 7); c.fill(); c.rectangle(175, 290, 270, 7); c.fill()
    text(c, "v = " + v + " km/h", 320, 180, 34, WHITE)
def k_brems50(c): k_bremsweg(c, "50")
def k_brems100(c): k_bremsweg(c, "100")
def k_brems30(c): k_bremsweg(c, "30")
def k_toterw(c): d_angle_mort(c)
def k_lkw_abbieg(c):
    cross(c, 180); rgb(c, (.85, .85, .88)); rr(c, 330, 330, 66, 150, 6); c.fill(); rgb(c, RD); rr(c, 330, 290, 66, 44, 8); c.fill(); emoji("🚴", 432, 400, 56); mark_arrow(c, [(363, 285), (380, 260), (470, 280)])
def k_zebra(c): d_pieton(c)
def k_auffahrt(c): d_autoroute_insertion(c)
def k_falsch(c):
    grass(c); hroad(c, 240, 230); dash_h(c, 240); rgb(c, WHITE); c.rectangle(0, 128, W, 5); c.fill(); c.rectangle(0, 347, W, 5); c.fill(); car(c, 150, 295, 0, BL); car(c, 500, 185, P, RD); emoji("⚠️", 500, 90, 60)
def k_gegen_rad(c):
    d_cycliste(c)
F.MAPS.update({k: v for k, v in list(globals().items()) if k.startswith('k_') and callable(v)})
F.BADGE.update({'b_ladung': '📦', 'b_punkte': '🪪', 'b_probe': '🎓', 'b_oel': '🛢️', 'b_licht': '💡', 'b_spiegel': '🪞', 'b_kind': '👶', 'b_batterie': '🔋', 'b_laerm': '🔊', 'b_tanken': '⛽',
                'b_cannabis': '🌿', 'b_freunde': '👥', 'b_hitze': '🌡️', 'b_wild': '🦌', 'b_herbst': '🍂', 'b_foto': '📸', 'b_112': '🆘', 'b_kopfhoerer': '🎧', 'b_e': '🔌', 'b_navi': '🗺️', 'b_muell': '🚯', 'b_roller': '🛴', 'b_motorrad': '🏍️', 'b_hund': '🐕', 'b_schnee': '❄️'})

def g_gruenpfeil_scene(c):
    light_scene(c, 0); x, y = 545, 120; plate(c, x, y, 84, 84, BLACK, None); arrow(c, [(x - 28, y), (x + 8, y)], 13, GREEN, 24)
F.MAPS['l_gruenpfeil'] = g_gruenpfeil_scene
def lichtpfeil(c):
    light_scene(c, 0); x, y = 545, 200; rgb(c, (.1, .1, .1)); rr(c, x-48, y-48, 96, 96, 14); c.fill(); rgb(c, (.02, .12, .05)); c.arc(x, y, 38, 0, 7); c.fill(); arrow(c, [(x - 26, y), (x + 6, y)], 13, (.1, .95, .4), 24)
F.MAPS['l_lichtpfeil'] = lichtpfeil
F.MAPS['l_bue'] = lambda c: (road_bg(c), pole(c, 430, 120), andreas(c, 430, 130, 92), rgb(c, (.1, .1, .1)), rr(c, 385, 235, 90, 110, 12), c.fill(), rgb(c, (.95, .1, .1)), c.arc(430, 290, 30, 0, 7), c.fill(), rays(c, 430, 290, 34, (.95, .1, .1)))
def v_abs(c): dash_panel(c); rgb(c, ORANGE); c.set_line_width(14); c.arc(320, 240, 95, 0, 7); c.stroke(); text(c, "ABS", 320, 240, 66, ORANGE)
def v_reifen(c):
    dash_panel(c); rgb(c, ORANGE); c.set_line_width(14); c.arc(320, 230, 90, .85*P, .15*P); c.stroke(); thick(c, [(250, 325), (390, 325)], 12, ORANGE); thick(c, [(320, 185), (320, 255)], 16, ORANGE); c.arc(320, 285, 10, 0, 7); c.fill()
def v_motor(c):
    dash_panel(c); rgb(c, ORANGE); c.set_line_width(14); rr(c, 235, 190, 170, 115, 14); c.stroke(); thick(c, [(275, 188), (275, 160), (365, 160), (365, 188)], 12, ORANGE); thick(c, [(195, 215), (195, 285)], 12, ORANGE); thick(c, [(195, 250), (232, 250)], 12, ORANGE); thick(c, [(445, 215), (445, 285)], 12, ORANGE); thick(c, [(408, 250), (445, 250)], 12, ORANGE)
def v_gurt(c): dash_panel(c); rgb(c, (.9, .1, .1)); c.arc(320, 165, 34, 0, 7); c.fill(); c.set_line_width(13); rr(c, 262, 212, 116, 130, 30); c.stroke(); thick(c, [(275, 220), (368, 330)], 13, (.9, .1, .1))
def v_nebelv(c):
    dash_panel(c); rgb(c, GREEN); c.arc(345, 240, 70, -P/2, P/2); c.close_path(); c.fill()
    for i in (-1, 0, 1): thick(c, [(320, 240 + i*45), (215, 262 + i*45)], 11, GREEN)
    c.set_line_width(9); rgb(c, GREEN); c.move_to(268, 180); c.curve_to(248, 210, 288, 260, 268, 320); c.stroke()
F.VOY.update({k: v for k, v in list(globals().items()) if k.startswith('v_') and callable(v) and k in ('v_abs', 'v_reifen', 'v_motor', 'v_gurt', 'v_nebelv')})

def _ende(data):
    from PIL import Image, ImageDraw; import io
    im = Image.open(io.BytesIO(data)).convert('RGB'); d = ImageDraw.Draw(im); d.line([(290, 275), (570, 85)], fill=(214, 0, 28), width=16)
    o = io.BytesIO(); im.save(o, 'JPEG', quality=86); return o.getvalue()
_r = F.render
def render(key):
    b = _r(key); return _ende(b) if key == 'g_vb_ende' else b
F.render = render
SIGNS, LIGHTS, MARKS, VOY, MAPS, BADGE = F.SIGNS, F.LIGHTS, F.MARKS, F.VOY, F.MAPS, F.BADGE
def pack(*a): return F.pack(*a)
