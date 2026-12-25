"""Permis France on Google Play (com.memo.permisfrance). Run by .github/workflows/play-permis-france.yml with the steps
listed in tools/permis-france/play_go.txt:
  status   - what is on Play now (tracks, products)
  upload   - uploads the newest AAB (folder aab/) to the internal testing track
             (a never-published app only accepts draft releases: then it is rolled out from Play Console)
  products - the same products as Patente Italiana, same prices: one-time products and the monthly subscription with its offers
  listing  - store listing from store/permis-france/listing.json (fr-FR default, en-US, ar): texts, icon, feature graphic,
             phone screenshots from store/permis-france/play/<fr|ar>/*.jpg
"""
import os, sys, json, copy, glob
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

PKG = 'com.memo.permisfrance'
SRC = 'com.memo.patentemondo'
creds = service_account.Credentials.from_service_account_info(json.loads(os.environ['PLAY_JSON']), scopes=['https://www.googleapis.com/auth/androidpublisher'])
AP = build('androidpublisher', 'v3', credentials=creds, cache_discovery=False)
E = AP.edits()
M = AP.monetization()

# store texts of the products (fr-FR = default language of the app)
TEXT = {
 'premium_lifetime': {'fr-FR': ('Premium à vie', 'Tous les thèmes, examens illimités, conduite 3D et audio, pour toujours.'),
                      'en-US': ('Lifetime Premium', 'All themes, unlimited exams, 3D driving and audio, forever.'),
                      'ar': ('النسخة الكاملة مدى الحياة', 'كل المحاور وامتحانات بلا حدود وقيادة 3D وصوت، للأبد.')},
 'pass_3_months': {'fr-FR': ('Pass 3 mois', 'Accès complet pendant 90 jours, un seul paiement, sans renouvellement.'),
                   'en-US': ('3-month pass', 'Full access for 90 days, one payment, no renewal.'),
                   'ar': ('باقة 3 شهور', 'وصول كامل لمدة 90 يوماً، دفعة واحدة دون تجديد.')},
 'addon_exams': {'fr-FR': ('Examens illimités', 'Examens blancs illimités, comme le vrai examen du code.'),
                 'en-US': ('Unlimited exams', 'Unlimited mock exams, just like the real code exam.'),
                 'ar': ('امتحانات بلا حدود', 'امتحانات تجريبية بلا حدود مثل امتحان الكود الحقيقي.')},
 'addon_drive': {'fr-FR': ('Conduite 3D illimitée', 'Questions illimitées en conduisant en 3D.'),
                 'en-US': ('Unlimited 3D driving', 'Unlimited questions while driving in 3D.'),
                 'ar': ('قيادة 3D بلا حدود', 'أسئلة بلا حدود أثناء القيادة ثلاثية الأبعاد.')},
 'addon_listen': {'fr-FR': ('Questions audio', 'Chaque question lue à voix haute en français.'),
                  'en-US': ('Audio questions', 'Every question read aloud in French.'),
                  'ar': ('الأسئلة بالصوت', 'كل سؤال يُقرأ بصوت عالٍ بالفرنسية.')},
 'addon_gold': {'fr-FR': ('Profil or', 'Profil doré dans le défi et protection de la série.'),
                'en-US': ('Gold profile', 'Gold profile in the challenge and streak shield.'),
                'ar': ('الملف الذهبي', 'ملف ذهبي في التحدي وحماية للسلسلة.')},
 'premium_monthly': {'fr-FR': ('Premium mensuel', 'Tous les thèmes, examens illimités, conduite 3D et audio.'),
                     'en-US': ('Monthly Premium', 'All themes, unlimited exams, 3D driving and audio.'),
                     'ar': ('اشتراك شهري', 'كل المحاور وامتحانات بلا حدود وقيادة 3D وصوت.')},
}
ONE_TIME = ['premium_lifetime', 'pass_3_months', 'addon_exams', 'addon_drive', 'addon_listen', 'addon_gold']
SUBS = ['premium_monthly']


