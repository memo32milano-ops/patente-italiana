"""App Store screenshots for Führerschein Deutschland from the raw simulator shots (branch fuehrerschein-shots, folder raw/).

  python3 tools/fuehrerschein/shots.py RAW_DIR [--rotate=90|-90|0]

Writes store/fuehrerschein/shots/de/*.png (German store page, also used for English),
store/fuehrerschein/shots/ar/*.png (Arabic store page) and store/fuehrerschein/review/paywall.png
(review screenshot of the in-app purchases). Size 2796x1290 (iPhone 6.7"/6.9" landscape), RGB, no alpha.
"""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'store', 'fuehrerschein')
W, H = 2796, 1290

SETS = {
    'de': ['exam_de', 'study_de', 'langs_de', 'chapters_de', 'drive_de'],
    'ar': ['exam_ar', 'study_ar', 'home_ar', 'langs_de', 'chapters_de', 'drive_de'],
}


def load(raw, name, rotate):
    im = Image.open(os.path.join(raw, name + '.png')).convert('RGB')
    if im.height > im.width:          # the simulator saves the portrait framebuffer: turn it to the app's landscape
        im = im.rotate(rotate, expand=True)
    # keep the aspect: scale to the height, then cut the few extra pixels at the sides
    w = round(im.width * H / im.height)
    im = im.resize((w, H), Image.LANCZOS)
    if w > W:
        x = (w - W) // 2
        im = im.crop((x, 0, x + W, H))
    elif w < W:
        im = im.resize((W, H), Image.LANCZOS)
    return im


def main():
    raw = sys.argv[1]
    rotate = int(next((a.split('=', 1)[1] for a in sys.argv[2:] if a.startswith('--rotate=')), '90'))
    for folder, names in SETS.items():
        out = os.path.join(STORE, 'shots', folder)
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            if f.endswith('.png'): os.remove(os.path.join(out, f))
        for i, n in enumerate(names, 1):
            load(raw, n, rotate).save(os.path.join(out, f'{i}_{n}.png'))
        print(folder, len(names))
    os.makedirs(os.path.join(STORE, 'review'), exist_ok=True)
    load(raw, 'paywall_de', rotate).save(os.path.join(STORE, 'review', 'paywall.png'))
    print('review paywall')


if __name__ == '__main__':
    main()
