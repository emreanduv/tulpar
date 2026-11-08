# Tulpar ikon / açılış / Google Play öne çıkan görseli üretici: python3 araclar/gorseller.py
import asyncio, base64, pathlib, sys
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r"""
async ([kind,W,H]) => {
 const S = window.__tulpar.spr; const c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d'); x.imageSmoothingEnabled=false;
 const sky=x.createLinearGradient(0,0,0,H); sky.addColorStop(0,'#e98a58'); sky.addColorStop(1,'#f8dca0'); x.fillStyle=sky; x.fillRect(0,0,W,H);
 const u=Math.min(W,H)/64;
 // sun
 x.fillStyle='#ffe2a0'; x.beginPath(); x.arc(W*0.72,H*0.42,u*12,0,7); x.fill();
 // mountains
 x.fillStyle='#9a6a8a'; for(let i=-1;i<6;i++){x.beginPath();x.moveTo((i*0.3-0.1)*W,H*0.78);x.lineTo((i*0.3+0.08)*W,H*(0.5+((i*37)%10)/60));x.lineTo((i*0.3+0.26)*W,H*0.78);x.fill();}
 x.fillStyle='#c9984e'; x.fillRect(0,H*0.76,W,H); x.fillStyle='#a87a38'; x.fillRect(0,H*0.76,W,u*1.2);
 const flying = (sc,cx,cy)=>{ sc=Math.round(sc); const t=S.TUL.glide.r, r=S.PS[0][0].stand.r; const tx=Math.round(cx-6.5*sc), ty=Math.round(cy-3.5*sc); x.drawImage(t,tx,ty,16*sc,14*sc); x.drawImage(r,tx-3*sc,ty+9*sc-r.height*sc,12*sc,r.height*sc); };
 if(kind==='icon'){ const sc=Math.round(W*0.72/16); const t=S.TUL.glide.r; x.drawImage(t,Math.round(W/2-8*sc),Math.round(H*0.53-7*sc),16*sc,14*sc); }
 else if(kind==='fg'){ flying(H*0.7/21,W*0.2,H*0.5);
   x.font='700 '+(H*0.24)+'px "Pixelify Sans"'; x.textAlign='center'; x.textBaseline='middle'; x.fillStyle='#24150e'; x.fillText('TULPAR',W*0.64+H*0.012,H*0.42+H*0.012); x.fillStyle='#e0b048'; x.fillText('TULPAR',W*0.64,H*0.42);
   x.font=(H*0.07)+'px "Pixelify Sans"'; x.fillStyle='#24150e'; x.fillText('Bir Mr. Anduv! yapımıdır.',W*0.64,H*0.62); }
 else { x.fillStyle='#1c130d'; x.fillRect(0,0,W,H); flying(W*0.3/21,W*0.5,H*0.4);
   x.font='700 '+(W*0.1)+'px "Pixelify Sans"'; x.textAlign='center'; x.fillStyle='#e0b048'; x.fillText('TULPAR',W*0.5,H*0.6);
   x.font=(W*0.03)+'px "Pixelify Sans"'; x.fillStyle='#7a6040'; x.fillText('Bir Mr. Anduv! yapımıdır.',W*0.5,H*0.9); }
 return c.toDataURL('image/png');
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto((ROOT/'www'/'index.html').as_uri()); await pg.wait_for_timeout(1800)
        out = [('icon',1024,1024,'assets/icon-only.png'),('icon',1024,1024,'assets/icon-foreground.png'),('icon',512,512,'www/ikon-512.png'),('icon',512,512,'store/play-icon-512.png'),
               ('fg',1024,500,'assets/feature-graphic.png'),('splash',2732,2732,'assets/splash.png'),('splash',2732,2732,'assets/splash-dark.png'),('icon',512,512,'desktop/build/icon.png')]
        for k,w,h,f in out:
            d = await pg.evaluate(JS,[k,w,h]); (ROOT/f).parent.mkdir(parents=True,exist_ok=True); (ROOT/f).write_bytes(base64.b64decode(d.split(',')[1])); print(f)
        await b.close()
asyncio.run(main())
