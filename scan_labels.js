const EXPR = `(async () => {
  const out = {};
  async function scan(url){ try{ const t = await (await fetch(url)).text();
    // find how applyEdits mutation is called with its variables
    let p=0,n=0; while(n<8){ let i=t.indexOf('applyEdits',p); if(i<0)break; const w=t.slice(Math.max(0,i-40), i+300);
      if(/mutate|=>t\\(|useMutation|Async\\(|\\{/.test(w)){ (out.ae=out.ae||new Set()).add(w);} p=i+10; n++; }
    // how sessionId + baseVersion are produced/stored in the editor
    for(const kw of ['sessionId','baseVersion','warmEditor','headVersion']){
      let i=t.indexOf(kw+')'); if(i<0)i=t.indexOf(kw);
      let q=0,m=0; while(m<3){ let j=t.indexOf(kw,q); if(j<0)break; const w=t.slice(Math.max(0,j-70), j+120);
        if(/applyEdits|mutate|snapshot|editor|claim|warm|current/i.test(w)){ (out[kw]=out[kw]||new Set()).add(w);} q=j+kw.length; m++; } }
    return t; }catch(e){ return ''; } }
  const html = await (await fetch('/projects/sheet-happens')).text();
  const chunks = [...new Set([...html.matchAll(/\\/_next\\/static\\/[^\"']+\\.js/g)].map(m=>m[0]))];
  for (const u of chunks) await scan(u);
  for(const k in out){ if(out[k] instanceof Set) out[k]=[...out[k]].slice(0,5); }
  return out;
})()`;
process.stdout.write(EXPR);
