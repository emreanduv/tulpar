# Karagöz ile Hacivat: Gök Yolu · Reels çekimi (6 Aralık 2026). Sanal zamanla kare kare: oyun 60 Hz işler, video 30 fps.
# Plan: [{ad, ekran:'oyun'|'baslik'|'harita'|'kumanda', lv, kar, nk, once, binik, x0, kosu, w, h, dsf, harita:[dunya,dugum]}]
# Oyunda basit bir sürücü (bot) sağa koşar; duvar, uçurum ya da düşman önünde zıplar, Tulpar'la uçurum üstünde süzülür.
# Çekimde hasar kapalıdır (yalnız video için; oyun kodu değişmez). Kullanım: python3 araclar/reels-cek.py plan.json <çıktı>  (SEC=0,2)
import asyncio, os, sys, json, time
from playwright.async_api import async_playwright
KOK=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN=json.load(open(sys.argv[1])); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
INIT="""(()=>{let T=0;const q=[];window.requestAnimationFrame=cb=>{q.push(cb);return q.length};window.cancelAnimationFrame=()=>{};
performance.now=()=>T;window.__tick=(ms,n)=>{for(let k=0;k<(n||1);k++){T+=ms;const c=q.splice(0);for(const f of c){try{f(T)}catch(e){console.error(e)}}}}})();
localStorage.setItem('tulpar_v1',JSON.stringify({lang:'tr',sound:false,unlocked:40,last:9,kar:'karagoz',tamga:{0:5,1:5,2:3,4:5,5:2,8:5,9:4,12:5,16:4,20:5},rh:['kontrol','blok','tulpar','tamga','guc','kivilcim','kut','baga','diken','kefal','ruzgar','karanlik','kayan','kuzgun','ara','tug','asansor','atesc','kale','yelbegen','sure']}));"""
BOT="""(o)=>{const t=window.__tulpar,k=t.kaynak.klavye;
 const SOL=new Set(['#','B','X','T','M','K','Y','U','Q']);
 const sol=(tx,ty)=>{const lv=t.lv;if(!lv||ty<0||ty>=12||tx<0||tx>=lv.w)return false;return SOL.has(lv.g[ty][tx])};
 let jh=0,bos=0,son={x:0,y:0};
 window.__bot=()=>{const pl=t.pl;if(!pl||t.state!=='play'){k.sag=false;k.a=false;return}
  k.sag=true;k.b=!!o.kosu;
  const ayak=pl.y+pl.h,zr=Math.floor((ayak+1)/16);
  if(pl.onG){son={x:pl.x,y:pl.y}}
  const on=pl.x+pl.w;
  const duvar=sol(Math.floor((on+5)/16),Math.floor((pl.y+pl.h-3)/16))||sol(Math.floor((on+5)/16),Math.floor((pl.y+3)/16));
  const ucurum=!sol(Math.floor((on+8)/16),zr)&&!sol(Math.floor((on+20)/16),zr);
  const dusman=(t.ents||[]).some(e=>e.active!==false&&!['tul','coin','c','p','kut','g','f2'].includes(e.t)&&!e.dead&&e.x-on>-4&&e.x-on<(pl.mount?54:42)&&Math.abs((e.y+e.h)-ayak)<26);
  if(pl.onG&&jh<=0&&bos>2&&(duvar||ucurum||dusman))jh=pl.mount?16:18;
  let alt=true;for(let d=0;d<6;d++)if(sol(Math.floor((pl.x+pl.w/2)/16),zr+d)){alt=false;break}
  const suz=!pl.onG&&pl.vy>0&&alt;
  const a=jh>0||suz;if(jh>0)jh--;bos=a?0:bos+1;k.a=a;
 };
 window.__olum=0;window.__adim=(n)=>{for(let i=0;i<n;i++){try{window.__bot()}catch(e){}__tick(16.667);if(t.state==='dying'||t.state==='intro')window.__olum++}};
}"""
GIZ="()=>{document.querySelectorAll('#toast').forEach(e=>e.style.visibility='hidden')}"
async def main():
    sec=set(int(x) for x in os.environ.get('SEC','').split(',') if x)
    async with async_playwright() as p:
      for i,s in enumerate(PLAN):
        if sec and i not in sec: continue
        b=await p.chromium.launch()
        kum=s.get('ekran')=='kumanda'
        ctx=await b.new_context(viewport={'width':s.get('w',768),'height':s.get('h',636)},device_scale_factor=s.get('dsf',1.40625),is_mobile=kum,has_touch=kum)
        pg=await ctx.new_page(); await pg.add_init_script(INIT)
        pg.on('pageerror',lambda e:print('HATA',str(e)[:200]))
        await pg.goto('file://'+KOK+'/www/index.html')
        for _ in range(30): await pg.evaluate("__tick(16.667,2)"); await pg.wait_for_timeout(40)
        await pg.evaluate(BOT,s)
        e=s.get('ekran','oyun')
        if s.get('kar'): await pg.evaluate(f"window.__tulpar.setKar('{s['kar']}')")
        if e in('oyun','kumanda'):
            await pg.evaluate(f"window.__tulpar.startGame({s.get('lv',0)})")
            for _ in range(20): await pg.evaluate("__tick(16.667,2)")
            if s.get('x0') is not None or s.get('binik'):
                await pg.evaluate("""(o)=>{const t=window.__tulpar,pl=t.pl;if(o.x0!=null){pl.x=o.x0*16;pl.y=20;pl.vy=0}if(o.binik){pl.mount=true;pl.w=14;pl.h=23}}""",s)
        elif e=='harita':
            h=s.get('harita',[3,2]); await pg.evaluate(f"window.__tulpar.goMap({h[0]},{h[1]})")
        await pg.evaluate(GIZ)
        await pg.evaluate(f"__adim({2*s.get('once',30)})")
        if s.get('js'): await pg.evaluate(s['js'])
        d=os.path.join(OUT,f"{i:02d}"); os.makedirs(d,exist_ok=True); t0=time.time()
        for f in range(s['nk']):
            if s.get('kare_js'): await pg.evaluate(s['kare_js'],f)
            await pg.evaluate("__adim(2)")
            if not os.environ.get('HIZLI'): await pg.screenshot(path=os.path.join(d,f"{f:04d}.jpg"),type='jpeg',quality=92)
        x=await pg.evaluate("(()=>{const p=window.__tulpar.pl;return p?[Math.round(p.x/16),window.__tulpar.state,p.mount,window.__olum||0]:null})()")
        print(i,s.get("ad"),e,s.get("lv"),s["nk"],"kare",round(time.time()-t0,1),"sn",x,flush=True)
        await ctx.close(); await b.close()
asyncio.run(main())
