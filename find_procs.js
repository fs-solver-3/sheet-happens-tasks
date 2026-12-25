const EXPR = `(async () => {
  const hits = {};
  const add=(k,m)=>{ (hits[k]=hits[k]||new Set()).add(m); };
  async function scan(url){ try{ const t = await (await fetch(url)).text();
    (t.match(/dataStudio\\.[a-zA-Z0-9_.$\\[\\]'"-]{2,60}/g)||[]).forEach(m=>add('dataStudio',m));
    (t.match(/["'\`](host|expert|reviewer|admin)\\.[a-z][a-zA-Z]+["'\`]/g)||[]).forEach(m=>add('roleAction',m));
    (t.match(/sheet-happens/g)||[]).forEach(()=>add('slug','sheet-happens'));
    (t.match(/["'][a-zA-Z]+\\.(desk|brief|task|trial|instructions|parts|getTask|get|list|current|labels|rubric)["']/g)||[]).forEach(m=>add('actions',m));
    return t; }catch(e){ return ''; } }
  const html = await (await fetch('/projects/sheet-happens')).text();
  const srcs = [...html.matchAll(/(?:src|href)=\"([^\"]+\\.js)\"/g)].map(m=>m[1]);
  const chunks = [...html.matchAll(/\\/_next\\/static\\/[^\"']+\\.js/g)].map(m=>m[0]);
  const all = [...new Set([...srcs, ...chunks])].map(u=> u.startsWith('http')? u : (u.startsWith('/')? u : '/'+u));
  for (const u of all) await scan(u);
  const out={scripts:all.length}; for(const k in hits) out[k]=[...hits[k]].sort().slice(0,80);
  return out;
})()`;
process.stdout.write(EXPR);
