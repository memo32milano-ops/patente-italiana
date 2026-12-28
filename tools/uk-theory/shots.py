"""App Store screenshots for Theory Ready UK from the raw simulator shots (branch uk-theory-shots, folder raw/).

  python3 tools/uk-theory/shots.py RAW_DIR --ios|--play [--rotate=90|-90|0]

Writes store/uk-theory/shots/en/*.png (English store page),
store/uk-theory/shots/ar/*.png (Arabic store page) and store/uk-theory/review/paywall.png
(review screenshot of the in-app purchases). Size 2796x1290 (iPhone 6.7"/6.9" landscape), RGB, no alpha.
"""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'store', 'uk-theory')
W, H = 2796, 1290

# iOS simulator shots -> App Store; emulator shots -> Google Play (run with --play / --ios)
SETS = {
    'en': ['hz_zebra_en', 'exam_en', 'hzresult_en', 'number_en', 'study_en', 'hz_ball_en', 'way_en', 'overview_en'],
    'ar': ['home_ar', 'hz_zebra_en', 'exam_en', 'hzresult_en', 'study_en', 'hz_ball_en', 'number_en'],
}
if '--ios' in sys.argv:
    SETS = {
        'en': ['hz_zebra_en', 'home_en', 'study_en', 'hzresult_en', 'overview_en', 'driveview_en', 'hz_sideroad_en'],
        'ar': ['home_ar', 'hz_zebra_en', 'study_ar', 'hazard_ar', 'hzresult_en', 'driveview_en'],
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
        names = [n for n in names if os.path.exists(os.path.join(raw, n + '.png'))]
        out = os.path.join(STORE, 'shots', folder)
        if '--ios' in sys.argv:
            os.makedirs(out, exist_ok=True)
            for f in os.listdir(out):
                if f.endswith('.png'): os.remove(os.path.join(out, f))
            for i, n in enumerate(names, 1):
                load(raw, n, rotate).save(os.path.join(out, f'{i}_{n}.png'))
        print(folder, len(names))
        if '--play' not in sys.argv: continue
        # Google Play: 2160 px wide JPEG, the whole screen
        po = os.path.join(STORE, 'play', folder)
        os.makedirs(po, exist_ok=True)
        for f in os.listdir(po):
            if f.endswith('.jpg'): os.remove(os.path.join(po, f))
        for i, n in enumerate(names, 1):
            im = Image.open(os.path.join(raw, n + '.png')).convert('RGB')
            if im.height > im.width: im = im.rotate(rotate, expand=True)
            im = im.resize((2160, round(2160 * im.height / im.width)), Image.LANCZOS)
            if im.height < 1080:   # Play accepts at most 2:1: continue the picture's own edge colours above and below
                pad = Image.new('RGB', (2160, 1080)); t = (1080 - im.height) // 2
                pad.paste(im.crop((0, 0, 2160, 1)).resize((2160, t)), (0, 0))
                pad.paste(im.crop((0, im.height - 1, 2160, im.height)).resize((2160, 1080 - t - im.height)), (0, t + im.height))
                pad.paste(im, (0, t)); im = pad
            im.save(os.path.join(po, f'{i}_{n}.jpg'), quality=92)
    if '--ios' not in sys.argv: return
    os.makedirs(os.path.join(STORE, 'review'), exist_ok=True)
    load(raw, 'paywall_en', rotate).save(os.path.join(STORE, 'review', 'paywall.png'))
    print('review paywall')


if __name__ == '__main__':
    main()