STORE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'store', 'permis-france')


def listing():
    L = json.load(open(os.path.join(STORE, 'listing.json'), encoding='utf-8'))
    eid = E.insert(packageName=PKG, body={}).execute()['id']
    for lang in L['title']:
        body = {'language': lang, 'title': L['title'][lang], 'shortDescription': L['short'][lang], 'fullDescription': L['full'][lang]}
        assert len(body['title']) <= 30 and len(body['shortDescription']) <= 80 and len(body['fullDescription']) <= 4000, lang
        E.listings().update(packageName=PKG, editId=eid, language=lang, body=body).execute()
        print('listing', lang, 'title/short/full', len(body['title']), len(body['shortDescription']), len(body['fullDescription']))

    def put(lang, kind, files, mime):
        E.images().deleteall(packageName=PKG, editId=eid, language=lang, imageType=kind).execute()
        for f in files:
            E.images().upload(packageName=PKG, editId=eid, language=lang, imageType=kind,
                              media_body=MediaFileUpload(f, mimetype=mime)).execute()
        print('images', lang, kind, len(files))

    put('fr-FR', 'icon', [os.path.join(STORE, 'icon512.png')], 'image/png')
    put('fr-FR', 'featureGraphic', [os.path.join(STORE, 'feature.jpg')], 'image/jpeg')
    for folder, lang in (('fr', 'fr-FR'), ('ar', 'ar')):
        shots = sorted(glob.glob(os.path.join(STORE, 'play', folder, '*.jpg')))
        if shots:
            put(lang, 'phoneScreenshots', shots, 'image/jpeg')
    try:
        r = E.commit(packageName=PKG, editId=eid, changesNotSentForReview=True).execute()
    except HttpError as e:
        if 'must not be set' not in str(e):
            raise
        r = E.commit(packageName=PKG, editId=eid).execute()   # this app sends changes for review automatically
    print('COMMITTED listing edit', r.get('id'))


def short(e):
    return str(e)[:900]


def status():
    eid = E.insert(packageName=PKG, body={}).execute()['id']
    d = E.details().get(packageName=PKG, editId=eid).execute()
    print('default language', d.get('defaultLanguage'))
    for t in E.tracks().list(packageName=PKG, editId=eid).execute().get('tracks', []):
        print('track', t['track'], json.dumps(t.get('releases', []))[:400])
    E.delete(packageName=PKG, editId=eid).execute()
    try:
        for p in AP.inappproducts().list(packageName=PKG).execute().get('inappproduct', []):
            print('in-app', p['sku'], p.get('status'), p.get('purchaseType'), p.get('defaultPrice'))
    except HttpError as e:
        print('inappproducts list:', short(e))
    try:
        for p in M.onetimeproducts().list(packageName=PKG).execute().get('oneTimeProducts', []):
            print('one-time', p['productId'], [(o.get('purchaseOptionId'), o.get('state')) for o in p.get('purchaseOptions', [])])
    except Exception as e:
        print('onetimeproducts list:', short(e))
    try:
        for s in M.subscriptions().list(packageName=PKG).execute().get('subscriptions', []):
            print('subscription', s['productId'], [(b['basePlanId'], b.get('state')) for b in s.get('basePlans', [])])
    except HttpError as e:
        print('subscriptions list:', short(e))


