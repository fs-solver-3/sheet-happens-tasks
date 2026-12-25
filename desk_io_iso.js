const http=require('http'); const WS=require('ws'); const fs=require('fs');
const ORIGIN='https://experts.afterquery.com'; const KIT='/home/desktopuser/Work/sheet';
const inj=JSON.parse(fs.readFileSync(KIT+'/auth_inject.json','utf8'));
const ROUTE=process.env.ROUTE||'/projects/sheet-happens?view=expert'; const SNIP=process.argv[2];
function req(port,p,m='GET'){return new Promise((res,rej)=>{const r=http.request({host:'127.0.0.1',port,path:p,method:m},rr=>{let b='';rr.on('data',d=>b+=d);rr.on('end',()=>{try{res(JSON.parse(b))}catch(e){res(b)}})});r.on('error',rej);r.end()})}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const conn=url=>new Promise((r,j)=>{const ws=new WS(url,{perMessageDeflate:false,maxPayload:64*1024*1024});let id=0;const pend=new Map();ws.on('message',m=>{const x=JSON.parse(m);if(x.id&&pend.has(x.id)){const{res,rej}=pend.get(x.id);pend.delete(x.id);x.error?rej(new Error(JSON.stringify(x.error))):res(x.result)}});ws.on('open',()=>r({ws,send:(m,p={})=>new Promise((res,rej)=>{const i=++id;pend.set(i,{res,rej});ws.send(JSON.stringify({id:i,method:m,params:p}));setTimeout(()=>{if(pend.has(i)){pend.delete(i);rej(new Error('timeout '+m))}},120000)})}));ws.on('error',j)});
(async()=>{
  let port; for(const p of [9224,9223,9222]){try{await req(p,'/json/version');port=p;break}catch(e){}}
  const ver=await req(port,'/json/version'); const B=await conn(ver.webSocketDebuggerUrl);
  const {browserContextId}=await B.send('Target.createBrowserContext',{disposeOnDetach:true});
  const {targetId}=await B.send('Target.createTarget',{url:'about:blank',browserContextId});
  await sleep(800); const list=await req(port,'/json/list'); const t=list.find(x=>x.id===targetId);
  const P=await conn(t.webSocketDebuggerUrl);
  const ev=async e=>{const r=await P.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,500));return r.result.value};
  const out={};
  try{
    await P.send('Page.enable');await P.send('Runtime.enable');
    for(let i=0;i<6;i++){await P.send('Page.navigate',{url:ORIGIN+'/'});await sleep(i?6000:4000);const tt=await ev('document.title').catch(()=>'');out.title=tt;if(!/checkpoint|verify|just a moment|security/i.test(tt||''))break;}
    await ev(`localStorage.setItem(${JSON.stringify(inj.key)}, ${JSON.stringify(inj.value)})`);
    await P.send('Page.navigate',{url:ORIGIN+ROUTE}); await sleep(10000);
    out.url=await ev('location.href');
    out.result=await ev(`(async()=>{${fs.readFileSync(SNIP,'utf8')}})()`); out.ok=true;
  }catch(e){out.error=e.message}
  finally{try{P.ws.close()}catch(e){} try{await B.send('Target.disposeBrowserContext',{browserContextId})}catch(e){} try{B.ws.close()}catch(e){}}
  process.stdout.write(JSON.stringify(out,null,1)+'\n',()=>process.exit(0));
})().catch(e=>{console.error('ERR '+e.message);process.exit(1)});
