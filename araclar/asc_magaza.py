# Tulpar: App Store Connect mağaza sayfasını API ile doldurur (CI'da çalışır).
# Kaynak: Kurt Yolu araclar/asc_metadata.py. İNCELEMEYE GÖNDERMEZ; son "Gönder" Emre'nin.
import jwt, time, json, os, hashlib, urllib.request, urllib.error, glob
KID=os.environ['ASC_KEY_ID']; ISS=os.environ['ASC_ISSUER_ID']; BUNDLE='com.anduv.tulpar'
KEY=open(os.path.expanduser(f'~/private_keys/AuthKey_{KID}.p8')).read()
GIZLILIK=os.environ.get('GIZLILIK_URL') or 'https://emreanduv.github.io/tulpar/gizlilik.html'
DESTEK=os.environ.get('DESTEK_URL') or 'https://emreanduv.github.io/tulpar/'
SURUM=os.environ.get('SURUM') or '1.1.0'
RAPOR=open('/tmp/rapor.txt','w')
def tok(): return jwt.encode({'iss':ISS,'exp':int(time.time())+900,'aud':'appstoreconnect-v1'},KEY,algorithm='ES256',headers={'kid':KID})
def api(method,path,body=None):
    url=path if path.startswith('http') else 'https://api.appstoreconnect.apple.com/'+path
    r=urllib.request.Request(url,method=method,data=json.dumps(body).encode() if body is not None else None,
        headers={'Authorization':'Bearer '+tok(),'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as f:
            t=f.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        msg=e.read().decode()[:1500]
        print(f'::warning::{method} {path.split("?")[0]} -> {e.code} {msg}'); RAPOR.write(f'HATA {method} {path.split("?")[0]} -> {e.code} {msg}\n'); RAPOR.flush(); return None
def ok(s): print('::notice::'+s); RAPOR.write('OK '+s+'\n'); RAPOR.flush()
meta=json.load(open('store/asc-metadata.json',encoding='utf8'))
LOC=[k for k,v in meta.items() if isinstance(v,dict)]
app=api('GET',f'v1/apps?filter[bundleId]={BUNDLE}')['data'][0]; AID=app['id']; ok('app '+AID+' ana dil '+str(app['attributes'].get('primaryLocale')))
DUZENLENIR=('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED','INVALID_BINARY')
vers=api('GET',f'v1/apps/{AID}/appStoreVersions?filter[platform]=IOS')['data']
ok('sürümler: '+str([(x['attributes']['versionString'],x['attributes']['appStoreState']) for x in vers]))
if not [x for x in vers if x['attributes']['appStoreState'] in DUZENLENIR]:
    r=api('POST','v1/appStoreVersions',{'data':{'type':'appStoreVersions','attributes':{'platform':'IOS','versionString':SURUM},'relationships':{'app':{'data':{'type':'apps','id':AID}}}}})
    if r: ok('yeni sürüm açıldı '+SURUM)
    vers=api('GET',f'v1/apps/{AID}/appStoreVersions?filter[platform]=IOS')['data']
api('PATCH',f'v1/apps/{AID}',{'data':{'type':'apps','id':AID,'attributes':{'contentRightsDeclaration':'DOES_NOT_USE_THIRD_PARTY_CONTENT'}}})
# App bilgisi: kategori, ad, alt başlık, gizlilik
infos=api('GET',f'v1/apps/{AID}/appInfos')['data']
info=[i for i in infos if i['attributes'].get('appStoreState')!='READY_FOR_SALE'][0]; IID=info['id']
r=api('PATCH',f'v1/appInfos/{IID}',{'data':{'type':'appInfos','id':IID,'relationships':{
    'primaryCategory':{'data':{'type':'appCategories','id':'GAMES'}},
    'primarySubcategoryOne':{'data':{'type':'appCategories','id':'GAMES_ACTION'}},
    'primarySubcategoryTwo':{'data':{'type':'appCategories','id':'GAMES_ADVENTURE'}}}}})
if r is not None: ok('kategori: Oyun / Aksiyon, Macera')
locs={l['attributes']['locale']:l['id'] for l in api('GET',f'v1/appInfos/{IID}/appInfoLocalizations')['data']}
for loc in LOC:
    m=meta[loc]; attrs={'name':m['name'],'subtitle':m['subtitle'],'privacyPolicyUrl':GIZLILIK}
    if loc in locs: r=api('PATCH',f'v1/appInfoLocalizations/{locs[loc]}',{'data':{'type':'appInfoLocalizations','id':locs[loc],'attributes':attrs}})
    else: r=api('POST','v1/appInfoLocalizations',{'data':{'type':'appInfoLocalizations','attributes':{'locale':loc,**attrs},'relationships':{'appInfo':{'data':{'type':'appInfos','id':IID}}}}})
    if r is not None: ok(f'ad/alt başlık {loc}: {m["name"]}')
# Yaş derecelendirmesi: yalnız hafif çizgi film şiddeti (düşmana basmak)
ar=api('GET',f'v1/appInfos/{IID}/ageRatingDeclaration')
if ar:
    ARID=ar['data']['id']; cur=ar['data']['attributes']; new={}
    BOOL={'advertising','gambling','lootBox','messagingAndChat','parentalControls','ageAssurance','healthOrWellnessTopics','unrestrictedWebAccess','userGeneratedContent','socialMedia','socialMediaAgeRestricted','datingAndRelationships','sharedLocation'}
    ATLA={'ageRatingOverride','ageRatingOverrideV2','koreaAgeRatingOverride','kidsAgeBand','developerAgeRatingInfoUrl','gracRatingClassificationNumber'}
    for k in cur:
        if k in ATLA: continue
        new[k]=False if (k in BOOL or isinstance(cur[k],bool)) else 'NONE'
    new['violenceCartoonOrFantasy']='INFREQUENT_OR_MILD'
    r=api('PATCH',f'v1/ageRatingDeclarations/{ARID}',{'data':{'type':'ageRatingDeclarations','id':ARID,'attributes':new}})
    if r is not None: ok('yaş: hafif çizgi film şiddeti')
# Sürüm ve metinleri
v=[x for x in vers if x['attributes']['appStoreState'] in DUZENLENIR][0]; VID=v['id']
r=api('PATCH',f'v1/appStoreVersions/{VID}',{'data':{'type':'appStoreVersions','id':VID,'attributes':{'versionString':SURUM,'copyright':'2026 Mr. Anduv!','releaseType':'AFTER_APPROVAL'}}})
if r is not None: ok('sürüm '+SURUM)
yayinda=[x for x in vers if x['attributes']['appStoreState']=='READY_FOR_SALE']
vlocs={l['attributes']['locale']:l['id'] for l in api('GET',f'v1/appStoreVersions/{VID}/appStoreVersionLocalizations')['data']}
for loc in LOC:
    m=meta[loc]; attrs={'description':m['description'],'keywords':m['keywords'],'promotionalText':m['promo'],'supportUrl':DESTEK,'marketingUrl':DESTEK}
    if m.get('whatsNew') and yayinda: attrs['whatsNew']=m['whatsNew']
    if loc in vlocs: r=api('PATCH',f'v1/appStoreVersionLocalizations/{vlocs[loc]}',{'data':{'type':'appStoreVersionLocalizations','id':vlocs[loc],'attributes':attrs}})
    else:
        r=api('POST','v1/appStoreVersionLocalizations',{'data':{'type':'appStoreVersionLocalizations','attributes':{'locale':loc,**attrs},'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':VID}}}}})
        if r: vlocs[loc]=r['data']['id']
    if r is not None: ok(f'açıklama {loc}')
