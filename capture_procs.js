// Attach to the cleared Chrome, navigate the sheet-happens expert page, and log every
// /api/studio-trpc/... procedure the app calls. Read-only: just records request URLs.
const http = require('http'); const WS = require('ws');
const ORIGIN = 'https://experts.afterquery.com';
const PORTS = process.env.CIPHER_CDP_PORT ? [Number(process.env.CIPHER_CDP_PORT)] : [9224, 9223, 9222];
const ROUTE = process.argv[2] || '/projects/sheet-happens?view=expert&tab=desk';
function req(port, p, m='GET'){return new Promise((res,rej)=>{const r=http.request({host:'127.0.0.1',port,path:p,method:m},rr=>{let b='';rr.on('data',d=>b+=d);rr.on('end',()=>{try{res(JSON.parse(b))}catch(e){res(b)}})});r.on('error',rej);r.end()})}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  let port; for(const p of PORTS){try{await req(p,'/json/version');port=p;break}catch(e){}}
  if(!port)throw new Error('no cleared Chrome on '+PORTS);
  const tab=await req(port,'/json/new?about:blank','PUT');
  const ws=new WS(tab.webSocketDebuggerUrl,{perMessageDeflate:false,maxPayload:64*1024*1024});
  let id=0;const pend=new Map();const urls=new Set();
  ws.on('message',m=>{const j=JSON.parse(m);
    if(j.id&&pend.has(j.id)){const{res,rej}=pend.get(j.id);pend.delete(j.id);j.error?rej(new Error(JSON.stringify(j.error))):res(j.result)}
    else if(j.method==='Network.requestWillBeSent'){const u=j.params.request.url;if(u.includes('/api/'))urls.add(j.params.request.method+' '+u)}
  });
  await new Promise((r,j)=>{ws.on('open',r);ws.on('error',j)});
  const send=(m,p={})=>new Promise((res,rej)=>{const i=++id;pend.set(i,{res,rej});ws.send(JSON.stringify({id:i,method:m,params:p}));setTimeout(()=>{if(pend.has(i)){pend.delete(i);rej(new Error('timeout '+m))}},120000)});
  const ev=async e=>{const r=await send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});return r.result&&r.result.value};
  try{
    await send('Page.enable');await send('Runtime.enable');await send('Network.enable');
    for(let i=0;i<5;i++){await send('Page.navigate',{url:ORIGIN+ROUTE});await sleep(i?6000:4000);const t=await ev('document.title').catch(()=>'');if(!/checkpoint|verify|just a moment|security/i.test(t||''))break}
    await sleep(6000);
    console.log(JSON.stringify([...urls].map(u=>u.replace(/input=[^&]*/,'input=...').replace(/batch=1/,'batch=1')),null,2));
  }finally{try{ws.close()}catch(e){}try{await req(port,'/json/close/'+tab.id)}catch(e){}}
  process.exit(0);
})().catch(e=>{console.error('ERR '+e.message);process.exit(1)});
