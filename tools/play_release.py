"""Publish a new version on Google Play in one edit:
- uploads the signed AAB (path in AAB), puts it on TRACK (default production) with release notes in it/en/ar,
- replaces the phone screenshots of the default listing with real app screenshots (store/play/shots/*.jpg),
- commits and sends the changes for review (falls back to 'not sent for review' only if Google asks for it).
"""
import os, json, glob, sys
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

pkg = os.environ.get('PACKAGE', 'com.memo.patentemondo')
tracks = [t.strip() for t in os.environ.get('TRACK', 'production').split(',') if t.strip()]
aab = os.environ['AAB']
creds = service_account.Credentials.from_service_account_info(json.loads(os.environ['PLAY_JSON']), scopes=['https://www.googleapis.com/auth/androidpublisher'])
e = build('androidpublisher', 'v3', credentials=creds, cache_discovery=False).edits()
eid = e.insert(packageName=pkg, body={}).execute()['id']
details = e.details().get(packageName=pkg, editId=eid).execute()
default_lang = details.get('defaultLanguage', 'it-IT')
print('default language', default_lang)

b = e.bundles().upload(packageName=pkg, editId=eid, media_body=MediaFileUpload(aab, mimetype='application/octet-stream', resumable=True)).execute()
vc = b['versionCode']
print('bundle uploaded, versionCode', vc)

notes = [
    {'language': 'it-IT', 'text': "Nuovo piano di studio personale, prontezza all'esame più affidabile, modalità guida migliorata e correzioni."},
    {'language': 'en-US', 'text': "New personal study plan, more reliable exam readiness, improved driving mode and fixes."},
    {'language': 'ar', 'text': "خطة مذاكرة شخصية جديدة، ومؤشر استعداد أدق للامتحان، ووضع قيادة محسّن، وإصلاحات."},
]
listed = {l['language'] for l in e.listings().list(packageName=pkg, editId=eid).execute().get('listings', [])}
notes = [n for n in notes if n['language'] in listed or n['language'] == default_lang] or notes[:1]
for track in tracks:
    e.tracks().update(packageName=pkg, editId=eid, track=track, body={
        'track': track,
        'releases': [{'name': os.environ.get('VERSION_NAME', '1.2.0') + ' (' + str(vc) + ')', 'versionCodes': [str(vc)], 'status': 'completed', 'releaseNotes': notes}]}).execute()
print('tracks', tracks, 'release with', len(notes), 'notes')

shots = sorted(glob.glob('store/play/shots/*.jpg'))
if shots:
    e.images().deleteall(packageName=pkg, editId=eid, language=default_lang, imageType='phoneScreenshots').execute()
    for s in shots:
        e.images().upload(packageName=pkg, editId=eid, language=default_lang, imageType='phoneScreenshots', media_body=MediaFileUpload(s, mimetype='image/jpeg')).execute()
    print('screenshots', len(shots), 'for', default_lang)

try:
    r = e.commit(packageName=pkg, editId=eid).execute()
    print('COMMITTED AND SENT FOR REVIEW', r.get('id'))
except HttpError as err:
    msg = str(err)
    print('commit:', msg[:600])
    if 'changesNotSentForReview' in msg:
        r = e.commit(packageName=pkg, editId=eid, changesNotSentForReview=True).execute()
        print('COMMITTED, NOT SENT FOR REVIEW (press "Send changes for review" in Play Console)', r.get('id'))
    else:
        sys.exit(1)