def yukle(locid,disp,files):
    sets=api('GET',f'v1/appStoreVersionLocalizations/{locid}/appScreenshotSets')['data']
    s=[x for x in sets if x['attributes']['screenshotDisplayType']==disp]
    if s:
        SID=s[0]['id']; eski=api('GET',f'v1/appScreenshotSets/{SID}/appScreenshots')['data']
        if eski and os.environ.get('GORSEL_YENILE')!='1': return 'zaten var (%d)'%len(eski)
        for e in eski: api('DELETE',f'v1/appScreenshots/{e["id"]}')
    else:
        r=api('POST','v1/appScreenshotSets',{'data':{'type':'appScreenshotSets','attributes':{'screenshotDisplayType':disp},'relationships':{'appStoreVersionLocalization':{'data':{'type':'appStoreVersionLocalizations','id':locid}}}}})
        if not r: return 'set hatası'
        SID=r['data']['id']
    n=0
    for f in files:
        b=open(f,'rb').read()
        r=api('POST','v1/appScreenshots',{'data':{'type':'appScreenshots','attributes':{'fileName':os.path.basename(f),'fileSize':len(b)},'relationships':{'appScreenshotSet':{'data':{'type':'appScreenshotSets','id':SID}}}}})
        if not r: continue
        sid=r['data']['id']
        for op in r['data']['attributes']['uploadOperations']:
            q=urllib.request.Request(op['url'],method=op['method'],data=b[op['offset']:op['offset']+op['length']],headers={h['name']:h['value'] for h in op['requestHeaders']})
            urllib.request.urlopen(q).read()
        api('PATCH',f'v1/appScreenshots/{sid}',{'data':{'type':'appScreenshots','id':sid,'attributes':{'uploaded':True,'sourceFileChecksum':hashlib.md5(b).hexdigest()}}})
        n+=1
    return f'{n} görsel'
