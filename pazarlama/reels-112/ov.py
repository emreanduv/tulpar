# Reels kartları (1080x1920 saydam PNG). Oyunun kendi yazı tipleri (Rubik, Bungee) ve renkleri.
import os, asyncio
from playwright.async_api import async_playwright
F='file:///home/claude/tulpar/www/fonts/'
CSS=f'''<style>
@font-face{{font-family:R;font-weight:500;src:url({F}rubik-latin-500-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-206F}}
@font-face{{font-family:R;font-weight:500;src:url({F}rubik-latin-ext-500-normal.woff2);unicode-range:U+0100-0130,U+0132-02AF}}
@font-face{{font-family:R;font-weight:800;src:url({F}rubik-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-206F}}
@font-face{{font-family:R;font-weight:800;src:url({F}rubik-latin-ext-800-normal.woff2);unicode-range:U+0100-0130,U+0132-02AF}}
@font-face{{font-family:B;src:url({F}bungee-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-206F}}
@font-face{{font-family:B;src:url({F}bungee-latin-ext-400-normal.woff2);unicode-range:U+0100-0130,U+0132-02AF}}
html,body{{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}}
.c{{position:absolute;left:60px;right:60px;text-align:center;color:#f4ecd8}}
.sh{{text-shadow:0 4px 0 #1a0f0a,0 0 18px #1a0f0acc}}
.etk{{font:800 34px R;letter-spacing:.22em;color:#e0b048}}
.a{{text-transform:uppercase;font:400 96px/1.05 B;color:#e0b048;text-shadow:0 6px 0 #6e1f18,0 10px 24px #000a}}
.b{{font:800 50px/1.2 R}}.d{{font:500 38px/1.3 R;color:#f4ecd8cc}}
.ust{{position:absolute;left:0;right:0;top:0;height:513px;background:linear-gradient(#1a0f0af2,#1a0f0ab0)}}
.alt{{position:absolute;left:0;right:0;bottom:0;height:513px;background:linear-gradient(#1a0f0ab0,#1a0f0af2)}}
.say{{position:absolute;right:60px;top:110px;font:800 40px R;color:#e0b048}}
</style>'''
NOTE='<span style="font-family:R">♪&#xFE0E;</span> '
def kart(etk,a,b='',d='',say=''):
    return f'''<div class="ust"></div><div class="alt"></div>
<div class="c etk" style="top:120px">{etk}</div>{f'<div class="say">{say}</div>' if say else ''}
<div class="c a" style="top:200px">{a}</div>
<div class="c b sh" style="top:1480px">{b}</div><div class="c d sh" style="top:{1560 if len(b)<34 else 1630}px">{d}</div>'''
P={}
P['kanca']=f'''<div class="ust"></div><div class="alt"></div>
<div class="c etk" style="top:110px">PLATFORM MACERASI · MR. ANDUV!</div>
<div class="c a" style="top:180px;font-size:92px">Karagöz ile Hacivat</div>
<div class="c b sh" style="top:390px;color:#f4ecd8">Tulpar'ın sırtında 1923 bölüm</div>
<div class="c b sh" style="top:1480px">Gök Yolu</div>
<div class="c d sh" style="top:1560px">{NOTE}Vur Sazın Teline · Mr. Anduv!</div>'''
P['karagoz']=kart('KAHRAMANINI SEÇ','Karagöz','Daha hızlı koşar')
P['hacivat']=kart('KAHRAMANINI SEÇ','Hacivat','Daha yüksek zıplar','Tulpar\'la daha uzun süzülür')
P['suzul']=kart('KANATLI TULPAR','Kanat aç,<br>süzül','Ağrı Dağı\'nın eteğinde','Zıplamayı basılı tut, uçurumların üstünden geç')
say=lambda n:f'{n}<span style="opacity:.6"> / 4</span>'
P['van']=kart('TÜRKİYE VE TÜRK YURTLARI','Van Gölü','Kıyıda Tulpar\'la','',say(1))
P['agri']=kart('TÜRKİYE VE TÜRK YURTLARI','Karadeniz<br>yaylası','Yemyeşil yaylalarda','',say(2))
P['isikgol']=kart('TÜRKİYE VE TÜRK YURTLARI','Isık Göl','Tanrı Dağları\'nın eteğinde','',say(3))
P['gece']=kart('TÜRKİYE VE TÜRK YURTLARI','Yıldızlı gece','Karanlık bölümlerde yolu bul','',say(4))
P['magara']=kart('BÖLÜMLER','Mağaralar','Yerin altında gizli yollar')
P['gok']=kart('BÖLÜMLER','Bulutların<br>üstünde','Asansörler, rüzgâr, kuzgunlar')
P['kale']=kart('DÜNYANIN SONU','Yelbegen\'in<br>kalesi','Her dünyanın sonunda bir kale')
P['harita']=kart('DÜNYA HARİTASI','Yolunu seç','Gizli patikalar, Kımız Otağı','Her bölümde 5 büyük tamga')
P['kumanda']=f'''<div style="position:absolute;left:0;right:0;top:0;height:470px;background:linear-gradient(#1a0f0af2,#1a0f0a00)"></div>
<div class="c etk" style="top:110px">TELEFONU DİK TUT</div>
<div class="c a" style="top:180px">Klasik kumanda</div>'''
P['son']=f'''<div style="position:absolute;inset:0;background:#1a0f0add"></div>
<div class="c etk" style="top:470px">MR. ANDUV!</div>
<div class="c a" style="top:540px;font-size:100px">Karagöz ile Hacivat</div>
<div class="c a" style="top:760px;font-size:84px;color:#f4ecd8;text-shadow:0 6px 0 #6e1f18">Gök Yolu</div>
<div class="c" style="top:960px"><span style="display:inline-block;padding:22px 44px 20px;border:3px solid #e0b048;border-radius:999px;font:800 46px R;background:#2a1d14">App Store'da · Dünya 1 ücretsiz</span></div>
<div class="c d" style="top:1100px">Türkçe ve İngilizce · Reklamsız</div>
<div class="c d" style="top:1200px">{NOTE}Vur Sazın Teline · Mr. Anduv!</div>
<div class="c" style="top:1330px;font:800 54px R;color:#e0b048">Bir Mr. Anduv! yapımıdır.</div>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files']);pg=await b.new_page(viewport={'width':1080,'height':1920})
        for k,h in P.items():
            open('o.html','w').write('<!doctype html><html lang=tr><meta charset=utf-8>'+CSS+h);await pg.goto('file://'+os.path.abspath('o.html'));await pg.evaluate("document.fonts.ready");await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'ov-{k}.png',omit_background=True)
        await b.close()
asyncio.run(main());print('ok')
