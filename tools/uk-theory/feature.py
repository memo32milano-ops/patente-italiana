import cairocffi as cairo, io
from PIL import Image, ImageFilter
W,H=1024,500
bg=Image.open('/tmp/es/raw/hz_zebra_en.png').convert('RGB'); w=bg.width
bg=bg.crop((0,260,w,1400)); r=max(W/bg.width,H/bg.height); bg=bg.resize((round(bg.width*r)+1,round(bg.height*r)+1),Image.LANCZOS); x=(bg.width-W)//2; bg=bg.crop((x,0,x+W,H))
b=io.BytesIO(); bg.save(b,'PNG'); b.seek(0)
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
c.set_source_surface(cairo.ImageSurface.create_from_png(b)); c.paint()
g=cairo.LinearGradient(0,0,W,0); g.add_color_stop_rgba(0,.02,.07,.2,.96); g.add_color_stop_rgba(.55,.02,.07,.2,.85); g.add_color_stop_rgba(1,.02,.07,.2,.1); c.set_source(g); c.paint()
b=io.BytesIO(); Image.open('store/uk-theory/icon512.png').resize((230,230),Image.LANCZOS).save(b,'PNG'); b.seek(0)
c.save(); c.new_path(); P=3.14159265; X,Y,S,R=52,135,230,48
c.arc(X+S-R,Y+R,R,-P/2,0); c.arc(X+S-R,Y+S-R,R,0,P/2); c.arc(X+R,Y+S-R,R,P/2,P); c.arc(X+R,Y+R,R,P,1.5*P); c.close_path(); c.clip()
c.set_source_surface(cairo.ImageSurface.create_from_png(b),X,Y); c.paint(); c.restore()
def t(x,y,z,txt,col,bold=1):
    c.select_font_face('DejaVu Sans',0,bold); c.set_font_size(z); c.set_source_rgb(*col); c.move_to(x,y); c.show_text(txt)
t(318,205,56,'Theory Ready UK',(1,1,1)); t(318,258,30,'Theory test + hazard perception',(1,.82,.25))
t(318,312,25,'New 3D hazard clips every time',(.85,.91,1),0); t(318,350,25,'50 questions · 57 min · 14 clips',(.85,.91,1),0)
b=io.BytesIO(); s.write_to_png(b); b.seek(0); Image.open(b).convert('RGB').save('store/uk-theory/feature.jpg',quality=94)