for loc in LOC:
    lid=vlocs.get(loc)
    if not lid: continue
    # Açıklamalı tanıtım görselleri (store/tanitim/<cihaz>/<dil>) varsa onlar, yoksa eski ham ekran görüntüleri
    def sec(cihaz):
        d='en-US' if loc.startswith('en') else 'tr'
        g=sorted(glob.glob(f'store/tanitim/{cihaz}/{d}/*.png'))
        return g or sorted(glob.glob(f'store/screenshots-ios/{cihaz}/*.png'))
    ok(f'{loc} iPhone: '+yukle(lid,'APP_IPHONE_67',sec('iphone-6.9')))
    ok(f'{loc} iPad: '+yukle(lid,'APP_IPAD_PRO_3GEN_129',sec('ipad-13')))
# Fiyat 0 (kural G70: indir ücretsiz, devamı Tam Sürüm)
noktalar=[]; yol=f'v1/apps/{AID}/appPricePoints?filter[territory]=USA&limit=200'
while yol:
    pp=api('GET',yol)
    if not pp: break
    noktalar+=pp['data']; uy=[p for p in noktalar if float(p['attributes']['customerPrice'])==0]
    nx=(pp.get('links') or {}).get('next'); yol=None if uy or not nx else nx.split('https://api.appstoreconnect.apple.com/')[-1]
uy=[p for p in noktalar if float(p['attributes']['customerPrice'])==0]
if uy:
    r=api('POST','v1/appPriceSchedules',{'data':{'type':'appPriceSchedules','relationships':{
        'app':{'data':{'type':'apps','id':AID}},'baseTerritory':{'data':{'type':'territories','id':'USA'}},
        'manualPrices':{'data':[{'type':'appPrices','id':'${p0}'}]}}},
        'included':[{'type':'appPrices','id':'${p0}','attributes':{'startDate':None},'relationships':{'appPricePoint':{'data':{'type':'appPricePoints','id':uy[0]['id']}}}}]})
    if r is not None: ok('fiyat: ücretsiz')
