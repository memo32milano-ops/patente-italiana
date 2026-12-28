"""Theory Ready UK on the App Store (bundle com.memo.uktheory). Run by .github/workflows/ios-uk-theory.yml.

  python3 tools/uk-theory/asc_uk.py status            what exists (bundle id, app, products, versions, builds)
  python3 tools/uk-theory/asc_uk.py bundle            registers the bundle id (the app record itself is made in App Store Connect)
  python3 tools/uk-theory/asc_uk.py products          in-app purchases + monthly subscription (ids with prefix uk_, pay once 14.99 EUR and monthly 6.99 EUR)
  python3 tools/uk-theory/asc_uk.py store --build=N [--no-submit]
                                                           store page, screenshots, review details, build, submission
  python3 tools/uk-theory/asc_uk.py store --no-build  only the store page (texts, prices, age rating, review details)

Every step is safe to run again: what exists is kept. App Privacy (the "nutrition label") is not in the API:
it is published once in App Store Connect (this app collects no data).
env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8
"""
import glob, hashlib, json, os, sys, time
import jwt, requests

BUNDLE = 'com.memo.uktheory'
NAME = 'Theory Ready UK'
VERSION = '1.0.0'
API = 'https://api.appstoreconnect.apple.com'
PRIVACY = 'https://memo32milano-ops.github.io/patente-italiana/uk-theory-privacy.html'
SUPPORT = 'https://memo32milano-ops.github.io/patente-italiana/uk-theory.html'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STORE = os.path.join(ROOT, 'store', 'uk-theory')
ARGS = sys.argv[2:]
PROBLEMS = []


def env(*names):
    for n in names:
        if os.environ.get(n): return os.environ[n]
    return None


def key():
    raw = env('ASC_KEY_P8', 'APP_STORE_CONNECT_PRIVATE_KEY').strip().strip('"').replace('\\n', '\n')
    if raw.startswith('@file:'): raw = open(os.path.expanduser(raw[6:])).read()
    if 'BEGIN' not in raw:
        body = ''.join(raw.split())
        raw = '-----BEGIN PRIVATE KEY-----\n' + '\n'.join(body[i:i + 64] for i in range(0, len(body), 64)) + '\n-----END PRIVATE KEY-----\n'
    return raw


KEY = key()


def token():
    now = int(time.time())
    return jwt.encode({'iss': env('ASC_ISSUER_ID', 'APP_STORE_CONNECT_ISSUER_ID'), 'iat': now, 'exp': now + 1100, 'aud': 'appstoreconnect-v1'},
                      KEY, algorithm='ES256', headers={'kid': env('ASC_KEY_ID', 'APP_STORE_CONNECT_KEY_IDENTIFIER'), 'typ': 'JWT'})


