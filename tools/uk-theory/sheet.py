"""Contact sheet of the pictures: python3 sheet.py OUT.jpg [prefix]"""
import sys, io; import figs_uk as f; from PIL import Image, ImageDraw
ks = [k for k in f.KEYS if len(sys.argv) < 3 or k.startswith(tuple(sys.argv[2].split(',')))]; n = 9; h = -(-len(ks)//n); im = Image.new('RGB', (n*220, h*182), 'white'); d = ImageDraw.Draw(im)
for i, k in enumerate(ks): t = Image.open(io.BytesIO(f.F.render(k))).resize((214, 160)); x, y = i % n*220, i//n*182; im.paste(t, (x, y)); d.text((x + 4, y + 163), k, fill='black')
im.save(sys.argv[1], quality=88)
