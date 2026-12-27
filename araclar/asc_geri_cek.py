# İncelemede bekleyen başvuruyu geri çeker, taslaktaki öğeleri çıkarır (sürüm yeniden düzenlenebilir olur). Elle tetiklenir (ONAY=EVET). Göndermez.
import jwt, time, json, os, urllib.request, urllib.error
KID=os.environ['ASC_KEY_ID']; ISS=os.environ['ASC_ISSUER_ID'];
KEY=open(os.path.expanduser(f'~/private_keys/AuthKey_{KID}.p8')).read()
out=[]
def api(m,p,b=None):
    t=jwt.encode({'iss':ISS,'exp':int(time.time())+600,'aud':'appstoreconnect-v1'},KEY,algorithm='ES256',headers={'kid':KID})
    r=urllib.request.Request('https://api.appstoreconnect.apple.com/'+p,method=m,data=json.dumps(b).encode() if b else None,headers={'Authorization':'Bearer '+t,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as f: x=f.read(); return json.loads(x) if x else {}
    except urllib.error.HTTPError as e: out.append(f'HATA {m} {p.split("?")[0]} {e.code} {e.read().decode()[:600]}'); return None
def bitir(): open('/tmp/rapor.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
if os.environ.get('ONAY')!='EVET': out.append('ONAY=EVET verilmedi, dokunulmadı'); bitir(); raise SystemExit(1)
A=api('GET','v1/apps?filter[bundleId]=com.anduv.tulpar')['data'][0]['id']
cekilen=0
for x in (api('GET',f'v1/reviewSubmissions?filter[app]={A}&filter[platform]=IOS&filter[state]=WAITING_FOR_REVIEW') or {}).get('data',[]):
    r=api('PATCH',f"v1/reviewSubmissions/{x['id']}",{'data':{'type':'reviewSubmissions','id':x['id'],'attributes':{'canceled':True}}})
    if r: cekilen+=1; out.append('başvuru geri çekildi: '+str(r['data']['attributes'].get('state')))
# Gönderilmemiş taslaktaki öğeleri çıkar (sürüm yeniden düzenlenebilir olsun)
for x in (api('GET',f'v1/reviewSubmissions?filter[app]={A}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW') or {}).get('data',[]):
    for it in (api('GET',f"v1/reviewSubmissions/{x['id']}/items") or {}).get('data',[]):
        if api('DELETE',f"v1/reviewSubmissionItems/{it['id']}") is not None: cekilen+=1; out.append('taslaktan çıkarıldı: '+it['id'])
if not cekilen: out.append('HATA geri çekilen bir şey yok')
bitir()
if any(x.startswith('HATA') for x in out): print('::error::geri çekme tamamlanmadı, rapora bak'); raise SystemExit(1)