def upload():
    aabs = glob.glob('aab/**/*.aab', recursive=True)
    if not aabs:
        sys.exit('no AAB found in aab/')
    eid = E.insert(packageName=PKG, body={}).execute()['id']
    b = E.bundles().upload(packageName=PKG, editId=eid, media_body=MediaFileUpload(aabs[0], mimetype='application/octet-stream', resumable=True)).execute()
    vc = str(b['versionCode'])
    print('bundle uploaded, versionCode', vc)
    notes = [{'language': 'fr-FR', 'text': "Première version de test de Permis France."}]
    release = {'name': '1.0.0 (' + vc + ')', 'versionCodes': [vc], 'releaseNotes': notes}
    for st in ('completed', 'draft'):
        try:
            E.tracks().update(packageName=PKG, editId=eid, track='internal', body={'track': 'internal', 'releases': [dict(release, status=st)]}).execute()
            print('internal track release status', st)
            break
        except HttpError as e:
            print('track update with status', st, 'failed:', short(e))
            if st == 'draft':
                raise
    r = E.commit(packageName=PKG, editId=eid).execute()
    print('COMMITTED edit', r.get('id'))


def listings_legacy(pid):
    return {lang: {'title': t, 'description': d} for lang, (t, d) in TEXT[pid].items()}


def listings_new(pid):
    return [{'languageCode': lang, 'title': t, 'description': d} for lang, (t, d) in TEXT[pid].items()]


def products():
    # ---- one-time products: copy the prices of Patente Italiana
    done = set()
    try:
        src = {p['sku']: p for p in AP.inappproducts().list(packageName=SRC).execute().get('inappproduct', [])}
        print('source in-app products', {k: (v.get('status'), v.get('defaultPrice')) for k, v in src.items()})
        have = {p['sku'] for p in AP.inappproducts().list(packageName=PKG).execute().get('inappproduct', [])}
        for pid in ONE_TIME:
            if pid in have:
                print(pid, 'already exists'); done.add(pid); continue
            s = src.get(pid)
            if not s or s.get('purchaseType') != 'managedUser':
                print(pid, 'not found as one-time product in the source app'); continue
            body = {'packageName': PKG, 'sku': pid, 'status': 'active', 'purchaseType': 'managedUser',
                    'defaultPrice': s['defaultPrice'], 'prices': s.get('prices', {}), 'defaultLanguage': 'fr-FR', 'listings': listings_legacy(pid)}
            AP.inappproducts().insert(packageName=PKG, body=body, autoConvertMissingPrices=True).execute()
            print('created', pid, s['defaultPrice'], len(s.get('prices', {})), 'regions')
            done.add(pid)
    except HttpError as e:
        print('legacy in-app products API:', short(e))
    left = [p for p in ONE_TIME if p not in done]
    if left:
        print('trying the new one-time products API for', left)
        for pid in left:
            try:
                s = M.onetimeproducts().get(packageName=SRC, productId=pid).execute()
                body = copy.deepcopy(s)
                body['packageName'] = PKG
                body['listings'] = listings_new(pid)
                for o in body.get('purchaseOptions', []):
                    o.pop('state', None)
                rv = (s.get('regionsVersion') or {}).get('version', '2022/02')
                M.onetimeproducts().patch(packageName=PKG, productId=pid, body=body, allowMissing=True,
                                          updateMask='listings,purchaseOptions,taxAndComplianceSettings', regionsVersion_version=rv).execute()
                ids = [o['purchaseOptionId'] for o in body.get('purchaseOptions', [])]
                M.onetimeproducts().purchaseOptions().batchUpdateStates(packageName=PKG, productId=pid, body={'requests': [
                    {'activatePurchaseOptionRequest': {'packageName': PKG, 'productId': pid, 'purchaseOptionId': i}} for i in ids]}).execute()
                print('created (new API) and activated', pid, ids)
            except Exception as e:
                print(pid, 'new API failed:', short(e))

    # ---- monthly subscription with the same base plan and offers (free trial)
    S = M.subscriptions()
    for pid in SUBS:
        try:
            S.get(packageName=PKG, productId=pid).execute(); print(pid, 'already exists'); continue
        except HttpError as e:
            if e.resp.status != 404:
                print(pid, short(e)); continue
        try:
            tpl = S.get(packageName=SRC, productId=pid).execute()
            bps = []
            for bp in tpl['basePlans']:
                n = {k: copy.deepcopy(v) for k, v in bp.items() if k not in ('state',)}
                if 'autoRenewingBasePlanType' in n:
                    n['autoRenewingBasePlanType'].pop('legacyCompatibleSubscriptionOfferId', None)
                bps.append(n)
            conv = M.convertRegionPrices(packageName=PKG, body={'price': {'currencyCode': 'EUR', 'units': '2', 'nanos': 990000000}}).execute()
            rv = conv.get('regionVersion', {}).get('version', '2022/02')
            body = {'packageName': PKG, 'productId': pid, 'listings': [dict(l, benefits=[]) for l in listings_new(pid)],
                    'basePlans': bps, 'taxAndComplianceSettings': tpl.get('taxAndComplianceSettings')}
            for l in body['listings']:
                l['description'] = l['description'][:80]
            S.create(packageName=PKG, productId=pid, body=body, regionsVersion_version=rv).execute()
            print('created subscription', pid, [b['basePlanId'] for b in bps])
            for bp in bps:
                S.basePlans().activate(packageName=PKG, productId=pid, basePlanId=bp['basePlanId'], body={}).execute()
                print('activated base plan', bp['basePlanId'])
                offers = S.basePlans().offers().list(packageName=SRC, productId=pid, basePlanId=bp['basePlanId']).execute().get('subscriptionOffers', [])
                for o in offers:
                    ob = {k: copy.deepcopy(v) for k, v in o.items() if k not in ('state',)}
                    ob['packageName'] = PKG
                    try:
                        S.basePlans().offers().create(packageName=PKG, productId=pid, basePlanId=bp['basePlanId'], offerId=o['offerId'], body=ob, regionsVersion_version=rv).execute()
                        if o.get('state') == 'ACTIVE':
                            S.basePlans().offers().activate(packageName=PKG, productId=pid, basePlanId=bp['basePlanId'], offerId=o['offerId'], body={}).execute()
                        print('offer', o['offerId'], 'copied', o.get('state'))
                    except HttpError as e:
                        print('offer', o['offerId'], 'failed:', short(e))
        except HttpError as e:
            print('subscription', pid, 'failed:', short(e))