def call(method, path, body=None, params=None, ok404=False, quiet=False):
    url = path if path.startswith('http') else API + path
    for attempt in range(5):
        r = requests.request(method, url, params=params, json=body,
                             headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
        if r.status_code in (429, 500, 502, 503): time.sleep(4 * (attempt + 1)); continue
        if r.status_code == 404 and ok404: return None
        if r.status_code >= 400:
            msg = f'{method} {path} -> {r.status_code} {r.text[:3000]}'
            if not quiet: print('ERROR', msg)
            PROBLEMS.append(msg)
            return None
        return r.json() if r.text else {}
    return None


def pages(path, params=None):
    out, p = [], dict(params or {}, limit=200)
    while path:
        r = call('GET', path, params=p)
        if not r: break
        out += r.get('data', [])
        nxt = r.get('links', {}).get('next')
        path, p = (nxt, None) if nxt else (None, None)
    return out


def rel(t, i): return {'data': {'type': t, 'id': i}}


def has_data(r):
    d = (r or {}).get('data')
    if not d: return False
    st = ((d.get('attributes') or {}).get('assetDeliveryState') or {}).get('state')
    return st != 'FAILED'


def upload_file(create_path, create_body, path):
    data = open(path, 'rb').read()
    r = call('POST', create_path, create_body(os.path.basename(path), len(data)))
    if not r: return False
    obj = r['data']
    for op in obj['attributes']['uploadOperations']:
        part = data[op['offset']: op['offset'] + op['length']]
        requests.request(op['method'], op['url'], data=part, headers={h['name']: h['value'] for h in op['requestHeaders']}).raise_for_status()
    call('PATCH', f"{create_path}/{obj['id']}", {'data': {'type': obj['type'], 'id': obj['id'],
         'attributes': {'uploaded': True, 'sourceFileChecksum': hashlib.md5(data).hexdigest()}}})
    return True


def the_app(required=True):
    apps = call('GET', '/v1/apps', params={'filter[bundleId]': BUNDLE})
    if not apps or not apps['data']:
        if required:
            print('APP NOT FOUND: create it in App Store Connect (Apps > + > New App, bundle id ' + BUNDLE + ')')
            sys.exit(1)
        return None
    a = apps['data'][0]
    print('app', a['id'], a['attributes'].get('name'), a['attributes'].get('primaryLocale'))
    return a['id']


# ------------------------------------------------------------------ bundle id
def bundle():
    have = call('GET', '/v1/bundleIds', params={'filter[identifier]': BUNDLE}) or {}
    for b in have.get('data', []):
        if b['attributes']['identifier'] == BUNDLE:
            print('bundle id exists', b['id']); return
    r = call('POST', '/v1/bundleIds', {'data': {'type': 'bundleIds', 'attributes': {'identifier': BUNDLE, 'name': 'Theory Ready UK', 'platform': 'IOS'}}})
    print('bundle id registered' if r else 'BUNDLE ID NOT REGISTERED (see error)', (r or {}).get('data', {}).get('id'))


# ------------------------------------------------------------------ products
LOCALES = ('en-GB', 'en-US', 'ar-SA', 'pl', 'ro')
D = ('All topics, tests and 3D hazard clips', 'All topics, tests and 3D hazard clips', 'كل المواضيع والامتحانات ومشاهد 3D', 'Wszystkie tematy, testy i klipy 3D', 'Toate temele, testele și clipurile 3D')
L = {  # product id: display names (max 30) and descriptions (max 45), one per locale
    'uk_premium_lifetime': (('Premium, pay once', 'Premium, pay once', 'Premium دفعة واحدة', 'Premium, płatność raz', 'Premium, plată unică'), D),
    'uk_premium_monthly': (('Premium monthly', 'Premium monthly', 'Premium شهري', 'Premium miesięcznie', 'Premium lunar'), D),
    'uk_premium_yearly': (('Premium yearly', 'Premium yearly', 'Premium سنوي', 'Premium rocznie', 'Premium anual'), D),
}
ONE_TIME = [('uk_premium_lifetime', 'NON_CONSUMABLE', '9.99')]
GROUP = ('Premium UK Theory', [('uk_premium_yearly', 'ONE_YEAR', '7.99', True), ('uk_premium_monthly', 'ONE_MONTH', '3.99', True)])
BASE = 'GBR'


def products():
    app = the_app()
    territories = [t['id'] for t in pages('/v1/territories')]
    existing = {i['attributes']['productId']: i['id'] for i in pages(f'/v1/apps/{app}/inAppPurchasesV2')}
    for pid, kind, price in ONE_TIME:
        if pid in existing: print('exists', pid); continue
        r = call('POST', '/v2/inAppPurchases', {'data': {'type': 'inAppPurchases', 'attributes': {
            'name': L[pid][0][1], 'productId': pid, 'inAppPurchaseType': kind, 'familySharable': False},
            'relationships': {'app': rel('apps', app)}}})
        if not r: continue
        iid = r['data']['id']
        for i, loc in enumerate(LOCALES):
            call('POST', '/v1/inAppPurchaseLocalizations', {'data': {'type': 'inAppPurchaseLocalizations', 'attributes': {
                'locale': loc, 'name': L[pid][0][i][:30], 'description': L[pid][1][i][:45]},
                'relationships': {'inAppPurchaseV2': rel('inAppPurchases', iid)}}})
        pts = pages(f'/v2/inAppPurchases/{iid}/pricePoints', {'filter[territory]': BASE})
        pp = next((p['id'] for p in pts if p['attributes']['customerPrice'] == price), None)
        if pp:
            call('POST', '/v1/inAppPurchasePriceSchedules', {'data': {'type': 'inAppPurchasePriceSchedules', 'relationships': {
                'inAppPurchase': rel('inAppPurchases', iid), 'baseTerritory': rel('territories', BASE),
                'manualPrices': {'data': [{'type': 'inAppPurchasePrices', 'id': '${p1}'}]}}},
                'included': [{'type': 'inAppPurchasePrices', 'id': '${p1}', 'attributes': {'startDate': None},
                              'relationships': {'inAppPurchasePricePoint': rel('inAppPurchasePricePoints', pp)}}]})
        else: print('no price point', pid, price)
        call('POST', '/v1/inAppPurchaseAvailabilities', {'data': {'type': 'inAppPurchaseAvailabilities', 'attributes': {'availableInNewTerritories': True},
            'relationships': {'inAppPurchase': rel('inAppPurchases', iid),
                              'availableTerritories': {'data': [{'type': 'territories', 'id': t} for t in territories]}}}})
        print('created', pid, kind, price)

    gname, subs = GROUP
    groups = {g['attributes']['referenceName']: g['id'] for g in pages(f'/v1/apps/{app}/subscriptionGroups')}
    gid = groups.get(gname)
    if not gid:
        r = call('POST', '/v1/subscriptionGroups', {'data': {'type': 'subscriptionGroups', 'attributes': {'referenceName': gname},
                 'relationships': {'app': rel('apps', app)}}})
        if not r: return
        gid = r['data']['id']
        for loc in LOCALES:
            call('POST', '/v1/subscriptionGroupLocalizations', {'data': {'type': 'subscriptionGroupLocalizations', 'attributes': {'locale': loc, 'name': 'Premium'},
                 'relationships': {'subscriptionGroup': rel('subscriptionGroups', gid)}}})
    have = {s['attributes']['productId'] for s in pages(f'/v1/subscriptionGroups/{gid}/subscriptions')}
    for level, (pid, period, price, trial) in enumerate(subs, 1):
        if pid in have: print('exists', pid); continue
        r = call('POST', '/v1/subscriptions', {'data': {'type': 'subscriptions', 'attributes': {
            'name': L[pid][0][1], 'productId': pid, 'subscriptionPeriod': period, 'groupLevel': level, 'familySharable': False},
            'relationships': {'group': rel('subscriptionGroups', gid)}}})
        if not r: continue
        sid = r['data']['id']
        for i, loc in enumerate(LOCALES):
            call('POST', '/v1/subscriptionLocalizations', {'data': {'type': 'subscriptionLocalizations', 'attributes': {
                'locale': loc, 'name': L[pid][0][i][:30], 'description': L[pid][1][i][:45]},
                'relationships': {'subscription': rel('subscriptions', sid)}}})
        call('POST', '/v1/subscriptionAvailabilities', {'data': {'type': 'subscriptionAvailabilities', 'attributes': {'availableInNewTerritories': True},
            'relationships': {'subscription': rel('subscriptions', sid),
                              'availableTerritories': {'data': [{'type': 'territories', 'id': t} for t in territories]}}}})
        pts = pages(f'/v1/subscriptions/{sid}/pricePoints', {'filter[territory]': BASE})
        base = next((p['id'] for p in pts if p['attributes']['customerPrice'] == price), None)
        if not base: print('no price point', pid, price); continue
        eq = call('GET', f'/v1/subscriptionPricePoints/{base}/equalizations', params={'include': 'territory', 'limit': 200}) or {}
        points = [(base, BASE)] + [(p['id'], p['relationships']['territory']['data']['id']) for p in eq.get('data', [])
                                    if (p.get('relationships') or {}).get('territory', {}).get('data')]
        nxt = (eq.get('links') or {}).get('next')
        while nxt:
            more = call('GET', nxt) or {}
            points += [(p['id'], p['relationships']['territory']['data']['id']) for p in more.get('data', [])
                       if (p.get('relationships') or {}).get('territory', {}).get('data')]
            nxt = (more.get('links') or {}).get('next')
        for ppid, terr in points:
            call('POST', '/v1/subscriptionPrices', {'data': {'type': 'subscriptionPrices', 'attributes': {'startDate': None, 'preserveCurrentPrice': False},
                'relationships': {'subscription': rel('subscriptions', sid), 'subscriptionPricePoint': rel('subscriptionPricePoints', ppid),
                                  'territory': rel('territories', terr)}}}, quiet=True)
        if trial:
            for _, terr in points:
                call('POST', '/v1/subscriptionIntroductoryOffers', {'data': {'type': 'subscriptionIntroductoryOffers', 'attributes': {
                    'duration': 'THREE_DAYS', 'offerMode': 'FREE_TRIAL', 'numberOfPeriods': 1},
                    'relationships': {'subscription': rel('subscriptions', sid), 'territory': rel('territories', terr)}}}, quiet=True)
        print('created', pid, period, price, 'territories', len(points), 'trial' if trial else '')


# ------------------------------------------------------------------ store page + submission
META = json.load(open(os.path.join(STORE, 'appstore.json'), encoding='utf-8'))
MAIN = 'en-GB'
NOTES = """Theory Ready UK is a study app for the UK car theory test.
No account or login is needed: open the app, choose a language, then use Study, Theory test simulator, Hazard perception and the other tiles.
All questions, pictures, lessons, explanations and 3D clips were made for this app. They are not DVSA questions or clips, and the app says on the store page, on the home screen and in Settings > About that it is independent and not made, approved or endorsed by the DVSA or the UK Government.
What is specific to this app: a hazard perception trainer that builds every clip live in 3D (14 kinds of hazard, scored 5 to 1, replay with the scoring window, 14-clip mock test with a pass mark of 44/75), the 50-question / 57-minute test with three questions about a silent video, 280 own questions, 19 lessons and a 3D driving mode on the left side of the road.
Hazard perception: tap the picture when a hazard starts to develop.
Translations: English and Arabic interface texts are bundled; other languages are machine-translated on the device with Google ML Kit (the language model downloads once, then it works offline).
In-app purchases: Premium pay-once (non-consumable), a monthly and a yearly subscription with a 3-day free trial for new subscribers. Restore purchases is on the purchase screen, which also shows price, length, renewal terms and links to the Terms of Use (Apple standard EULA) and the Privacy Policy.
The app has no ads and no tracking.
Contact: memo32milano@gmail.com"""


def store():
    app = the_app()
    call('PATCH', f'/v1/apps/{app}', {'data': {'type': 'apps', 'id': app, 'attributes': {'contentRightsDeclaration': 'DOES_NOT_USE_THIRD_PARTY_CONTENT'}}})
    infos = pages(f'/v1/apps/{app}/appInfos')
    info = next((i for i in infos if i['attributes'].get('appStoreState') not in ('READY_FOR_SALE', 'REPLACED_WITH_NEW_INFO')), infos[0])
    call('PATCH', f"/v1/appInfos/{info['id']}", {'data': {'type': 'appInfos', 'id': info['id'],
         'relationships': {'primaryCategory': rel('appCategories', 'EDUCATION'), 'secondaryCategory': rel('appCategories', 'REFERENCE')}}})
    ard = call('GET', f"/v1/appInfos/{info['id']}/ageRatingDeclaration")
    if ard and ard.get('data'):
        STR = {'alcoholTobaccoOrDrugUseOrReferences', 'contests', 'gamblingSimulated', 'gunsOrOtherWeapons', 'horrorOrFearThemes',
               'matureOrSuggestiveThemes', 'medicalOrTreatmentInformation', 'profanityOrCrudeHumor', 'sexualContentGraphicAndNudity',
               'sexualContentOrNudity', 'violenceCartoonOrFantasy', 'violenceRealistic', 'violenceRealisticProlongedGraphicOrSadistic'}
        SKIP = {'kidsAgeBand', 'ageRatingOverride', 'ageRatingOverrideV2', 'koreaAgeRatingOverride', 'developerAgeRatingInfoUrl', 'gracRatingClassificationNumber'}
        new = {}
        for k, v in ard['data']['attributes'].items():
            if k in SKIP: continue
            new[k] = 'NONE' if k in STR or (isinstance(v, str) and v) else False
            if k == 'alcoholTobaccoOrDrugUseOrReferences': new[k] = 'INFREQUENT_OR_MILD'   # safety questions about alcohol and drugs
        url = f"/v1/ageRatingDeclarations/{ard['data']['id']}"
        res = None
        for attempt in range(6):
            res = requests.patch(API + url, data=json.dumps({'data': {'type': 'ageRatingDeclarations', 'id': ard['data']['id'], 'attributes': new}}),
                                 headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
            if res.ok: break
            fixed = False
            for e in res.json().get('errors', []):
                ptr = (e.get('source') or {}).get('pointer', '').split('/')[-1]; det = e.get('detail', '')
                if ptr in new:
                    if 'Expected a BOOLEAN' in det: new[ptr] = False
                    elif 'Expected a STRING' in det: new[ptr] = 'NONE'
                    else: new.pop(ptr)
                    fixed = True
            if not fixed: break
        print('age rating', 'ok' if res.ok else 'FAILED ' + res.text[:400])
        if not res.ok: PROBLEMS.append('age rating: ' + res.text[:300])
    have = {l['attributes']['locale']: l for l in pages(f"/v1/appInfos/{info['id']}/appInfoLocalizations")}
    main_name = (have.get(MAIN) or {}).get('attributes', {}).get('name') or META[MAIN]['name']
    for loc, m in META.items():
        attrs = {'privacyPolicyUrl': PRIVACY}
        if loc != MAIN: attrs['name'] = m['name']
        if m.get('subtitle'): attrs['subtitle'] = m['subtitle']
        if loc in have:
            r = call('PATCH', f"/v1/appInfoLocalizations/{have[loc]['id']}", {'data': {'type': 'appInfoLocalizations', 'id': have[loc]['id'], 'attributes': attrs}}, quiet=True)
        else:
            r = call('POST', '/v1/appInfoLocalizations', {'data': {'type': 'appInfoLocalizations', 'attributes': dict(attrs, locale=loc),
                     'relationships': {'appInfo': rel('appInfos', info['id'])}}}, quiet=True)
        if not r and loc != MAIN:   # a localized name already taken: use the main name there
            attrs['name'] = main_name
            if loc in have: call('PATCH', f"/v1/appInfoLocalizations/{have[loc]['id']}", {'data': {'type': 'appInfoLocalizations', 'id': have[loc]['id'], 'attributes': attrs}})
            else: call('POST', '/v1/appInfoLocalizations', {'data': {'type': 'appInfoLocalizations', 'attributes': dict(attrs, locale=loc), 'relationships': {'appInfo': rel('appInfos', info['id'])}}})
    print('app info localizations', list(META))

    pts = pages(f'/v1/apps/{app}/appPricePoints', {'filter[territory]': 'USA'})
    free = next((p['id'] for p in pts if float(p['attributes']['customerPrice']) == 0), None)
    if free:
        call('POST', '/v1/appPriceSchedules', {'data': {'type': 'appPriceSchedules', 'relationships': {
            'app': rel('apps', app), 'baseTerritory': rel('territories', 'USA'),
            'manualPrices': {'data': [{'type': 'appPrices', 'id': '${p0}'}]}}},
            'included': [{'type': 'appPrices', 'id': '${p0}', 'attributes': {'startDate': None},
                          'relationships': {'appPricePoint': rel('appPricePoints', free)}}]}, quiet=True)
    # China mainland needs a security assessment and an AIGC filing before App Review accepts the app: left out
    terr = [t['id'] for t in pages('/v1/territories')]   # Apple wants every territory listed; China is listed as not available
    inc = [{'type': 'territoryAvailabilities', 'id': f'${{t{i}}}', 'attributes': {'available': t not in ('CHN', 'VNM')},
            'relationships': {'territory': rel('territories', t)}} for i, t in enumerate(terr)]
    call('POST', '/v2/appAvailabilities', {'data': {'type': 'appAvailabilities', 'attributes': {'availableInNewTerritories': True},
         'relationships': {'app': rel('apps', app), 'territoryAvailabilities': {'data': [{'type': 'territoryAvailabilities', 'id': x['id']} for x in inc]}}},
         'included': inc}, quiet=True)
    print('price free, territories', len(terr))

    vers = pages(f'/v1/apps/{app}/appStoreVersions', {'filter[platform]': 'IOS'})
    ver = next((v for v in vers if v['attributes']['appStoreState'] in ('PREPARE_FOR_SUBMISSION', 'READY_FOR_REVIEW', 'DEVELOPER_REJECTED', 'REJECTED', 'METADATA_REJECTED')), None)
    if not ver:
        print('no editable version, states:', [(v['attributes']['versionString'], v['attributes']['appStoreState']) for v in vers]); return
    vid = ver['id']
    call('PATCH', f'/v1/appStoreVersions/{vid}', {'data': {'type': 'appStoreVersions', 'id': vid, 'attributes': {
         'versionString': VERSION, 'copyright': '2026 Venti Studios', 'releaseType': 'AFTER_APPROVAL'}}})
    vlocs = {l['attributes']['locale']: l for l in pages(f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')}
    for loc, m in META.items():
        attrs = {'description': m['description'], 'supportUrl': SUPPORT, 'marketingUrl': SUPPORT, 'keywords': m['keywords'], 'promotionalText': m['promo']}
        if loc in vlocs:
            call('PATCH', f"/v1/appStoreVersionLocalizations/{vlocs[loc]['id']}", {'data': {'type': 'appStoreVersionLocalizations', 'id': vlocs[loc]['id'], 'attributes': attrs}})
        else:
            r = call('POST', '/v1/appStoreVersionLocalizations', {'data': {'type': 'appStoreVersionLocalizations', 'attributes': dict(attrs, locale=loc),
                     'relationships': {'appStoreVersion': rel('appStoreVersions', vid)}}})
            if r: vlocs[loc] = r['data']
    print('version texts', list(vlocs))

    # screenshots: one set per language (de: German screens, ar: Arabic screens, the others: German)
    for loc, folder in ((MAIN, 'en'), ('en-US', 'en'), ('pl', 'en'), ('ro', 'en'), ('ar-SA', 'ar')):
        shots = sorted(glob.glob(os.path.join(STORE, 'shots', folder, '*.png')))
        if not shots or loc not in vlocs: continue
        lid = vlocs[loc]['id']
        sets = pages(f'/v1/appStoreVersionLocalizations/{lid}/appScreenshotSets')
        s = next((x for x in sets if x['attributes']['screenshotDisplayType'] == 'APP_IPHONE_67'), None)
        if s:
            for old in pages(f"/v1/appScreenshotSets/{s['id']}/appScreenshots"): call('DELETE', f"/v1/appScreenshots/{old['id']}")
        else:
            s = (call('POST', '/v1/appScreenshotSets', {'data': {'type': 'appScreenshotSets', 'attributes': {'screenshotDisplayType': 'APP_IPHONE_67'},
                      'relationships': {'appStoreVersionLocalization': rel('appStoreVersionLocalizations', lid)}}}) or {}).get('data')
        if not s: continue
        for p in shots:
            upload_file('/v1/appScreenshots', lambda n, sz: {'data': {'type': 'appScreenshots', 'attributes': {'fileName': n, 'fileSize': sz},
                        'relationships': {'appScreenshotSet': rel('appScreenshotSets', s['id'])}}}, p)
        print('screenshots', loc, len(shots))

    contact = None
    for other in pages('/v1/apps'):
        if other['id'] == app: continue
        for v in pages(f"/v1/apps/{other['id']}/appStoreVersions", {'limit': 5}):
            d = call('GET', f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail", ok404=True, quiet=True)
            if d and d.get('data') and d['data']['attributes'].get('contactPhone'):
                contact = d['data']['attributes']; break
        if contact: break
    attrs = {'demoAccountRequired': False, 'notes': NOTES}
    if contact:
        for k in ('contactFirstName', 'contactLastName', 'contactPhone', 'contactEmail'): attrs[k] = contact.get(k)
    cur = call('GET', f'/v1/appStoreVersions/{vid}/appStoreReviewDetail', ok404=True, quiet=True)
    if cur and cur.get('data'):
        call('PATCH', f"/v1/appStoreReviewDetails/{cur['data']['id']}", {'data': {'type': 'appStoreReviewDetails', 'id': cur['data']['id'], 'attributes': attrs}})
    else:
        call('POST', '/v1/appStoreReviewDetails', {'data': {'type': 'appStoreReviewDetails', 'attributes': attrs,
             'relationships': {'appStoreVersion': rel('appStoreVersions', vid)}}})
    print('review details', 'contact copied' if contact else 'NO CONTACT FOUND')

    pay = os.path.join(STORE, 'review', 'paywall.png')
    iaps = [i for i in pages(f'/v1/apps/{app}/inAppPurchasesV2') if i['attributes']['productId'].startswith('uk_')]
    for i in iaps:
        iid = i['id']
        call('PATCH', f'/v2/inAppPurchases/{iid}', {'data': {'type': 'inAppPurchases', 'id': iid, 'attributes': {
             'reviewNote': 'Shown on the Premium screen (home > Premium button, or Settings > Premium). Unlocks the content as described.'}}})
        if os.path.exists(pay) and not has_data(call('GET', f'/v2/inAppPurchases/{iid}/appStoreReviewScreenshot', ok404=True, quiet=True)):
            upload_file('/v1/inAppPurchaseAppStoreReviewScreenshots', lambda n, sz: {'data': {'type': 'inAppPurchaseAppStoreReviewScreenshots',
                        'attributes': {'fileName': n, 'fileSize': sz}, 'relationships': {'inAppPurchaseV2': rel('inAppPurchases', iid)}}}, pay)
    subs = []
    for g in pages(f'/v1/apps/{app}/subscriptionGroups'):
        for sub in pages(f"/v1/subscriptionGroups/{g['id']}/subscriptions"):
            subs.append(sub); sid = sub['id']
            call('PATCH', f'/v1/subscriptions/{sid}', {'data': {'type': 'subscriptions', 'id': sid, 'attributes': {
                 'reviewNote': 'Premium screen: home > Premium button. Auto-renewing; 3-day free trial for new subscribers.'}}})
            if os.path.exists(pay) and not has_data(call('GET', f'/v1/subscriptions/{sid}/appStoreReviewScreenshot', ok404=True, quiet=True)):
                upload_file('/v1/subscriptionAppStoreReviewScreenshots', lambda n, sz: {'data': {'type': 'subscriptionAppStoreReviewScreenshots',
                            'attributes': {'fileName': n, 'fileSize': sz}, 'relationships': {'subscription': rel('subscriptions', sid)}}}, pay)
    print('purchases', [i['attributes']['productId'] + ':' + i['attributes'].get('state', '') for i in iaps],
          'subscriptions', [s['attributes']['productId'] + ':' + s['attributes'].get('state', '') for s in subs])

    if '--no-build' in ARGS:
        print('build and submission skipped (--no-build)'); return

    # a fresh review screenshot needs a moment before the purchases leave MISSING_METADATA
    def fresh():
        a = [i for i in pages(f'/v1/apps/{app}/inAppPurchasesV2') if i['attributes']['productId'].startswith('uk_')]
        b = [s for g in pages(f'/v1/apps/{app}/subscriptionGroups') for s in pages(f"/v1/subscriptionGroups/{g['id']}/subscriptions")]
        return a, b
    for t in range(20):
        iaps, subs = fresh()
        missing = [x['attributes']['productId'] for x in iaps + subs if x['attributes'].get('state') == 'MISSING_METADATA']
        if not missing: break
        print('waiting, still MISSING_METADATA:', missing); time.sleep(20)
    print('purchases now', [x['attributes']['productId'] + ':' + x['attributes'].get('state', '') for x in iaps + subs])
    want = next((a.split('=', 1)[1] for a in ARGS if a.startswith('--build=')), None)
    build = None
    for t in range(60):
        bs = pages('/v1/builds', {'filter[app]': app, 'sort': '-uploadedDate', 'limit': 20})
        cand = [b for b in bs if (not want or b['attributes']['version'] == want)]
        if cand:
            b = cand[0]; st = b['attributes']['processingState']
            print('build', b['attributes']['version'], st)
            if st == 'VALID': build = b; break
            if st in ('FAILED', 'INVALID'): print('BUILD INVALID: check the e-mail from Apple'); return
        time.sleep(30)
    if not build: print('build not ready'); return
    call('PATCH', f"/v1/builds/{build['id']}", {'data': {'type': 'builds', 'id': build['id'], 'attributes': {'usesNonExemptEncryption': False}}}, quiet=True)
    call('PATCH', f'/v1/appStoreVersions/{vid}/relationships/build', {'data': {'type': 'builds', 'id': build['id']}})
    print('build attached', build['attributes']['version'])
    if '--no-submit' in ARGS:
        print('not submitting (--no-submit)'); return

    failed = []
    for i in iaps:
        if i['attributes'].get('state') in ('WAITING_FOR_REVIEW', 'IN_REVIEW', 'APPROVED'): continue
        if call('POST', '/v1/inAppPurchaseSubmissions', {'data': {'type': 'inAppPurchaseSubmissions', 'relationships': {'inAppPurchaseV2': rel('inAppPurchases', i['id'])}}}, quiet=True) is None \
                and 'already' not in (PROBLEMS[-1] if PROBLEMS else ''): failed.append(i['attributes']['productId'])
    for sub in subs:
        if sub['attributes'].get('state') in ('WAITING_FOR_REVIEW', 'IN_REVIEW', 'APPROVED'): continue
        if call('POST', '/v1/subscriptionSubmissions', {'data': {'type': 'subscriptionSubmissions', 'relationships': {'subscription': rel('subscriptions', sub['id'])}}}, quiet=True) is None \
                and 'already' not in (PROBLEMS[-1] if PROBLEMS else ''): failed.append(sub['attributes']['productId'])
    if failed and '--force' not in ARGS:
        print('NOT SUBMITTED: purchases not attached', failed)
        print('The first purchases of an app go with its first version, and the API cannot do that: in App Store Connect press '
              '"Add for Review" on the version, then on every purchase, on the subscription group and on its subscription '
              '(choose the draft iOS submission), then "Submit for Review" in the draft.')
        return
    open_subs = [s for s in pages(f'/v1/apps/{app}/reviewSubmissions', {'filter[platform]': 'IOS'}) if s['attributes']['state'] in ('READY_FOR_REVIEW', 'UNRESOLVED_ISSUES')]
    rs = open_subs[0] if open_subs else (call('POST', '/v1/reviewSubmissions', {'data': {'type': 'reviewSubmissions', 'attributes': {'platform': 'IOS'},
                                                                                    'relationships': {'app': rel('apps', app)}}}) or {}).get('data')
    if not rs: print('could not create review submission'); return
    call('POST', '/v1/reviewSubmissionItems', {'data': {'type': 'reviewSubmissionItems', 'relationships': {
         'reviewSubmission': rel('reviewSubmissions', rs['id']), 'appStoreVersion': rel('appStoreVersions', vid)}}}, quiet=True)
    r = call('PATCH', f"/v1/reviewSubmissions/{rs['id']}", {'data': {'type': 'reviewSubmissions', 'id': rs['id'], 'attributes': {'submitted': True}}})
    print('SUBMITTED FOR REVIEW' if r else 'SUBMISSION FAILED (see errors above)')


def status():
    b = call('GET', '/v1/bundleIds', params={'filter[identifier]': BUNDLE}) or {}
    print('bundle ids', [(x['id'], x['attributes']['identifier']) for x in b.get('data', [])])
    app = the_app(required=False)
    if not app: print('no app record yet'); return
    print('iaps', [(i['attributes']['productId'], i['attributes'].get('state')) for i in pages(f'/v1/apps/{app}/inAppPurchasesV2')])
    for g in pages(f'/v1/apps/{app}/subscriptionGroups'):
        print('group', g['attributes']['referenceName'], [(s['attributes']['productId'], s['attributes'].get('state')) for s in pages(f"/v1/subscriptionGroups/{g['id']}/subscriptions")])
    print('versions', [(v['attributes']['versionString'], v['attributes']['appStoreState']) for v in pages(f'/v1/apps/{app}/appStoreVersions')])
    print('builds', [(x['attributes']['version'], x['attributes']['processingState']) for x in pages('/v1/builds', {'filter[app]': app, 'sort': '-uploadedDate', 'limit': 10})[:10]])
    for s in pages(f'/v1/apps/{app}/reviewSubmissions', {'filter[platform]': 'IOS'}):
        print('review submission', s['id'], s['attributes'].get('state'), s['attributes'].get('submittedDate'))


if __name__ == '__main__':
    try:
        {'status': status, 'bundle': bundle, 'products': products, 'store': store}[sys.argv[1] if len(sys.argv) > 1 else 'status']()
    finally:
        print('\n==== problems ({}) ===='.format(len(PROBLEMS)))
        for p in PROBLEMS: print('-', p[:3000])
