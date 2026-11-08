# 1923 bölümün hepsi geçilebilir mi? (Tulpar'sız, küçük alp, zıplama: 3 kare yukarı, 4 kare ileri)
import asyncio, pathlib, json
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r"""
() => { const t=window.__tulpar; const SOL=new Set(['#','B','X','T','M','K','Y','U','Q']); const bad=[]; const stats={minW:1e9,maxW:0,enemies:0,tamgaShort:0};
 for(let i=0;i<1923;i++){ const L=t.getLevel(i); const g=L.g, w=L.w;
  const solid=(x,y)=>y>=0&&y<12&&x>=0&&x<w&&(SOL.has(g[y][x])||g[y][x]==='=');
  const free=(x,y)=>y<0||(y<12&&!SOL.has(g[y][x])&&g[y][x]!=='L');
  const st=[]; for(let x=0;x<w;x++)for(let y=1;y<11;y++) if(free(x,y)&&free(x,y-1)&&solid(x,y+1)) st.push([x,y]);
  for(const e of L.ents)if(e.t==='lf'){for(let tx=Math.floor(e.a/16);tx<=Math.floor(e.b/16)+2;tx++)st.push([tx,e.y-1]);}
  const key=(x,y)=>x*16+y; const S=new Set(st.map(([x,y])=>key(x,y)));
  const goal=L.ents.find(e=>e.t==='G').x; const boss=L.ents.find(e=>e.t==='E');
  const seen=new Set(); const q=[]; const sx=L.start; let sy=-1; for(let y=1;y<11;y++)if(S.has(key(sx,y))){sy=y;break;}
  if(sy<0){bad.push([i,'start']);continue;} q.push([sx,sy]); seen.add(key(sx,sy)); let ok=false;
  while(q.length){const [x,y]=q.pop(); if(x>=goal-1){ok=true;break;}
   for(const [x2,y2] of st){ if(seen.has(key(x2,y2)))continue; const dx=Math.abs(x2-x), dy=y2-y; if(dy< -3)continue; const mxd=dy<=-3?4:dy<0?5:5+dy; if(dx>mxd)continue; seen.add(key(x2,y2)); q.push([x2,y2]); } }
  if(!ok){let mx=0;for(const k of seen)mx=Math.max(mx,Math.floor(k/16));bad.push([i,L.name,mx,goal]);}
  stats.minW=Math.min(stats.minW,w); stats.maxW=Math.max(stats.maxW,w); stats.enemies+=L.ents.filter(e=>'adk'.includes(e.t)).length;
  if(L.ents.filter(e=>e.t==='S').length!==5) stats.tamgaShort++;
 } return {bad:bad.slice(0,30),nbad:bad.length,stats}; }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto((ROOT/'www'/'index.html').as_uri()); await pg.wait_for_timeout(1500)
        print(json.dumps(await pg.evaluate(JS),ensure_ascii=False)); print('ERR',errs); await b.close()
asyncio.run(main())
