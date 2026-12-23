# Açıklamalı mağaza görselleri (Testers Community raporu, 23 Ara 2026; Pazarlama Defteri):
# her görselde oyunun bir özelliği başlıkla anlatılır, altında oyundan gerçek kare durur.
# Kullanım: python3 araclar/tanitim-gorselleri.py   → store/tanitim/<cihaz>/<dil>/NN-ad.png
import asyncio, base64, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEED = ("localStorage.setItem('tulpar_v1',JSON.stringify({lang:'%s',unlocked:40,last:9,"
        "tamga:{0:5,1:5,2:3,4:5,5:2,8:5,9:4},rh:['kontrol','ilk1','ilk2','ilk3','blok','tulpar','tamga','guc',"
        "'kivilcim','kut','baga','diken','kefal','ruzgar','karanlik','kayan','kuzgun','ara','tug','asansor',"
        "'atesc','kale','yelbegen','sure','muzik','kahraman']}))")
BIN = "setTimeout(()=>{t.pl.x=%d*16; t.pl.mount=true; t.pl.w=14; t.pl.h=23; t.pl.y=%d;},2000)"
SHOTS = [
 ("01-tulpar", "t.startGame(12);" + BIN % (30, 60), True,
  ("Kanatlı Tulpar'la süzül", "Zıplamayı basılı tut, uçurumların üstünden geç"),
  ("Glide on winged Tulpar", "Hold jump and sail over the chasms")),
 ("02-kahraman", None, False,
  ("Karagöz mü, Hacivat mı?", "Biri hızlı koşar, öteki yüksek zıplar"),
  ("Karagöz or Hacivat?", "One runs faster, the other jumps higher")),
 ("03-harita", "t.goMap(3,2)", False,
  ("Kapadokya'dan Isık Göl'e", "Gizli patikalar, kaleler, Kımız Otağı"),
  ("From Cappadocia to Issyk-Kul", "Secret trails, castles and the Kumis Yurt")),
 ("04-pamukkale", "t.setKar('hacivat');t.startGame(16); setTimeout(()=>{t.pl.x=8*16;},2000)", True,
  ("Bloklara vur, güçleri topla", "Kımız büyütür, kıvılcım ateş attırır, Kut korur"),
  ("Hit blocks, grab power-ups", "Kumis makes you grow, sparks throw fire, Kut protects")),
 ("05-karadeniz", "t.setKar('karagoz');t.startGame(20); setTimeout(()=>{t.pl.x=40*16; t.pl.y=60;},2000)", True,
  ("1923 bölüm, 4 dünya", "Açık hava, Yeraltı Yolu, Gök Katları, Demir Kale"),
  ("1923 levels, 4 worlds", "Outdoors, underground, sky realms, iron castles")),
 ("06-orman", "t.startGame(0);" + BIN % (44, 137), True,
  ("Her bölümde 5 büyük tamga", "Beşini topla, bir can kazan"),
  ("5 great tamgas in every level", "Collect all five for an extra life")),
 ("07-yelbegen", "t.startGame(3); setTimeout(()=>{t.pl.x=176*16;},2000)", True,
  ("Yelbegen'in kalesini düşür", "Her dünyanın sonunda dev savaşı"),
  ("Storm Yelbegen's castle", "A giant battle at the end of every world")),
]
# cihaz: (son genişlik, son yükseklik, oyun karesinin CSS ölçüsü, dpr)
DEVICES = {
 "telefon":      (1080, 1920, (440, 500), 2.4),
 "iphone-6.9":   (1320, 2868, (440, 500), 2.9),
 "ipad-13":      (2064, 2752, (640, 560), 3.0),
}
TPL = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Bungee;src:url('%(f)s/bungee-latin-400-normal.woff2'),url('%(f)s/bungee-latin-ext-400-normal.woff2')}
@font-face{font-family:Bungee;src:url('%(f)s/bungee-latin-ext-400-normal.woff2');unicode-range:U+0100-024F}
@font-face{font-family:Rubik;font-weight:800;src:url('%(f)s/rubik-latin-800-normal.woff2')}
@font-face{font-family:Rubik;font-weight:800;src:url('%(f)s/rubik-latin-ext-800-normal.woff2');unicode-range:U+0100-024F}
@font-face{font-family:Rubik;font-weight:500;src:url('%(f)s/rubik-latin-500-normal.woff2')}
@font-face{font-family:Rubik;font-weight:500;src:url('%(f)s/rubik-latin-ext-500-normal.woff2');unicode-range:U+0100-024F}
html,body{margin:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden}
body{background:radial-gradient(ellipse at 50%% 0%%,#3a2614 0%%,#1c130d 55%%,#120b07 100%%);display:flex;flex-direction:column;align-items:center;font-family:Rubik}
.ust{height:%(UH)dpx;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:0 %(P)dpx;box-sizing:border-box;width:100%%}
h1{font-family:Bungee;color:#f3c04d;font-size:%(F1)dpx;line-height:1.08;margin:0;text-shadow:0 %(S)dpx 0 #5a3a12}
p{color:#f4e6c8;font-weight:500;font-size:%(F2)dpx;line-height:1.3;margin:%(G)dpx 0 0;text-align:center;padding:0 %(P)dpx}
.kare{width:%(KW)dpx;height:%(KH)dpx;border:%(B)dpx solid #e0b048;border-radius:%(R)dpx;overflow:hidden;box-shadow:0 0 0 %(B2)dpx #5a3a12,0 %(S)dpx %(S3)dpx rgba(0,0,0,.6)}
.kare img{width:100%%;height:100%%;display:block;object-fit:cover}
.alt{flex:1;display:flex;align-items:center;color:#d8c79a;font-size:%(F3)dpx;letter-spacing:.04em}
</style></head><body><div class="ust"><h1>%(h)s</h1></div>
<div class="kare"><img src="data:image/png;base64,%(img)s"></div><p class="acik">%(a)s</p><div class="alt">%(imza)s</div></body></html>"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for cihaz, (W, H, (cw, ch), dpr) in DEVICES.items():
            for dil in ("tr", "en-US"):
                out = ROOT / "store" / "tanitim" / cihaz / dil
                out.mkdir(parents=True, exist_ok=True)
                for ad, js, hareket, tr, en in SHOTS:
                    ctx = await b.new_context(viewport={"width": cw, "height": ch}, device_scale_factor=dpr,
                                              is_mobile=False, has_touch=False)
                    pg = await ctx.new_page()
                    await pg.add_init_script(SEED % ("tr" if dil == "tr" else "en"))
                    await pg.goto((ROOT / "www" / "index.html").as_uri())
                    await pg.wait_for_timeout(1800)
                    if js:
                        await pg.evaluate("(()=>{const t=window.__tulpar;" + js + "})()")
                        await pg.wait_for_timeout(2300)
                        if hareket:
                            await pg.evaluate("window.__tulpar.kaynak.klavye.sag=true"); await pg.wait_for_timeout(900)
                            await pg.evaluate("window.__tulpar.kaynak.klavye.a=true"); await pg.wait_for_timeout(450)
                    kare = await pg.screenshot()
                    await ctx.close()
                    h, a = tr if dil == "tr" else en
                    if dil == "tr": h = h.replace('i', 'İ').replace('ı', 'I').upper()
                    else: h = h.upper()
                    olc = W / 1080
                    UH = int(H * 0.24)
                    KW = int(W * 0.9); KH = int(KW * ch / cw)
                    if UH + KH > H * 0.74:
                        KH = int(H * 0.74 - UH); KW = int(KH * cw / ch)
                    html = TPL % dict(f=(ROOT / "www" / "fonts").as_uri(), W=W, H=H, UH=UH, P=int(60 * olc),
                                      F1=int(92 * olc), F2=int(50 * olc), F3=int(30 * olc), G=int(48 * olc),
                                      S=int(6 * olc), S3=int(40 * olc), B=int(8 * olc), B2=int(4 * olc), R=int(34 * olc),
                                      KW=KW, KH=KH, h=h, a=a, img=base64.b64encode(kare).decode(),
                                      imza="Bir Mr. Anduv! yapımıdır." if dil == "tr" else "A Mr. Anduv! production")
                    c2 = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
                    tmp = pathlib.Path('/tmp/tanitim-kare.html'); tmp.write_text(html, encoding='utf-8')
                    pg2 = await c2.new_page(); await pg2.goto(tmp.as_uri())
                    await pg2.evaluate("Promise.all([document.fonts.load('78px Bungee','ıİşŞğĞçÇöÖüÜ'),document.fonts.load('800 40px Rubik','ıİşŞğĞçÇöÖüÜ'),document.fonts.load('500 40px Rubik','ıİşŞğĞçÇöÖüÜ')]).catch(()=>0)")
                    await pg2.wait_for_timeout(500)
                    await pg2.screenshot(path=str(out / f"{ad}.png")); await c2.close()
                print(cihaz, dil)
        await b.close()

asyncio.run(main())
