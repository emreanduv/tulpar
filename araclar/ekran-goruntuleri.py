# Mağaza ekran görüntüleri: python3 araclar/ekran-goruntuleri.py
import asyncio, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = [
 ("01-ana-ekran", None),
 ("02-orman", "t.startGame(0); setTimeout(()=>{t.pl.x=44*16; t.pl.mount=true; t.pl.w=14; t.pl.h=23; t.pl.y=160-23;},2000)"),
 ("03-bozkir", "t.startGame(4); setTimeout(()=>{t.pl.x=116*16; t.pl.mount=true; t.pl.w=14; t.pl.h=23; t.pl.y=96-23;},2000)"),
 ("04-gok-katlari", "t.startGame(2); setTimeout(()=>{t.pl.x=30*16; t.pl.y=40;},2000)"),
 ("05-gece", "t.startGame(8); setTimeout(()=>{t.pl.x=30*16; t.pl.y=60;},2000)"),
 ("06-yelbegen", "t.startGame(3); setTimeout(()=>{t.pl.x=176*16;},2000)"),
]
DEVICES = {"screenshots-ios/iphone-6.9": (440,956,3), "screenshots-ios/ipad-13": (1032,1376,2), "screenshots/telefon": (412,915,2.625)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for folder,(w,h,dpr) in DEVICES.items():
            out = ROOT/'store'/folder; out.mkdir(parents=True, exist_ok=True)
            for name, js in SHOTS:
                ctx = await b.new_context(viewport={'width':w,'height':h}, device_scale_factor=dpr, is_mobile=True, has_touch=True)
                pg = await ctx.new_page(); await pg.add_init_script("localStorage.setItem('tulpar_v1',JSON.stringify({lang:'tr',unlocked:40,last:9,rh:['kontrol','blok','tulpar','tamga','guc','kivilcim','kut','baga','diken','ara','tug','asansor','atesc','kale','yelbegen','sure']}))"); await pg.goto((ROOT/'www'/'index.html').as_uri()); await pg.wait_for_timeout(1500)
                if js:
                    await pg.evaluate("(()=>{const t=window.__tulpar;"+js+"})()"); await pg.wait_for_timeout(2300)
                    await pg.evaluate("window.__tulpar.kaynak.klavye.sag=true"); await pg.wait_for_timeout(900)
                    await pg.evaluate("window.__tulpar.kaynak.klavye.a=true"); await pg.wait_for_timeout(450)
                await pg.screenshot(path=str(out/f"{name}.png")); await ctx.close()
            print(folder)
        await b.close()
asyncio.run(main())
