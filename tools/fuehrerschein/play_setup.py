"""Führerschein Deutschland on Google Play (com.memo.fuehrerschein). Run by .github/workflows/play-fuehrerschein.yml with the steps
listed in tools/fuehrerschein/play_go.txt:
  status   - what is on Play now (tracks, products)
  upload   - uploads the newest AAB (folder aab/) to the internal testing track
             (a never-published app only accepts draft releases: then it is rolled out from Play Console)
  products - two products: pay once (14.99 EUR) and monthly (6.99 EUR, with the free-trial offer copied from Patente Italiana)
  listing  - store listing from store/fuehrerschein/listing.json (de-DE default, en-US, ar): texts, icon, feature graphic,
             phone screenshots from store/fuehrerschein/play/<de|ar>/*.jpg
"""
import os, sys, json, copy, glob
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

PKG = 'com.memo.fuehrerschein'
SRC = 'com.memo.patentemondo'
creds = service_account.Credentials.from_service_account_info(json.loads(os.environ['PLAY_JSON']), scopes=['https://www.googleapis.com/auth/androidpublisher'])
AP = build('androidpublisher', 'v3', credentials=creds, cache_discovery=False)
E = AP.edits()
M = AP.monetization()

# store texts of the products (de-DE = default language of the app)
TEXT = {
 'premium_lifetime': {'de-DE': ('Premium, einmal zahlen', 'Alle Themen und Lektionen, unbegrenzte Prüfungen, 3D-Fahren und Audio. Kein Abo.'),
                      'en-US': ('Premium, pay once', 'All topics and lessons, unlimited exams, 3D driving and audio. No subscription.'),
                      'ar': ('Premium دفعة واحدة', 'كل المواضيع والدروس وامتحانات بلا حدود وقيادة 3D وصوت. دون اشتراك.')},
 'premium_monthly': {'de-DE': ('Premium monatlich', 'Alle Themen, unbegrenzte Prüfungen, 3D-Fahren und Audio.'),
                     'en-US': ('Premium monthly', 'All topics, unlimited exams, 3D driving and audio.'),
                     'ar': ('Premium شهري', 'كل المواضيع وامتحانات بلا حدود وقيادة 3D وصوت.')},
}
ONE_TIME = ['premium_lifetime']
SUBS = ['premium_monthly']
EUR = {'premium_lifetime': (14, 990000000), 'premium_monthly': (6, 990000000)}   # German prices; other countries are converted by Google


def regional(pid):
    u, n = EUR[pid]
    return M.convertRegionPrices(packageName=PKG, body={'price': {'currencyCode': 'EUR', 'units': str(u), 'nanos': n}}).execute()


def set_prices(configs, conv):
    """Puts our own price into every regional price of a copied base plan or purchase option."""
    table = conv.get('convertedRegionPrices', {})
    out = []
    for c in configs:
        p = table.get(c.get('regionCode'))
        if p: out.append(dict(c, price=p['price']))
    return out


STORE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'store', 'fuehrerschein')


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

    put('de-DE', 'icon', [os.path.join(STORE, 'icon512.png')], 'image/png')
    put('de-DE', 'featureGraphic', [os.path.join(STORE, 'feature.jpg')], 'image/jpeg')
    for folder, lang in (('de', 'de-DE'), ('ar', 'ar')):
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
    notes = [{'language': 'de-DE', 'text': "Erste Testversion."}]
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


def production():
    """Puts the newest internal version on the production track (Google reviews it before anyone sees it)."""
    eid = E.insert(packageName=PKG, body={}).execute()['id']
    t = E.tracks().get(packageName=PKG, editId=eid, track='internal').execute()
    vc = max(int(v) for r in t['releases'] for v in r['versionCodes'])
    notes = [{'language': 'de-DE', 'text': 'Erste Version: Prüfungssimulation, 180 Übungsfragen, 26 Lektionen, Übersetzung und 3D-Fahrmodus.'},
             {'language': 'en-US', 'text': 'First version: exam simulation, 180 practice questions, 26 lessons, translation and 3D driving.'},
             {'language': 'ar', 'text': 'أول نسخة: امتحان تجريبي و180 سؤال تدريب و26 درس وترجمة وقيادة 3D.'}]
    for st in ('completed', 'draft'):
        try:
            E.tracks().update(packageName=PKG, editId=eid, track='production', body={'track': 'production', 'releases': [
                {'name': f'1.0.0 ({vc})', 'versionCodes': [str(vc)], 'status': st, 'releaseNotes': notes}]}).execute()
            E.validate(packageName=PKG, editId=eid).execute()
            break
        except HttpError as e:
            print('production', st, 'failed:', short(e))
            if st == 'draft': raise
    # stays in "Publishing overview" until it is sent for review there
    try:
        E.commit(packageName=PKG, editId=eid, changesNotSentForReview=True).execute(); print('production', st, vc, 'ready, not sent yet')
    except HttpError as e:
        if 'must not be set' not in str(e): raise
        E.commit(packageName=PKG, editId=eid).execute(); print('production', st, vc, 'committed')


def listings_legacy(pid):
    return {lang: {'title': t, 'description': d} for lang, (t, d) in TEXT[pid].items()}


def listings_new(pid):
    return [{'languageCode': lang, 'title': t, 'description': d} for lang, (t, d) in TEXT[pid].items()]


def products():
    # ---- one-time products: our own prices
    done = set()
    try:
        have = {p['sku'] for p in AP.inappproducts().list(packageName=PKG).execute().get('inappproduct', [])}
        for pid in ONE_TIME:
            if pid in have:
                print(pid, 'already exists'); done.add(pid); continue
            u, n = EUR[pid]
            body = {'packageName': PKG, 'sku': pid, 'status': 'active', 'purchaseType': 'managedUser', 'defaultPrice': {'currency': 'EUR', 'priceMicros': str(u * 1000000 + n // 1000)},
                    'defaultLanguage': 'de-DE', 'listings': listings_legacy(pid)}
            AP.inappproducts().insert(packageName=PKG, body=body, autoConvertMissingPrices=True).execute()
            print('created', pid, body['defaultPrice']); done.add(pid)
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
                conv = regional(pid)
                for o in body.get('purchaseOptions', []):
                    o.pop('state', None)
                    for key in ('regionalPricingAndAvailabilityConfigs',):
                        if key in o: o[key] = set_prices(o[key], conv)
                    if 'newRegionsConfig' in o: o['newRegionsConfig'].update({k: conv['convertedOtherRegionsPrice'][k] for k in ('usdPrice', 'eurPrice')})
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
            conv = regional(pid)
            for n in bps:
                n['regionalConfigs'] = set_prices(n.get('regionalConfigs', []), conv)
                if 'otherRegionsConfig' in n: n['otherRegionsConfig'].update({k: conv['convertedOtherRegionsPrice'][k] for k in ('usdPrice', 'eurPrice')})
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


steps = sys.argv[1:] or ['status']
for s in steps:
    print('=====', s)
    {'status': status, 'upload': upload, 'products': products, 'listing': listing, 'production': production}[s]()
print('===== done')
