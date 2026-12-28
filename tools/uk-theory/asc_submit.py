"""Puts the app version and all its purchases in one review submission through the API and sends it.
  python3 asc_submit.py APP_ID BUILD [--go]      without --go it only shows what is there. Never sends a build other than BUILD, nor an incomplete list."""
import json, os, sys, time, jwt, requests
API = 'https://api.appstoreconnect.apple.com'; APP, BUILD = sys.argv[1:3]; GO = '--go' in sys.argv
def tok(): return jwt.encode({'iss': os.environ['ASC_ISSUER_ID'], 'iat': int(time.time()), 'exp': int(time.time()) + 900, 'aud': 'appstoreconnect-v1'}, os.environ['ASC_KEY_P8'], algorithm='ES256', headers={'kid': os.environ['ASC_KEY_ID']})
def call(m, u, body=None, **p):
    r = requests.request(m, API + u, params=p or None, json=body, headers={'Authorization': 'Bearer ' + tok()})
    if not r.ok:
        print(m, u, r.status_code, json.dumps(r.json().get('errors', r.text))[:900]); return None
    return r.json() if r.text else {}
def rel(t, i): return {'data': {'type': t, 'id': i}}
def lst(u, **p): return (call('GET', u, limit=50, **p) or {}).get('data', [])
v = next(x for x in lst(f'/v1/apps/{APP}/appStoreVersions') if x['attributes']['appStoreState'] in ('PREPARE_FOR_SUBMISSION', 'READY_FOR_REVIEW', 'DEVELOPER_REJECTED', 'REJECTED', 'METADATA_REJECTED'))
b = call('GET', f"/v1/appStoreVersions/{v['id']}/build")['data']; print('version', v['attributes']['versionString'], v['attributes']['appStoreState'], 'build', b['attributes']['version'])
assert b['attributes']['version'] == BUILD, 'another build is attached'
want = [('appStoreVersion', 'appStoreVersions', v['id'], 'app version')]
def newest(u, name):
    vs = lst(u); print(' ', name, [(x['id'], x['attributes'].get('state'), x['attributes'].get('version')) for x in vs]); return vs
OK = ('PREPARE_FOR_SUBMISSION', 'DEVELOPER_REJECTED', 'READY_FOR_REVIEW')
bad = []
def add(key, typ, u, name):
    c = [x for x in newest(u, name) if x['attributes'].get('state') in OK]
    want.append((key, typ, c[0]['id'], name)) if c else bad.append(name)
for i in lst(f'/v1/apps/{APP}/inAppPurchasesV2'): add('inAppPurchaseVersion', 'inAppPurchaseVersions', f"/v2/inAppPurchases/{i['id']}/versions", i['attributes']['productId'])
for g in lst(f'/v1/apps/{APP}/subscriptionGroups'):
    subs = lst(f"/v1/subscriptionGroups/{g['id']}/subscriptions")
    if not subs: continue
    add('subscriptionGroupVersion', 'subscriptionGroupVersions', f"/v1/subscriptionGroups/{g['id']}/versions", 'group')
    for s in subs: add('subscriptionVersion', 'subscriptionVersions', f"/v1/subscriptions/{s['id']}/versions", s['attributes']['productId'])
rs = lst(f'/v1/apps/{APP}/reviewSubmissions', **{'filter[platform]': 'IOS'})
print('submissions', [(x['id'], x['attributes']['state']) for x in rs]); print('want', [w[3] for w in want], 'without an open version', bad)
r = next((x for x in rs if x['attributes']['state'] == 'READY_FOR_REVIEW'), None)
INC = 'appStoreVersion,inAppPurchaseVersion,subscriptionVersion,subscriptionGroupVersion'
def items(): 
    out = set()
    for it in lst(f"/v1/reviewSubmissions/{r['id']}/items", include=INC):
        for k, x in it.get('relationships', {}).items():
            if x.get('data'): out.add(x['data']['id'])
    return out
if r: print('in the draft', items())
if '--take-out-version' in sys.argv:      # the page and the build can only change while the version is not in the draft
    for it in lst(f"/v1/reviewSubmissions/{r['id']}/items", include=INC):
        if (it['relationships'].get('appStoreVersion') or {}).get('data'): call('DELETE', f"/v1/reviewSubmissionItems/{it['id']}"); print('version taken out')
    time.sleep(8); print(call('GET', f"/v1/appStoreVersions/{v['id']}")['data']['attributes']['appStoreState']); sys.exit()
if not GO: sys.exit()
if bad: sys.exit('stopped: ' + str(bad))
if not r: r = call('POST', '/v1/reviewSubmissions', {'data': {'type': 'reviewSubmissions', 'attributes': {'platform': 'IOS'}, 'relationships': {'app': rel('apps', APP)}}})['data']
have = items()
for k, t, i, n in want:
    if i in have: print('already in', n); continue
    x = call('POST', '/v1/reviewSubmissionItems', {'data': {'type': 'reviewSubmissionItems', 'relationships': {'reviewSubmission': rel('reviewSubmissions', r['id']), k: rel(t, i)}}})
    print('added' if x else 'NOT added', n)
have = items(); miss = [n for _, _, i, n in want if i not in have]
if miss: sys.exit('not sent, missing: ' + str(miss))
x = call('PATCH', f"/v1/reviewSubmissions/{r['id']}", {'data': {'type': 'reviewSubmissions', 'id': r['id'], 'attributes': {'submitted': True}}})
print('SENT', x['data']['attributes'] if x else 'NO')
