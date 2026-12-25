// Flexible authenticated driver over the Sheet Happens Desk page.
// Usage: node desk_io.js <snippetFile>   (runs the JS in snippetFile in the page, prints JSON result)
// Env: CIPHER_CDP_PORT (default tries 9224,9223,9222). Keeps the tab open briefly then closes.
const http=require('http'); const WS=require('ws'); const fs=require('fs'); const path=require('path');
const KIT='/home/desktopuser/Work/sheet';
const ORIGIN='https://experts.afterquery.com';
const PORTS=process.env.CIPHER_CDP_PORT?[Number(process.env.CIPHER_CDP_PORT)]:[9224,9223,9222];
const ITEM=process.env.DESK_ITEM||'1e2aa322b746c93332cd4a1d325298c5';
const ROUTE=process.env.DESK_ROUTE||`/projects/sheet-happens?view=expert&tab=desk&item=${ITEM}`;
const SNIP=process.argv[2];
const WAIT=Number(process.argv[3]||9000);
const inj=JSON.parse(fs.readFileSync(path.join(KIT,'auth_inject.json'),'utf8'));
function req(port,p,m='GET'){return new Promise((res,rej)=>{const r=http.request({host:'127.0.0.1',port,path:p,method:m},rr=>{let b='';rr.on('data',d=>b+=d);rr.on('end',()=>{try{res(JSON.parse(b))}catch(e){res(b)}})});r.on('error',rej);r.end()})}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  let port; for(const p of PORTS){try{await req(p,'/json/version');port=p;break}catch(e){}}
  if(!port)throw new Error('no cleared Chrome on '+PORTS);
  const tab=await req(port,'/json/new?about:blank','PUT');
  const ws=new WS(tab.webSocketDebuggerUrl,{perMessageDeflate:false,maxPayload:64*1024*1024});
  let id=0;const pend=new Map();
  ws.on('message',m=>{const j=JSON.parse(m);if(j.id&&pend.has(j.id)){const{res,rej}=pend.get(j.id);pend.delete(j.id);j.error?rej(new Error(JSON.stringify(j.error))):res(j.result)}});
  await new Promise((r,j)=>{ws.on('open',r);ws.on('error',j)});
  const send=(m,p={})=>new Promise((res,rej)=>{const i=++id;pend.set(i,{res,rej});ws.send(JSON.stringify({id:i,method:m,params:p}));setTimeout(()=>{if(pend.has(i)){pend.delete(i);rej(new Error('timeout '+m))}},180000)});
  const ev=async(e)=>{const r=await send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,800));return r.result.value};
  const out={item:ITEM};
  try{
    await send('Page.enable');await send('Runtime.enable');
    for(let i=0;i<5;i++){await send('Page.navigate',{url:ORIGIN+'/'});await sleep(i?5000:3500);const t=await ev('document.title').catch(()=>'');if(!/checkpoint|verify|just a moment|security/i.test(t||''))break;}
    await ev(`localStorage.setItem(${JSON.stringify(inj.key)}, ${JSON.stringify(inj.value)})`);
    await send('Page.navigate',{url:ORIGIN+ROUTE});
    await sleep(WAIT);
    out.url=await ev('location.href');
    const snippet=fs.readFileSync(SNIP,'utf8');
    out.result=await ev(`(async()=>{${snippet}})()`);
    out.ok=true;
  }catch(e){out.error=e.message;}
  finally{ try{ws.close()}catch(e){} try{await req(port,'/json/close/'+tab.id)}catch(e){} }
  process.stdout.write(JSON.stringify(out,null,1)+'\n',()=>process.exit(0));
})().catch(e=>{console.error('ERR '+e.message);process.exit(1)});