def production():
    """Replaces the production release by the newest internal version, with the same release notes (Google reviews it first)."""
    eid = E.insert(packageName=PKG, body={}).execute()['id']
    t = E.tracks().get(packageName=PKG, editId=eid, track='internal').execute()
    vc = max(int(v) for r in t['releases'] for v in r.get('versionCodes', []))
    old = E.tracks().get(packageName=PKG, editId=eid, track='production').execute()
    notes = next((r['releaseNotes'] for r in old.get('releases', []) if r.get('releaseNotes')), [])
    print('production now', [(r.get('name'), r.get('versionCodes'), r.get('status')) for r in old.get('releases', [])], '-> ', vc)
    for st in ('completed', 'draft'):
        try:
            E.tracks().update(packageName=PKG, editId=eid, track='production', body={'track': 'production', 'releases': [
                {'name': f'1.0.0 ({vc})', 'versionCodes': [str(vc)], 'status': st, 'releaseNotes': notes}]}).execute()
            E.validate(packageName=PKG, editId=eid).execute()
            break
        except HttpError as e:
            print('production', st, 'failed:', short(e))
            if st == 'draft': raise
    try:
        E.commit(packageName=PKG, editId=eid, changesNotSentForReview=True).execute(); print('production', st, vc, 'ready, not sent yet')
    except HttpError as e:
        if 'must not be set' not in str(e): raise
        E.commit(packageName=PKG, editId=eid).execute(); print('production', st, vc, 'committed')


steps = sys.argv[1:] or ['status']
for s in steps:
    print('=====', s)
    {'status': status, 'upload': upload, 'products': products, 'listing': listing, 'production': production}[s]()
print('===== done')
