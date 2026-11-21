# Tulpar ikon / açılış / Google Play öne çıkan görseli üretici: python3 araclar/gorseller.py
import asyncio, base64, pathlib, sys
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r"""
async ([kind,W,H]) => {
 const A=window.__tulpar.art; const c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d');
 await document.fonts.load('400 40px "Bungee"'); await document.fonts.load('800 40px "Rubik"');
 const sahne=(theme,s,ox,oy)=>{x.save();x.translate(ox,oy);x.scale(s,s);A(x,k=>k.drawBGV(theme,0));x.restore();};
 const binici=(cx,cy,k,kar='karagoz')=>{x.save();x.translate(cx,cy);x.scale(k,k);x.translate(-7.5,2);A(x,a=>{a.glow(7,-2,30,'255,220,140',0.55);a.drawAlp(5,7,1,{kar,pal:0,big:false,anim:0,vx:0,air:false,sit:true});a.drawTulparHorse(-3,-2,1,2.2,'glide');});x.restore();};
 const yazi=(s,px,py,size,fill,font)=>{x.font=font.replace('S',size);x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.strokeStyle='#1e130b';x.lineWidth=size*0.16;x.strokeText(s,px,py);x.fillStyle=fill;x.fillText(s,px,py);};
 if(kind==='icon'){const s=H/150;sahne('steppe',s,-W*0.55,-H*0.1);const v=x.createRadialGradient(W/2,H/2,W*0.3,W/2,H/2,W*0.75);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(40,16,4,0.45)');x.fillStyle=v;x.fillRect(0,0,W,H);binici(W*0.52,H*0.54,W/50);}
 else if(kind==='fg'){sahne('kapadokya',H/168,0,-H*0.1);binici(W*0.2,H*0.5,H/48,'karagoz');x.save();x.translate(W*0.36,H*0.92);x.scale(H/72,H/72);A(x,a=>{a.glow(0,-14,22,'255,220,140',0.4);a.drawAlp(0,0,-1,{kar:'hacivat',pal:0,big:true,anim:0,vx:0,air:false});});x.restore();yazi('KARAGÖZ',W*0.69,H*0.27,H*0.16,'#f3c85a','400 Spx "Bungee"');yazi('ile',W*0.69,H*0.4,H*0.07,'#fff6e0','800 Spx "Rubik"');yazi('HACİVAT',W*0.69,H*0.54,H*0.16,'#f3c85a','400 Spx "Bungee"');yazi('GÖK YOLU',W*0.69,H*0.68,H*0.075,'#fff6e0','800 Spx "Rubik"');yazi('Bir Mr. Anduv! yapımıdır.',W*0.69,H*0.8,H*0.05,'#fff6e0','800 Spx "Rubik"');}
 else {x.fillStyle='#1c130d';x.fillRect(0,0,W,H);const g2=x.createRadialGradient(W/2,H*0.42,0,W/2,H*0.42,W*0.45);g2.addColorStop(0,'rgba(240,180,90,0.35)');g2.addColorStop(1,'rgba(240,180,90,0)');x.fillStyle=g2;x.fillRect(0,0,W,H);binici(W*0.5,H*0.38,W/95);yazi('KARAGÖZ',W*0.5,H*0.58,W*0.07,'#f3c85a','400 Spx "Bungee"');yazi('İLE HACİVAT',W*0.5,H*0.66,W*0.055,'#f3c85a','400 Spx "Bungee"');yazi('GÖK YOLU',W*0.5,H*0.72,W*0.028,'#fff6e0','800 Spx "Rubik"');yazi('Bir Mr. Anduv! yapımıdır.',W*0.5,H*0.88,W*0.025,'#c9a46a','800 Spx "Rubik"');}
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
