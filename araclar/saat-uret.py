# Saat mini oyunu (Tulpar Süzülüşü): sprite'ları ana oyundan alıp saat/index.html'i üretir.
# Kullanım: python3 araclar/saat-uret.py
import pathlib,re,shutil
K=pathlib.Path(__file__).resolve().parent.parent
src=(K/'www'/'index.html').read_text()
def line(start):
    i=src.index(start);j=src.index('\n',i);return src[i:j]
def func(name):
    i=src.index('function '+name+'(');d=0;j=src.index('{',i)
    while True:
        c=src[j]
        if c=='{':d+=1
        elif c=='}':
            d-=1
            if d==0:return src[i:j+1]
        j+=1
parts=[func('makeSprite'),func('flip'),func('spr'),func('polish'),line('const HEAD='),line('const SMB='),line('const BASE='),line('const TULB='),line('const TL='),line('const TPAL='),line('const TUL='),line('TUL.glide=spr'),line('TUL.walk2=spr'),line('const SBIRD=')]
spr='\n'.join(parts)+"\nconst PS={stand:spr([...HEAD,...SMB.stand],BASE)};"
t=(K/'saat'/'sablon.html').read_text().replace('/*SPRITES*/',spr)
out=K/'saat'/'index.html';out.write_text(t)
fd=K/'saat'/'fonts';fd.mkdir(exist_ok=True)
for f in (K/'www'/'fonts').iterdir():shutil.copy(f,fd/f.name)
print('saat/index.html',len(t))
