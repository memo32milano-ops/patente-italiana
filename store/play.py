"""Glow Gates on Google Play. Steps in store_go.txt: status listing products upload"""
import os,sys,json,glob
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from texts import T,PRODUCTS,LANGS
PKG='com.memo.glowgates'; H=os.path.dirname(os.path.abspath(__file__))
c=service_account.Credentials.from_service_account_info(json.loads(os.environ['PLAY_JSON']),scopes=['https://www.googleapis.com/auth/androidpublisher'])
AP=build('androidpublisher','v3',credentials=c,cache_discovery=False); E=AP.edits(); M=AP.monetization(); bad=[]
NOTES=[{'language':v[0],'text':n} for v,n in zip(T.values(),['First release: 300 levels, endless mode and a daily puzzle.','Primera versión: 300 niveles, modo sin fin y un puzle diario.','Primeira versão: 300 níveis, modo infinito e desafio diário.','Première version : 300 niveaux, mode sans fin et énigme du jour.','Erste Version: 300 Level, Endlosmodus und tägliches Rätsel.','Prima versione: 300 livelli, modalità infinita e rompicapo del giorno.','İlk sürüm: 300 seviye, sonsuz mod ve günlük bulmaca.','Первая версия: 300 уровней, бесконечный режим и головоломка дня.'])]
def new(): return E.insert(packageName=PKG,body={}).execute()['id']
def commit(e):
    try: E.commit(packageName=PKG,editId=e,changesNotSentForReview=True).execute()
    except HttpError as x:
        if 'must not be set' not in str(x): raise
        E.commit(packageName=PKG,editId=e).execute()
    print('committed')
def status():
    e=new(); print(E.details().get(packageName=PKG,editId=e).execute())
    for t in E.tracks().list(packageName=PKG,editId=e).execute().get('tracks',[]): print(t['track'],json.dumps(t.get('releases',[]))[:300])
    print('languages',[l['language'] for l in E.listings().list(packageName=PKG,editId=e).execute().get('listings',[])]); E.delete(packageName=PKG,editId=e).execute()
    for p in M.onetimeproducts().list(packageName=PKG).execute().get('oneTimeProducts',[]): print(p['productId'],[(o.get('purchaseOptionId'),o.get('state')) for o in p.get('purchaseOptions',[])])
def listing():
    e=new()
    def put(l,k,fs,mime):
        E.images().deleteall(packageName=PKG,editId=e,language=l,imageType=k).execute()
        for f in fs: E.images().upload(packageName=PKG,editId=e,language=l,imageType=k,media_body=MediaFileUpload(f,mimetype=mime)).execute()
    for k,v in T.items():
        E.listings().update(packageName=PKG,editId=e,language=v[0],body={'language':v[0],'title':v[2],'shortDescription':v[3],'fullDescription':v[7]}).execute()
        put(v[0],'phoneScreenshots',sorted(glob.glob(f'{H}/shots/play/{k}/*.jpg')),'image/jpeg'); print('listing',v[0])
    put('en-US','icon',[H+'/icon512.png'],'image/png'); put('en-US','featureGraphic',[H+'/feature.jpg'],'image/jpeg'); commit(e)
def money(x,cur):
    u=int(x); return {'currencyCode':cur,'units':str(u),'nanos':round((x-u)*1e9)}
def products():
    have={p['productId'] for p in M.onetimeproducts().list(packageName=PKG).execute().get('oneTimeProducts',[])}
    for pid,(eur,kind,names,desc) in PRODUCTS.items():
        if pid in have: print(pid,'exists'); continue
        try:
            conv=M.convertRegionPrices(packageName=PKG,body={'price':money(eur,'EUR')}).execute(); rv=conv['regionVersion']['version']; o=conv['convertedOtherRegionsPrice']
            reg=[{'regionCode':r,'price':v['price'],'availability':'AVAILABLE'} for r,v in conv['convertedRegionPrices'].items()]
            body={'packageName':PKG,'productId':pid,'listings':[{'languageCode':T[l][0],'title':n,'description':d} for l,n,d in zip(LANGS,names,desc)],
              'purchaseOptions':[{'purchaseOptionId':'buy','buyOption':{'legacyCompatible':True},'regionalPricingAndAvailabilityConfigs':reg,'newRegionsConfig':{'availability':'AVAILABLE','usdPrice':o['usdPrice'],'eurPrice':o['eurPrice']}}]}
            M.onetimeproducts().patch(packageName=PKG,productId=pid,body=body,allowMissing=True,updateMask='listings,purchaseOptions',regionsVersion_version=rv).execute()
            M.onetimeproducts().purchaseOptions().batchUpdateStates(packageName=PKG,productId=pid,body={'requests':[{'activatePurchaseOptionRequest':{'packageName':PKG,'productId':pid,'purchaseOptionId':'buy'}}]}).execute(); print('created',pid,eur)
        except HttpError as x: bad.append(pid); print(pid,str(x)[:900])
def upload():
    e=new(); vc=str(E.bundles().upload(packageName=PKG,editId=e,media_body=MediaFileUpload(glob.glob('aab/**/*.aab',recursive=True)[0],mimetype='application/octet-stream',resumable=True)).execute()['versionCode'])
    E.tracks().update(packageName=PKG,editId=e,track='production',body={'track':'production','releases':[{'name':'1.0.0 ('+vc+')','versionCodes':[vc],'status':'draft','releaseNotes':NOTES}]}).execute(); commit(e); print('uploaded',vc)
for s in sys.argv[1:]: print('=====',s); {'status':status,'listing':listing,'products':products,'upload':upload}[s]()
sys.exit(1 if bad else 0)