# Satışta olduğu ülkeler: hepsi
ter=[]; yol='v1/territories?limit=200'
while yol:
    t=api('GET',yol)
    if not t: break
    ter+=[x['id'] for x in t['data']]
    nx=(t.get('links') or {}).get('next'); yol=nx.split('https://api.appstoreconnect.apple.com/')[-1] if nx else None
av=api('GET',f'v1/apps/{AID}/appAvailabilityV2')
if av and av.get('data'):
    t=api('GET',f'v2/appAvailabilities/{av["data"]["id"]}/territoryAvailabilities?limit=200&include=territory')
    # Çin ana karası: oyunlar devlet onay numarası (ISBN) ve güvenlik değerlendirmesi olmadan satılamaz; dışarıda tutulur
    HARIC=set((os.environ.get('HARIC') or 'CHN').split(','))
    for x in (t or {}).get('data',[]):
        tid=((x.get('relationships') or {}).get('territory') or {}).get('data',{}).get('id')
        if tid in HARIC and x['attributes'].get('available'):
            r=api('PATCH',f'v1/territoryAvailabilities/{x["id"]}',{'data':{'type':'territoryAvailabilities','id':x['id'],'attributes':{'available':False}}})
            if r is not None: ok('satıştan çıkarıldı: '+tid); x['attributes']['available']=False
    if t: ok('satışta ülke: %d / %d'%(sum(1 for x in t['data'] if x['attributes'].get('available')),len(t['data'])))
else:
    inc=[{'type':'territoryAvailabilities','id':'${t%d}'%i,'attributes':{'available':True},'relationships':{'territory':{'data':{'type':'territories','id':tid}}}} for i,tid in enumerate(ter)]
    r=api('POST','v2/appAvailabilities',{'data':{'type':'appAvailabilities','attributes':{'availableInNewTerritories':True},'relationships':{
        'app':{'data':{'type':'apps','id':AID}},'territoryAvailabilities':{'data':[{'type':'territoryAvailabilities','id':x['id']} for x in inc]}}},'included':inc})
    if r is not None: ok('bütün ülkelerde satışa açıldı: %d'%len(ter))
# İnceleme bilgisi (iletişim Malazgirt ile aynı)
ESKI='6822718671'; src=None
for x in (api('GET',f'v1/apps/{ESKI}/appStoreVersions?limit=5') or {}).get('data',[]):
    d=api('GET',f'v1/appStoreVersions/{x["id"]}/appStoreReviewDetail')
    if d and d.get('data'): src=d['data']['attributes']; break
if src:
    attrs={k:src.get(k) for k in ('contactFirstName','contactLastName','contactPhone','contactEmail')}
    attrs.update({'demoAccountRequired':False,'notes':meta['inceleme_notu']})
    d=api('GET',f'v1/appStoreVersions/{VID}/appStoreReviewDetail')
    if d and d.get('data'): r=api('PATCH',f'v1/appStoreReviewDetails/{d["data"]["id"]}',{'data':{'type':'appStoreReviewDetails','id':d['data']['id'],'attributes':attrs}})
    else: r=api('POST','v1/appStoreReviewDetails',{'data':{'type':'appStoreReviewDetails','attributes':attrs,'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':VID}}}}})
    if r is not None: ok('inceleme notu ve iletişim')
# Build: istenen sürümün en yeni geçerli build'i
bl=api('GET',f'v1/builds?filter[app]={AID}&filter[preReleaseVersion.version]={SURUM}&sort=-uploadedDate&limit=5')
gec=[b for b in (bl or {}).get('data',[]) if b['attributes']['processingState']=='VALID']
if gec:
    b=gec[0]; r=api('PATCH',f'v1/appStoreVersions/{VID}/relationships/build',{'data':{'type':'builds','id':b['id']}})
    if r is not None: ok('build %s sürüme bağlandı'%b['attributes']['version'])
else: ok('geçerli build yok (%s)'%[(b['attributes']['version'],b['attributes']['processingState']) for b in (bl or {}).get('data',[])])
print('bitti')
