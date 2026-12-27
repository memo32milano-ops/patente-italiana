"""App icon: L plate with a tick on a road. python3 tools/uk-theory/icon.py  -> Assets/PatenteArabo/Icon, Icons/logo, store/uk-theory"""
import math, os, cairocffi as cairo, numpy as np
from PIL import Image
P = math.pi
def rr(c, x, y, w, h, r): c.new_sub_path(); c.arc(x+w-r, y+r, r, -P/2, 0); c.arc(x+w-r, y+h-r, r, 0, P/2); c.arc(x+r, y+h-r, r, P/2, P); c.arc(x+r, y+r, r, P, 1.5*P); c.close_path()
def bg(c, S):
    g = cairo.LinearGradient(0, 0, 0, S); g.add_color_stop_rgb(0, .10, .42, .95); g.add_color_stop_rgb(1, .03, .13, .42); c.set_source(g); c.paint()
    c.set_source_rgba(1, 1, 1, .10); c.arc(S*.5, S*.52, S*.62, 0, 7); c.fill()
    c.set_source_rgb(.09, .12, .22); c.move_to(S*.40, S*.44); c.line_to(S*.60, S*.44); c.line_to(S*1.06, S); c.line_to(-S*.06, S); c.close_path(); c.fill()
    c.set_source_rgb(1, .82, .2)
    for a, b in ((.80, .87), (.92, 1.0)): wa, wb = .012 + (a - .44)*.05, .012 + (b - .44)*.05; c.move_to(S*(.5 - wa), S*a); c.line_to(S*(.5 + wa), S*a); c.line_to(S*(.5 + wb), S*b); c.line_to(S*(.5 - wb), S*b); c.close_path(); c.fill()
def fg(c, S, k=1.0):
    c.save(); c.translate(S*.5, S*.47); c.scale(k, k); c.rotate(-.07)
    c.set_source_rgba(0, 0, .1, .35); rr(c, -S*.27, -S*.255, S*.56, S*.56, S*.07); c.fill()
    g = cairo.LinearGradient(0, -S*.28, 0, S*.28); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, .88, .92, .98); c.set_source(g); rr(c, -S*.28, -S*.28, S*.56, S*.56, S*.07); c.fill()
    g = cairo.LinearGradient(0, -S*.2, 0, S*.2); g.add_color_stop_rgb(0, .95, .12, .18); g.add_color_stop_rgb(1, .75, .02, .1); c.set_source(g)
    c.move_to(-S*.15, -S*.195); c.line_to(-S*.045, -S*.195); c.line_to(-S*.045, S*.095); c.line_to(S*.16, S*.095); c.line_to(S*.16, S*.195); c.line_to(-S*.15, S*.195); c.close_path(); c.fill()
    c.restore(); c.save(); c.translate(S*.5 + S*.205*k, S*.47 + S*.215*k); c.scale(k, k)
    c.set_source_rgba(0, 0, .1, .35); c.arc(S*.008, S*.014, S*.135, 0, 7); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(0, 0, S*.135, 0, 7); c.fill(); c.set_source_rgb(.08, .7, .32); c.arc(0, 0, S*.115, 0, 7); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(S*.034); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.move_to(-S*.052, S*.004); c.line_to(-S*.014, S*.044); c.line_to(S*.056, -S*.04); c.stroke(); c.restore()
def make(S, back=True, front=True, k=1.0, round_=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    if round_: rr(c, 0, 0, S, S, S*.22); c.clip()
    if back: bg(c, S)
    if front: fg(c, S, k)
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(S, S, 4)[..., [2, 1, 0, 3]].astype(np.float32); al = np.maximum(a[..., 3:], 1)/255; a[..., :3] = np.minimum(255, a[..., :3]/al); return Image.fromarray(a.astype(np.uint8), 'RGBA')
I = 'Assets/PatenteArabo/Icon/'; R = 'Assets/PatenteArabo/Resources/PatenteArabo/Icons/'; T = 'store/uk-theory/'; os.makedirs(T, exist_ok=True)
for f, kw in (('AppIcon', dict(round_=True)), ('AppIcon_fg', dict(back=False, k=.8)), ('AppIcon_bg', dict(front=False))): make(Image.open(I + f + '.png').width, **kw).save(I + f + '.png')
make(1024).convert('RGB').save(I + 'AppIcon_ios.png'); make(1024).convert('RGB').save(T + 'icon1024.png'); make(512).convert('RGB').save(T + 'icon512.png')
for f in ('logo', 'app_logo'):
    if os.path.exists(R + f + '.png'): make(Image.open(R + f + '.png').width, round_=True).save(R + f + '.png')
