// Full CDP driver to (re)build the Sheet Happens Desk task parts for one item.
// Stages: parts | title | workbook | doc | gridTraps | gridSteps | rubric | labels | targets | checkeval | status
// Env: CIPHER_CDP_PORT (default 9224..), DESK_ITEM, plus per-stage env (NEW_TITLE, WB_PATH, PART, DOC_FILE...)
const http=require('http'); const WS=require('ws'); const fs=require('fs'); const path=require('path');
const KIT='/home/desktopuser/Work/sheet';
const ORIGIN='https://experts.afterquery.com';
const PORTS=process.env.CIPHER_CDP_PORT?[Number(process.env.CIPHER_CDP_PORT)]:[9224,9223,9222];
const ITEM=process.env.DESK_ITEM||'1e2aa322b746c93332cd4a1d325298c5';
const ROUTE=`/projects/sheet-happens?view=expert&tab=desk&item=${ITEM}`;
const STAGE=process.argv[2]||'status';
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
  const ev=async(e)=>{const r=await send('Runtime.evaluate',{expression:`(function(){${e}})()`,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,800));return r.result.value};
  const eva=async(e)=>{const r=await send('Runtime.evaluate',{expression:`(async function(){${e}})()`,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,800));return r.result.value};
  async function clickAt(x,y){await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',clickCount:1,buttons:1});await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',clickCount:1,buttons:1});}
  async function key(k,code,vk){await send('Input.dispatchKeyEvent',{type:'keyDown',key:k,code:code,windowsVirtualKeyCode:vk});await send('Input.dispatchKeyEvent',{type:'keyUp',key:k,code:code,windowsVirtualKeyCode:vk});}
  async function typeText(t){await send('Input.insertText',{text:t});}
  // click an element found by a page-side finder returning {x,y} center (after scrollIntoView)
  async function clickFinder(findExpr){
    const box=await ev(`const el=(${findExpr}); if(!el) return null; el.scrollIntoView({block:'center',inline:'center'}); const r=el.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2,t:(el.textContent||'').slice(0,40)};`);
    if(!box) return null; await sleep(250); await clickAt(box.x,box.y); return box;
  }
  const out={stage:STAGE,item:ITEM};
  try{
    await send('Page.enable');await send('Runtime.enable');await send('DOM.enable');
    for(let i=0;i<5;i++){await send('Page.navigate',{url:ORIGIN+'/'});await sleep(i?5000:3500);const t=await ev('return document.title').catch(()=>'');if(!/checkpoint|verify|just a moment|security/i.test(t||''))break;}
    await ev(`localStorage.setItem(${JSON.stringify(inj.key)}, ${JSON.stringify(inj.value)}); return 1;`);
    await send('Page.navigate',{url:ORIGIN+ROUTE});
    await sleep(9000);
    out.url=await ev('return location.href');
    await ev(`window.__T = el=>(el.textContent||'').replace(/\\s+/g,' ').trim(); return 1;`);
    const T=`el=>(el.textContent||'').replace(/\\s+/g,' ').trim()`;

    // Parts are lazy-mounted at the bottom; scroll the main scroller down in steps to mount them,
    // then activate the "Parts" tab if present.
    async function mountParts(){
      for(let i=0;i<12;i++){
        const found=await ev(`const T=${T}; return [...document.querySelectorAll('button,a,[role=button]')].some(e=>/^\\d+\\.\\s*(Labels|Workbook|Instruction|Golden|Traps|Your steps|Rubric|Trap test)/.test(T(e)));`);
        if(found) break;
        await ev(`const sc=[...document.querySelectorAll('*')].find(e=>e.scrollHeight>e.clientHeight+50 && e.clientHeight>300); if(sc){sc.scrollTop=Math.min(sc.scrollHeight, sc.scrollTop+700);} else {window.scrollBy(0,700);} return sc?sc.scrollTop:window.scrollY;`);
        await sleep(600);
      }
      // click the "Parts" tab if one exists and parts still not shown
      const shown=await ev(`const T=${T}; return [...document.querySelectorAll('button,a,[role=button]')].some(e=>/^\\d+\\.\\s*(Labels|Workbook)/.test(T(e)));`);
      if(!shown){ await clickFinder(`[...document.querySelectorAll('button,[role=tab],a')].find(e=>window.__T(e)==='Parts')`); await sleep(800); }
      return await ev(`const T=${T}; return [...document.querySelectorAll('button,a,[role=button]')].map(T).filter(t=>/^\\d+\\.\\s/.test(t));`);
    }

    if(STAGE==='deskdiag'){
      await send('Page.navigate',{url:ORIGIN+'/projects/sheet-happens?view=expert&tab=desk'});
      await sleep(9000);
      await ev(`window.__T = el=>(el.textContent||'').replace(/\\s+/g,' ').trim(); return 1;`);
      out.body=(await ev(`return document.body.innerText`)).slice(0,1800);
      out.fileInputs=await ev(`return [...document.querySelectorAll('input[type=file]')].map(i=>({name:(i.files&&i.files[0]&&i.files[0].name)||'(none)',acc:i.accept}))`);
      out.textInputs=await ev(`return [...document.querySelectorAll('input[type=text],input:not([type]),textarea')].filter(i=>i.type!=='file').map(i=>({ph:i.getAttribute('placeholder'),val:i.value.slice(0,40)}))`);
      out.selects=await ev(`return [...document.querySelectorAll('select')].map(s=>({val:s.value,opts:[...s.options].map(o=>o.value).slice(0,20)}))`);
      out.startBtn=await ev(`const b=[...document.querySelectorAll('button')].find(e=>/^start$/i.test(window.__T(e))); return b?{disabled:b.disabled}:'no-start'`);
      out.taskCards=await ev(`return [...document.querySelectorAll('[role=listitem],li,a,button')].map(window.__T).filter(t=>/caldwell|millbrook|invoice|coverage|audit/i.test(t)).slice(0,20)`);
    }

    if(STAGE==='newtask'){
      const WB=process.env.WB_PATH; const TITLE=process.env.NEW_TITLE; const SUBJ=process.env.SUBJECT||'logistics';
      await send('Page.navigate',{url:ORIGIN+'/projects/sheet-happens?view=expert&tab=desk'});
      await sleep(9000);
      await ev(`window.__T = el=>(el.textContent||'').replace(/\\s+/g,' ').trim(); return 1;`);
      await ev(`const b=[...document.querySelectorAll('button')].find(e=>/^(Accept All|Reject All)$/i.test(window.__T(e))); if(b)b.click(); return 1;`);
      const BLANK=(process.env.BLANK||'')==='1';
      if(BLANK){
        out.blank=await clickFinder(`[...document.querySelectorAll('button,label,[role=radio],[role=button],div,span,h3,h4')].find(e=>/^start with a blank workbook/i.test(window.__T(e)))`);
        await sleep(1200);
      } else {
        // choose "Bring your own spreadsheet file"
        out.byo=await clickFinder(`[...document.querySelectorAll('button,label,[role=radio],[role=button],div,span,h3,h4')].find(e=>/^bring your own spreadsheet/i.test(window.__T(e)))`);
        await sleep(1200);
        const doc=await send('DOM.getDocument',{depth:-1});
        const q=await send('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type=file]'});
        out.fileInput = q.nodeId ? 'set' : 'not-found';
        if(q.nodeId) await send('DOM.setFileInputFiles',{files:[WB],nodeId:q.nodeId});
        await sleep(2500);
      }
      // set subject-area select
      out.subj=await ev(`const s=[...document.querySelectorAll('select')].find(x=>[...x.options].some(o=>o.value==='logistics')); if(!s)return 'no-select'; const set=Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set; set.call(s,${JSON.stringify(SUBJ)}); s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true})); return 'set:'+s.value;`);
      // set working title: the input with maxLength 200 (the "0 / 200" field)
      out.titleSet=await ev(`const inp=[...document.querySelectorAll('input,textarea')].find(i=>i.type!=='file' && (i.maxLength===200)); if(!inp)return 'no-input'; const proto=inp.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype; const set=Object.getOwnPropertyDescriptor(proto,'value').set; inp.focus(); set.call(inp,${JSON.stringify(TITLE)}); inp.dispatchEvent(new Event('input',{bubbles:true})); inp.dispatchEvent(new Event('change',{bubbles:true})); inp.dispatchEvent(new Event('blur',{bubbles:true})); return 'set:'+inp.value.slice(0,40);`);
      await sleep(1000);
      // verify form state right before Start
      out.preStart=await ev(`const t=[...document.querySelectorAll('input,textarea')].find(i=>i.maxLength===200); const f=document.querySelector('input[type=file]'); const s=[...document.querySelectorAll('select')].find(x=>[...x.options].some(o=>o.value==='logistics')); const b=[...document.querySelectorAll('button')].find(e=>/^start$/i.test(window.__T(e))); return {title:t&&t.value.slice(0,30),file:(f&&f.files&&f.files[0]&&f.files[0].name)||'(none)',subj:s&&s.value,startDisabled:b?b.disabled:'nf'};`);
      out.beforeUrl=await ev('return location.href');
      out.start=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^start$/i.test(window.__T(e)) && !e.disabled)`);
      // poll up to 45s for URL change / toast
      let af=out.beforeUrl;
      for(let k=0;k<15;k++){ await sleep(3000); af=await ev('return location.href'); if(/item=[0-9a-f]{32}/.test(af)) break; }
      out.afterUrl=af;
      out.toast=await ev(`return [...document.querySelectorAll('[role=alert],[role=status],.toast,li')].map(window.__T).filter(t=>t&&/error|fail|required|invalid|try again|too|must/i.test(t)).slice(0,6)`);
      const m=(out.afterUrl||'').match(/item=([0-9a-f]{32})/);
      out.newItem = m ? m[1] : null;
    }

    if(STAGE==='partnames'){
      await mountParts();
      out.parts=await ev(`return [...document.querySelectorAll('button,a,[role=button],h2,h3,h4,div,span')].map(window.__T).filter(t=>/^\\d+\\.\\s/.test(t)).map(t=>t.slice(0,40)).filter((v,i,a)=>a.indexOf(v)===i).slice(0,30)`);
      out.opens=await ev(`return [...document.querySelectorAll('button,a')].map(window.__T).filter(t=>/^open the/i.test(t)).filter((v,i,a)=>a.indexOf(v)===i)`);
    }

    if(STAGE==='status'||STAGE==='parts'){
      out.parts=await mountParts();
      out.controls=await ev(`const T=${T}; return [...document.querySelectorAll('button,a,[role=button]')].map(T).filter(t=>/check everything|hand in|replace workbook|change title|to fix|^Parts$|^Checks$|^Brief$/i.test(t));`);
    }

    if(STAGE==='title'){
      const NEW=process.env.NEW_TITLE;
      out.click=await clickFinder(`[...document.querySelectorAll('button,a')].find(e=>/change title/i.test(window.__T(e)))`);
      await sleep(1200);
      // find the title input (textbox with the old title)
      const set=await eva(`
        const inp=[...document.querySelectorAll('input[type=text],input:not([type]),textarea')].find(i=>/Millbrook|register|coverage|title/i.test(i.value)|| i.getAttribute('placeholder')?.match(/title/i));
        if(!inp) return 'no-input';
        const proto=inp.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;
        const setter=Object.getOwnPropertyDescriptor(proto,'value').set;
        inp.focus(); setter.call(inp, ${JSON.stringify(NEW||'')});
        inp.dispatchEvent(new Event('input',{bubbles:true})); inp.dispatchEvent(new Event('change',{bubbles:true}));
        return 'set:'+inp.value;`);
      out.set=set;
      await sleep(600);
      out.diagBtns=await ev(`return [...document.querySelectorAll('button')].map(window.__T).filter(Boolean).slice(0,60);`);
      out.diagInputs=await ev(`return [...document.querySelectorAll('input,textarea')].map(i=>({tag:i.tagName,type:i.type||'',val:(i.value||'').slice(0,50),ph:i.placeholder||''}));`);
      if((process.env.COMMIT||'')==='enter'){ await key('Enter','Enter',13); }
      // click a Save/Done/confirm button near the input
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^(save|done|update|confirm|rename|set title|save title)$/i.test(window.__T(e)))`);
      await sleep(1500);
      out.titleNow=await ev(`const h=[...document.querySelectorAll('*')].find(e=>e.childElementCount===0 && /Millbrook/i.test(window.__T(e))); return h?window.__T(h):null;`);
    }

    // Generic: open a numbered part, then click its specific "Open the <...>" button.
    // OPENKW env narrows the open-button to the target part (avoids clicking another part's open button).
    async function openPart(numName){
      await mountParts();
      const kw=(process.env.OPENKW||'').replace(/[^a-zA-Z ]/g,'');
      out.partClicked=await clickFinder(`[...document.querySelectorAll('button,a,[role=button]')].find(e=>new RegExp(${JSON.stringify(numName)}).test(window.__T(e)))`);
      await sleep(1500);
      const cond = kw ? `/^open the /i.test(window.__T(e)) && /${kw}/i.test(window.__T(e))` : `/^open the /i.test(window.__T(e))`;
      out.openBtn=await clickFinder(`[...document.querySelectorAll('button,a')].find(e=>${cond})`);
      await sleep(1600);
      return out.openBtn;
    }

    if(STAGE==='evalfile'){ await mountParts(); if(process.env.PART){ out.open=await openPart(process.env.PART); await sleep(1500);} out.res=await ev(fs.readFileSync(process.env.JS_FILE,'utf8')); }

    if(STAGE==='probe'){
      const P=process.env.PART||'3\\.\\s*Instruction';
      out.opened=await openPart(P);
      out.editors=await ev(`
        const ces=[...document.querySelectorAll('[contenteditable=true],[contenteditable=""]')].map(e=>({tag:e.tagName,cls:(e.className||'').toString().slice(0,40),txt:(e.innerText||'').slice(0,120)}));
        const tas=[...document.querySelectorAll('textarea')].map(e=>({val:(e.value||'').slice(0,80)}));
        const grids=[...document.querySelectorAll('[role=grid],table')].length;
        const opens=[...document.querySelectorAll('button')].map(window.__T).filter(t=>/open the|close|save|add|row|more/i.test(t)).slice(0,20);
        const combos=[...document.querySelectorAll('[role=combobox]')].map(e=>({al:e.getAttribute('aria-label'),val:window.__T(e).slice(0,30)}));
        const sels=[...document.querySelectorAll('select')].map(e=>({al:e.getAttribute('aria-label'),val:e.value,opts:[...e.options].map(o=>o.value).slice(0,12)}));
        const inps=[...document.querySelectorAll('input')].filter(i=>i.type!=='file').map(e=>({al:e.getAttribute('aria-label'),ph:e.getAttribute('placeholder'),type:e.type,val:(e.value||'').slice(0,20)}));
        return {contenteditables:ces, textareas:tas, grids, buttons:opens, combos, sels, inps};`);
    }

    // ---- grid cell helpers ----
    const cellBox=async(ri,ci)=>ev(`
      const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop(); if(!g)return null;
      const rows=[...g.querySelectorAll('[role=row],tr')]; const r=rows[${ri}]; if(!r)return null;
      const cells=[...r.querySelectorAll('[role=gridcell],[role=columnheader],td,th')]; const c=cells[${ci}]; if(!c)return null;
      c.scrollIntoView({block:'center',inline:'center'}); const b=c.getBoundingClientRect(); return {x:b.x+b.width/2,y:b.y+b.height/2};`);
    async function fillTextCell(ri,ci,text){
      let b=await cellBox(ri,ci); if(!b) return 'no-cell';
      await clickAt(b.x,b.y); await sleep(200);
      await key('Enter','Enter',13); await sleep(250);
      const sel=await ev(`const a=document.activeElement; if(a&&(a.tagName==='TEXTAREA'||a.tagName==='INPUT')){a.select();return a.tagName;} return 'noedit:'+(a&&a.tagName);`);
      if(text===''){ await key('Delete','Delete',46); } else { await typeText(text); } await sleep(120);
      // commit by clicking the row-number cell (col 0)
      let b0=await cellBox(ri,0); if(b0){await clickAt(b0.x,b0.y);} await sleep(180);
      return sel;
    }
    async function fillSelectCell(ri,ci,code){
      return ev(`
        const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop();
        const rows=[...g.querySelectorAll('[role=row],tr')]; const c=[...rows[${ri}].querySelectorAll('[role=gridcell],[role=columnheader],[role=rowheader],td,th')][${ci}];
        const s=c&&c.querySelector('select'); if(!s)return 'no-select';
        const nat=s.getattribute&&s.getAttribute('data-react')?null:1;
        const setter=Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set; setter.call(s, ${JSON.stringify(code)});
        s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true}));
        return 'set:'+s.value;`);
    }

    if(STAGE==='celltest'){
      const P=process.env.PART; out.open=await openPart(P);
      const [ri,ci]=(process.env.CELL||'1,1').split(',').map(Number);
      out.res=await fillTextCell(ri,ci,process.env.CTXT||'TESTVALUE');
      await sleep(500);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2200);
    }

    if(STAGE==='gridfill'){
      const P=process.env.PART; const SPEC=JSON.parse(fs.readFileSync(process.env.SPEC,'utf8'));
      out.open=await openPart(P);
      // ensure enough data rows exist (data rows = total rows - 1 header)
      const need=SPEC.rows.length;
      const dataRows=()=>ev(`const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop(); return g?[...g.querySelectorAll('[role=row],tr')].length-1:0;`);
      out.rowsBefore=await dataRows();
      let guard=0;
      while((await dataRows())<need && guard++<30){
        const added=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^(\\+\\s*)?Row$/i.test(window.__T(e))||/^More rows$/i.test(window.__T(e)))`);
        if(!added) break; await sleep(500);
      }
      out.rowsAfter=await dataRows();
      out.log=[];
      const SELONLY=(process.env.SELONLY||'')==='1';
      for(let i=0;i<SPEC.rows.length;i++){
        const ri=i+1; const row=SPEC.rows[i]; const rlog={ri};
        for(const ci of Object.keys(row)){
          const v=row[ci]; const isSel=v && typeof v==='object' && 'sel' in v;
          if(SELONLY && !isSel) continue;
          if(isSel){ rlog[ci]=await fillSelectCell(ri,Number(ci),v.sel); }
          else { rlog[ci]=await fillTextCell(ri,Number(ci),String(v)); }
        }
        out.log.push(rlog);
      }
      await sleep(600);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2500);
    }

    if(STAGE==='waitstart'){
      const KEY=inj.key;
      const estat=async()=>JSON.parse(await ev(`
        const tok=JSON.parse(localStorage.getItem(${JSON.stringify(KEY)})).stsTokenManager.accessToken;
        const inp=encodeURIComponent(JSON.stringify({"0":{"json":{"taskId":"${ITEM}"}}}));
        const r=await fetch('/api/studio-trpc/dataStudio.sheet-happens.host.evalStatus?batch=1&input='+inp,{headers:{authorization:'Bearer '+tok}});
        const j=await r.json(); const d=j[0].result.data.json;
        return JSON.stringify({canStart:d.expert.canStart, used:d.expert.taskChecks.used, run:d.run&&d.run.status, reason:(d.expert.blockedReason||'').slice(0,90)});`));
      await ev(`const b=[...document.querySelectorAll('button')].find(e=>/^(Accept All|Reject All)$/i.test(window.__T(e))); if(b)b.click(); return 1;`);
      out.polls=[]; let ready=false;
      for(let k=0;k<26;k++){
        let s; try{ s=await estat(); }catch(e){ s={err:String(e).slice(0,50)}; }
        out.polls.push({k,...s}); console.error('poll'+k,JSON.stringify(s));
        if(s.run==='running'){ out.result='run-already-active'; ready=false; break; }
        if(s.canStart===true){ ready=true; break; }
        await sleep(170000);
      }
      if(ready){
        let dis=await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))); return mc?mc.disabled:'nf';`);
        for(let k=0;k<10 && dis!==false;k++){ await sleep(4000); dis=await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))); return mc?mc.disabled:'nf';`); }
        out.btnDisabled=dis;
        if(dis===false){
          out.click=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e)))`);
          await sleep(3500);
          out.confirm=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^(start|confirm|run|yes|start the check|start model check)$/i.test(window.__T(e)) && !/^start the model check$/i.test(window.__T(e)))`);
          await sleep(9000);
          out.post=await estat();
          out.result=(out.post.used>1||out.post.run==='running')?'STARTED':'clicked-but-unconfirmed';
        } else out.result='button-disabled:'+dis;
      } else if(!out.result){ out.result='timeout-waiting-checks'; }
    }

    if(STAGE==='mcprobe'){
      // click "Start the model check" then dump every visible dialog + its buttons
      out.click=await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))); if(!mc)return 'nf'; if(mc.disabled)return 'disabled'; mc.scrollIntoView({block:'center'}); mc.click(); return 'clicked';`);
      await sleep(3000);
      out.dialogs=await ev(`return [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter(e=>e.offsetParent).map(d=>({text:window.__T(d).slice(0,300), btns:[...d.querySelectorAll('button,[role=button]')].map(b=>({t:window.__T(b).slice(0,40),dis:b.disabled}))}))`);
      out.allNewBtns=await ev(`return [...document.querySelectorAll('button,[role=button]')].filter(e=>e.offsetParent).map(e=>({t:window.__T(e).slice(0,40),dis:e.disabled})).filter(b=>b.t && /start|confirm|run|yes|proceed|begin|check|continue|ok|got it|acknowledge/i.test(b.t)).slice(0,20)`);
      out.checkboxes=await ev(`return [...document.querySelectorAll('input[type=checkbox],[role=checkbox]')].filter(e=>e.offsetParent).map(e=>({checked:e.checked||e.getAttribute('aria-checked'),label:window.__T(e.closest('label')||e.parentElement||e).slice(0,60)}))`);
      out.bodyTail=(await ev(`return document.body.innerText`)).slice(-1200);
    }

    if(STAGE==='handin'){
      // ONLY on the user's explicit go for THIS task. Real mouse click on "Hand in"; then dump dialogs.
      // HANDIN_CONFIRM=<exact button text> clicks that button inside the open dialog (second step).
      await sleep(4000);
      if(!process.env.HANDIN_CONFIRM){
        out.click=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^hand in$/i.test((e.innerText||'').trim())&&e.offsetParent&&!e.disabled)`);
      } else {
        out.click=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^hand in$/i.test((e.innerText||'').trim())&&e.offsetParent&&!e.disabled)`);
        await sleep(3000);
        const C=JSON.stringify(process.env.HANDIN_CONFIRM);
        out.confirm=await clickFinder(`[...document.querySelectorAll('[role=dialog] button,[role=alertdialog] button')].filter(e=>e.offsetParent).find(e=>window.__T(e)===${C})`);
      }
      await sleep(5000);
      out.dialogs=await ev(`return [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter(e=>e.offsetParent).map(d=>({text:window.__T(d).slice(0,1500),btns:[...d.querySelectorAll('button,[role=button]')].map(b=>({t:window.__T(b).slice(0,50),dis:b.disabled})),inputs:[...d.querySelectorAll('input,textarea,select,[role=checkbox]')].map(i=>({type:i.type||i.getAttribute('role'),val:(i.value||'').slice(0,60),checked:i.checked||i.getAttribute('aria-checked'),ph:i.placeholder||''}))}))`);
      out.lines=await ev(`return document.body.innerText.split(String.fromCharCode(10)).filter(l=>/handed in|not handed|ready to hand|read only|in review|submitted/i.test(l)).slice(0,8)`);
    }

    if(STAGE==='modelcheck'){
      const TOK=fs.readFileSync(path.join(KIT,'idtoken.txt'),'utf8').trim();
      const estat=async()=>{const e=`(async()=>{const inp=encodeURIComponent(JSON.stringify({"0":{"json":{"taskId":"${ITEM}"}}}));const r=await fetch('/api/studio-trpc/dataStudio.sheet-happens.host.evalStatus?batch=1&input='+inp,{headers:{authorization:'Bearer ${TOK}'}});const j=await r.json();const d=j[0].result.data.json;return JSON.stringify({canStart:d.expert.canStart,reason:d.expert.blockedReason,used:d.expert.taskChecks.used,running:!!d.run&&d.run.status})})()`;return JSON.parse(await ev(`return ${e}`));};
      await ev(`const b=[...document.querySelectorAll('button')].find(e=>/^(Accept All|Reject All)$/i.test(window.__T(e))); if(b)b.click(); return 1;`);
      out.pre=await estat();
      const active=['running','queued'].includes(out.pre.running);
      if(active){ out.result='run-already-active'; }
      else if(!out.pre.canStart){ out.result='cannot-start: '+(out.pre.reason||'canStart false'); }
      else {
        // direct-click Start the model check (NEVER Check everything)
        await ev(`const t=[...document.querySelectorAll('button,[role=button],[role=tab]')].find(e=>/^model check$/i.test(window.__T(e))); if(t)t.click(); return 1;`); await sleep(3500);
        await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))&&e.offsetParent); if(mc)mc.scrollIntoView({block:'center'}); return 1;`); await sleep(800);
        let dis=await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))); return mc?mc.disabled:'nf';`);
        for(let k=0;k<6 && dis!==false; k++){ await sleep(4000); dis=await ev(`const mc=[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e))); return mc?mc.disabled:'nf';`); }
        out.btnDisabled=dis;
        if(dis===false){
          out.click=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^start the model check$/i.test(window.__T(e)))`);
          await sleep(3500);
          out.confirm=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^(start|confirm|run|yes|start the check|start model check|start the model check)$/i.test(window.__T(e)) && !/^start the model check$/i.test(window.__T(e)))`);
          await sleep(9000);
          out.post=await estat();
          out.result=(out.post.used>out.pre.used||out.post.running)?'STARTED':'clicked-but-unconfirmed';
        } else out.result='button-disabled:'+dis;
      }
    }

    if(STAGE==='discard'){
      await mountParts();
      // try opening a "More" menu first (discard may live there)
      out.more=await ev(`const m=[...document.querySelectorAll('button,[role=button]')].find(e=>e.getAttribute('aria-label')==='More'); if(m){m.click();return 'more-clicked';} return 'no-more';`);
      await sleep(900);
      // direct JS click on the Discard draft control
      out.click=await ev(`const b=[...document.querySelectorAll('button,[role=button],[role=menuitem]')].find(e=>/^discard draft$/i.test(window.__T(e))); if(!b)return 'not-found'; b.scrollIntoView({block:'center'}); b.click(); return 'clicked@'+(b.getBoundingClientRect().y|0);`);
      await sleep(1800);
      // dump any dialog that appeared
      out.dialog=await ev(`const dlg=[...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter(e=>e.offsetParent).pop(); if(!dlg)return 'no-dialog'; return {text:window.__T(dlg).slice(0,200), btns:[...dlg.querySelectorAll('button,[role=button]')].map(b=>({t:window.__T(b).slice(0,30),box:b.getBoundingClientRect().x|0}))};`);
      out.nearby=await ev(`return [...document.querySelectorAll('button,[role=button],[role=menuitem]')].map(e=>window.__T(e)).filter(t=>/discard|confirm|sure|cancel|yes|keep|delete|really/i.test(t)).slice(0,12)`);
      out.toasts=await ev(`return [...document.querySelectorAll('[data-sonner-toast],[role=status],[role=alert],li')].map(window.__T).filter(Boolean).slice(0,8)`);
      // confirm popover has "Discard draft" + "Cancel"; find the Cancel, then its sibling Discard
      out.confirm=await ev(`const cancel=[...document.querySelectorAll('button,[role=button]')].find(e=>/^cancel$/i.test(window.__T(e)) && e.offsetParent); if(!cancel)return 'no-cancel'; let box=cancel; for(let i=0;i<5 && box.parentElement;i++){box=box.parentElement; const d=[...box.querySelectorAll('button,[role=button]')].find(e=>/^discard draft$/i.test(window.__T(e))); if(d){d.click(); return 'confirmed';}} return 'no-sibling-discard';`);
      await sleep(2800);
      out.afterUrl=await ev('return location.href');
      out.gone=await ev(`return !document.body.innerText.includes('Discard draft')`);
    }

    if(STAGE==='scanctrl'){
      await mountParts();
      out.discardish=await ev(`return [...document.querySelectorAll('button,a,[role=button],[role=menuitem]')].map(e=>({t:window.__T(e).slice(0,40),al:e.getAttribute('aria-label'),title:e.getAttribute('title')})).filter(b=>/discard|delete|archive|remove|trash|abandon|drop|bin/i.test((b.t||'')+(b.al||'')+(b.title||'')))`);
      out.iconBtns=await ev(`return [...document.querySelectorAll('button')].filter(b=>!window.__T(b)).map(b=>({al:b.getAttribute('aria-label'),title:b.getAttribute('title'),cls:(b.className||'').toString().slice(0,30)})).filter(b=>b.al||b.title).slice(0,40)`);
      // click an overflow/more menu if present then re-scan
      out.menuOpen=await ev(`const m=[...document.querySelectorAll('button,[role=button]')].find(e=>/^(more|options|menu|\\u22ee|\\u2026)$/i.test(window.__T(e))||/more|options|menu|overflow/i.test(e.getAttribute('aria-label')||'')); if(m){m.click();return (m.getAttribute('aria-label')||window.__T(m));} return 'none';`);
      await sleep(900);
      out.afterMenu=await ev(`return [...document.querySelectorAll('[role=menuitem],button,a')].map(e=>({t:window.__T(e).slice(0,30),al:e.getAttribute('aria-label')})).filter(b=>/discard|delete|archive|remove|trash|abandon/i.test((b.t||'')+(b.al||'')))`);
    }

    if(STAGE==='subjopts'){
      await send('Page.navigate',{url:ORIGIN+'/projects/sheet-happens?view=expert&tab=desk'});
      await sleep(9000);
      await ev(`window.__T = el=>(el.textContent||'').replace(/\\s+/g,' ').trim(); return 1;`);
      out.opts=await ev(`return [...document.querySelectorAll('select')].map(s=>[...s.options].map(o=>o.value+'='+o.text))`);
    }

    if(STAGE==='mytasks'){
      // READ-ONLY: open My tasks and return its visible text.
      await send('Page.navigate',{url:ORIGIN+'/projects/sheet-happens?view=expert&tab=desk'});
      await sleep(9000);
      out.navClick=await ev(`const b=[...document.querySelectorAll('button,a,[role=tab]')].find(e=>/^my tasks$/i.test((e.innerText||'').trim())); if(b){b.click();return 'clicked';} return 'none';`);
      await sleep(7000);
      out.text=await ev(`return document.body.innerText`);
    }

    if(STAGE==='scrapedrafts'){
      await send('Page.navigate',{url:ORIGIN+'/projects/sheet-happens?view=expert&tab=desk'});
      await sleep(9000);
      await ev(`window.__T = el=>(el.textContent||'').replace(/\\s+/g,' ').trim(); return 1;`);
      // try to open a "My tasks"/"Drafts"/"Tasks" view if present
      out.navClick=await ev(`const b=[...document.querySelectorAll('button,a,[role=tab]')].find(e=>/^(my tasks|drafts|your tasks|tasks)$/i.test(window.__T(e))); if(b){b.click();return window.__T(b);} return 'none';`);
      await sleep(4000);
      out.anchors=await ev(`return [...document.querySelectorAll('a[href*="item="]')].map(a=>({href:a.getAttribute('href'),txt:window.__T(a).slice(0,80)}))`);
      out.aqrows=await ev(`return [...document.querySelectorAll('*')].filter(e=>e.childElementCount<=6 && /AQ-SHEET-\\d+/.test(e.textContent||'')).map(window.__T).filter((v,i,a)=>a.indexOf(v)===i).slice(0,20)`);
      out.bodyHas=await ev(`return (document.body.innerText.match(/AQ-SHEET-\\d+/g)||[])`);
      out.allBtns=await ev(`return [...document.querySelectorAll('button,a,[role=menuitem],[role=button]')].map(e=>({t:window.__T(e).slice(0,30),al:e.getAttribute('aria-label')})).filter(b=>b.t||b.al).slice(0,60)`);
      // find the row element for the target AQ number, dump its controls
      const AQ=process.env.AQ||'AQ-SHEET-02642';
      out.rowCtrls=await ev(`const row=[...document.querySelectorAll('*')].find(e=>e.childElementCount>0 && e.childElementCount<=12 && (e.textContent||'').includes(${JSON.stringify(AQ)}) && [...e.querySelectorAll('button,a,[role=button]')].length); if(!row)return 'no-row'; return {rowtxt:window.__T(row).slice(0,80), btns:[...row.querySelectorAll('button,a,[role=button]')].map(b=>({t:window.__T(b).slice(0,24),al:b.getAttribute('aria-label'),title:b.getAttribute('title')}))};`);
    }

    if(STAGE==='labelsall'){
      const SPEC=JSON.parse(fs.readFileSync(process.env.SPEC,'utf8')); // {combos:{al:optText}, multi:{al:[...]}, time:n, aiuse:str}
      out.open=await openPart('1\\.\\s*Labels');
      out.combolog={};
      const pick=async(al,opt)=>{
        await ev(`const c=[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(al)}); if(c)c.scrollIntoView({block:'center'}); return 1;`);
        await sleep(250);
        await clickFinder(`[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(al)})`);
        await sleep(1100);
        const r=await ev(`const o=[...document.querySelectorAll('[role=option],[role=menuitem]')].filter(e=>e.offsetParent).find(e=>window.__T(e)===${JSON.stringify(opt)}||window.__T(e).startsWith(${JSON.stringify(opt)})); if(!o)return 'no-opt'; o.click(); return 'picked';`);
        await ev(`document.body.click(); return 1;`); await sleep(500);
        return r;
      };
      for(const al of Object.keys(SPEC.combos||{})){ out.combolog[al]=await pick(al,SPEC.combos[al]); }
      for(const al of Object.keys(SPEC.multi||{})){ out.combolog[al]=[]; for(const opt of SPEC.multi[al]){ out.combolog[al].push(await pick(al,opt)); } }
      // Time spent (hours) number input
      if(SPEC.time!=null){
        out.timeSet=await ev(`const i=[...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')==='Time spent (hours)'||x.type==='number'); if(!i)return 'no-time'; const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; i.focus(); s.call(i,String(${JSON.stringify(SPEC.time)})); i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true})); i.dispatchEvent(new Event('blur',{bubbles:true})); return 'set:'+i.value;`);
      }
      // AI use textarea (the first empty, non-captcha textarea)
      if(SPEC.aiuse){
        out.aiSet=await ev(`const tas=[...document.querySelectorAll('textarea')].filter(t=>!(t.value||'').match(/^[0-9A-Za-z_-]{30,}$/)); const t=tas.find(x=>/ai use/i.test(x.getAttribute('aria-label')||'')||/ai use/i.test((x.closest('label,div,section')||document.body).innerText||'')) || tas.find(x=>!x.value); if(!t)return 'no-ta'; const s=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set; t.focus(); s.call(t,${JSON.stringify(SPEC.aiuse)}); t.dispatchEvent(new Event('input',{bubbles:true})); t.dispatchEvent(new Event('change',{bubbles:true})); t.dispatchEvent(new Event('blur',{bubbles:true})); return 'set:'+t.value.slice(0,30);`);
      }
      await sleep(600);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2200);
      // report field states
      out.state=await ev(`const combos=[...document.querySelectorAll('[role=combobox]')].map(e=>({al:e.getAttribute('aria-label'),val:window.__T(e).slice(0,24)})); const time=(([...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')==='Time spent (hours)'||x.type==='number')||{}).value); return {combos,time};`);
    }

    if(STAGE==='comboopts'){
      out.open=await openPart('1\\.\\s*Labels');
      const als=(process.env.ALS||'Category,Workbook type,Kind of task,Main ask,Where the decisive fact lives').split(',');
      out.combos={};
      for(const al of als){
        await ev(`const c=[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(al)}); if(c){c.scrollIntoView({block:'center'});} return 1;`);
        await sleep(300);
        await clickFinder(`[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(al)})`);
        await sleep(1400);
        out.combos[al]=await ev(`return [...document.querySelectorAll('[role=option],[role=menuitem],[role=listbox] *')].filter(e=>e.offsetParent && window.__T(e) && !/^(Home|Chat|Apply|Training|Payments|Referrals|Documents|Profile)$/.test(window.__T(e))).map(window.__T).filter((v,i,a)=>a.indexOf(v)===i).slice(0,30)`);
        await ev(`const esc=new KeyboardEvent('keydown',{key:'Escape',bubbles:true});document.activeElement&&document.activeElement.dispatchEvent(esc);document.body.click(); return 1;`); await sleep(500);
      }
    }

    if(STAGE==='labelset'){
      const AL=process.env.COMBO; const OPT=process.env.OPTTEXT;
      out.open=await openPart('1\\.\\s*Labels');
      out.before=await ev(`const b=[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(AL)}); return b?window.__T(b):'no-combo';`);
      out.click=await clickFinder(`[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(AL)})`);
      await sleep(900);
      out.opts=await ev(`return [...document.querySelectorAll('[role=option],li,[role=menuitem]')].filter(e=>e.offsetParent).map(window.__T).filter(Boolean).slice(0,20);`);
      out.pick=await clickFinder(`[...document.querySelectorAll('[role=option],li,[role=menuitem]')].filter(e=>e.offsetParent).find(e=>window.__T(e)===${JSON.stringify(OPT)}||window.__T(e).startsWith(${JSON.stringify(OPT)}))`);
      await sleep(900);
      out.after=await ev(`const b=[...document.querySelectorAll('[role=combobox]')].find(e=>e.getAttribute('aria-label')===${JSON.stringify(AL)}); return b?window.__T(b):'no-combo';`);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(1800);
    }

    if(STAGE==='checkall'){
      const TOK=fs.readFileSync(path.join(KIT,'idtoken.txt'),'utf8').trim();
      await ev(`const b=[...document.querySelectorAll('button')].find(e=>/^(Accept All|Reject All)$/i.test(window.__T(e))); if(b)b.click(); return 1;`);
      await sleep(800);
      await mountParts();
      out.clickCheck=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>/^check everything$/i.test(window.__T(e)))`);
      const qa=`(async()=>{const inp=encodeURIComponent(JSON.stringify({"0":{"json":{"taskId":"${ITEM}"}}}));const r=await fetch('/api/studio-trpc/dataStudio.sheet-happens.host.deskQaLatest?batch=1&input='+inp,{headers:{authorization:'Bearer ${TOK}'}});const j=await r.json();return JSON.stringify(j[0].result.data.json.report);})()`;
      out.poll=[];
      for(let k=0;k<20;k++){
        await sleep(24000);
        let rep; try{ rep=JSON.parse(await ev(`return ${qa}`)); }catch(e){ out.poll.push({k,err:String(e).slice(0,60)}); continue; }
        const blocks=(rep.items||[]).filter(i=>i.level==='blocks').map(b=>b.id+': '+(b.message||'').slice(0,110));
        const advice=(rep.items||[]).filter(i=>i.level==='advice').map(b=>b.id+': '+(b.message||'').slice(0,90));
        const running=(rep.items||[]).some(i=>/still running|is running/i.test(i.message||''));
        out.poll.push({k, ready:rep.ready, judge:rep.judge, running, nblocks:blocks.length, blocks, advice});
        if(rep.ready && !running && rep.judge!=='notRun') break;
      }
    }

    if(STAGE==='rubricdel'){
      out.open=await openPart('7\\.\\s*Rubric');
      const nums=(process.env.DEL||'').split(',').map(s=>s.trim()).filter(Boolean);
      out.deleted=[];
      for(const n of nums){   // delete highest-numbered first (caller orders them)
        const r=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].find(e=>e.getAttribute('aria-label')==='Remove criterion ${n}')`);
        out.deleted.push({n,clicked:!!r}); await sleep(900);
      }
      out.nCrit=await ev(`return [...document.querySelectorAll('input')].filter(x=>/^Criterion \\d+$/.test(x.getAttribute('aria-label')||'')).length;`);
      await sleep(400);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2200);
    }

    if(STAGE==='settols'){
      // set only the "Allowed difference for criterion N" field for every criterion from the spec
      const SPEC=JSON.parse(fs.readFileSync(process.env.SPEC,'utf8'));
      out.open=await openPart('7\\.\\s*Rubric');
      out.log=[];
      for(let i=0;i<SPEC.length;i++){
        const n=i+1; const tol=SPEC[i].tol;
        if(tol===undefined||tol===null) { out.log.push({n,skip:1}); continue; }
        const r=await ev(`const el=[...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')==='Allowed difference for criterion ${n}'); if(!el)return 'no-field'; const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; el.focus(); s.call(el,${JSON.stringify(String(tol))}); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); el.dispatchEvent(new Event('blur',{bubbles:true})); return el.value;`);
        out.log.push({n,tol:r});
      }
      await sleep(500);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2200);
    }

    if(STAGE==='critedit'){
      // set only the TEXT (and optionally allowed-difference) of one criterion; leave type/trap intact
      out.open=await openPart('7\\.\\s*Rubric');
      const N=Number(process.env.CRIT_N); const TXT=process.env.CRIT_TEXT; const AD=process.env.ALLOWDIFF;
      out.set=await ev(`
        const setV=(al,val)=>{const el=[...document.querySelectorAll('input,textarea')].find(x=>x.getAttribute('aria-label')===al); if(!el)return 'no:'+al; const proto=el.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype; const s=Object.getOwnPropertyDescriptor(proto,'value').set; el.focus(); s.call(el,val); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); el.dispatchEvent(new Event('blur',{bubbles:true})); return 'ok';};
        const a=setV('Criterion ${N}', ${JSON.stringify(TXT||'')});
        let b='skip'; ${AD!==undefined?`b=setV('Allowed difference for criterion ${N}', ${JSON.stringify(AD||'')});`:''}
        return {text:a, allowdiff:b};`);
      await sleep(500);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2200);
    }

    if(STAGE==='rubric'){
      const SPEC=JSON.parse(fs.readFileSync(process.env.SPEC,'utf8'));
      out.open=await openPart('7\\.\\s*Rubric');
      // ensure enough criterion cards exist; add more if needed
      const nCrit=()=>ev(`return [...document.querySelectorAll('input')].filter(x=>/^Criterion \\d+$/.test(x.getAttribute('aria-label')||'')).length;`);
      out.critBefore=await nCrit(); let guard=0;
      while((await nCrit())<SPEC.length && guard++<60){
        const a=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^add a criterion$/i.test(window.__T(e)))`);
        if(!a){ out.addFail=true; break; } await sleep(700);
      }
      out.critAfter=await nCrit();
      out.log=[];
      const START=Number(process.env.START||'1'); // 1-based; only set criteria from START..end (leaves earlier cards untouched)
      for(let i=START-1;i<SPEC.length;i++){
        const n=i+1; const c=SPEC[i];
        const want=c.type==='trap'?'A trap':'Your answer';
        const r=await ev(`
          const setI=(al,val)=>{const el=[...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')===al); if(!el)return 'no:'+al; const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; el.focus(); s.call(el,val); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); return 'ok';};
          const rt=setI('Criterion ${n}', ${JSON.stringify(c.text)});
          const inp=[...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')==='Criterion ${n}');
          let anc=inp; while(anc && !(anc.querySelectorAll && [...anc.querySelectorAll('button')].some(b=>/^(Your answer|A trap)$/.test((b.textContent||'').trim())))) anc=anc.parentElement;
          let cls='no-card';
          if(anc){ const btn=[...anc.querySelectorAll('button')].find(b=>(b.textContent||'').trim()===${JSON.stringify(want)}); if(btn){btn.click(); cls='clicked';} }
          return {rt, cls};`);
        let selres=null;
        if(c.type==='trap'){
          await sleep(200);
          selres=await ev(`const s=[...document.querySelectorAll('select')].find(x=>x.getAttribute('aria-label')==='Which trap criterion ${n} checks'); if(!s)return 'no-sel'; const setter=Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set; setter.call(s,'${c.trap}'); s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true})); return 'sel:'+s.value;`);
        }
        let tolres=null;
        if(c.tol!==undefined && c.tol!==null && String(c.tol)!==''){
          tolres=await ev(`const el=[...document.querySelectorAll('input')].find(x=>x.getAttribute('aria-label')==='Allowed difference for criterion ${n}'); if(!el)return 'no-tol'; const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; el.focus(); s.call(el,${JSON.stringify(String(c.tol))}); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); el.dispatchEvent(new Event('blur',{bubbles:true})); return 'tol:'+el.value;`);
        }
        out.log.push({n, type:c.type, ...r, selres, tolres});
      }
      await sleep(700);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2800);
    }

    if(STAGE==='trimrows'){
      const P=process.env.PART; const TARGET=Number(process.env.TARGET_ROWS||'0');
      out.open=await openPart(P);
      const dataRows=()=>ev(`const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop(); return g?[...g.querySelectorAll('[role=row],tr')].length-1:0;`);
      out.before=await dataRows();
      let guard=0;
      while((await dataRows())>TARGET && guard++<40){
        const r=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^\\u2212\\s*Row$/.test(window.__T(e))||/^-\\s*Row$/.test(window.__T(e))||/^Remove( last)? row$/i.test(window.__T(e)))`);
        if(!r){ out.noMinus=true; break; } await sleep(450);
      }
      out.after=await dataRows();
      await sleep(400);
      out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
      await sleep(2000);
    }

    if(STAGE==='gridinfo'){
      const P=process.env.PART;
      out.open=await openPart(P);
      out.selOpts=await ev(`
        const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop();
        if(!g) return 'no-grid';
        const sels=[...g.querySelectorAll('select')];
        const seen={}; const res=[];
        for(const s of sels){ const al=s.getAttribute('aria-label')||('col'+(res.length)); if(seen[al])continue; seen[al]=1; res.push({al, opts:[...s.options].map(o=>({v:o.value,t:(o.textContent||'').trim()}))}); }
        return res;`);
      out.grid=await ev(`
        const g=[...document.querySelectorAll('[role=grid],table')].filter(e=>e.offsetParent).pop();
        if(!g) return 'no-grid';
        const rows=[...g.querySelectorAll('[role=row],tr')];
        return rows.slice(0,12).map((r,ri)=>{
          const cells=[...r.querySelectorAll('[role=gridcell],[role=columnheader],td,th')];
          return cells.map((c,ci)=>({i:ci, sel:!!c.querySelector('select'), txt:(c.textContent||'').replace(/\\s+/g,' ').trim().slice(0,22)}));
        });`);
    }

    if(STAGE==='doc'){
      const P=process.env.PART; const FILE=process.env.DOC_FILE;
      const content=fs.readFileSync(FILE,'utf8').replace(/\s+$/,'');
      out.open=await openPart(P);
      const pickCE=`[...document.querySelectorAll('.cm-content,[contenteditable=true]')].filter(e=>e.offsetParent).pop()`;
      out.before=await ev(`const el=${pickCE}; return el?(el.innerText||'').slice(0,60):'no-editor';`);
      out.sel=await ev(`const el=${pickCE}; if(!el)return 'no-editor'; el.focus(); const s=getSelection(); s.removeAllRanges(); const r=document.createRange(); r.selectNodeContents(el); s.addRange(r); return 'selected';`);
      if(out.sel==='no-editor'){ out.ok=false; }
      else {
        await sleep(300);
        if(process.env.DOC_CTRLA){ // CodeMirror renders only visible lines: clear with real Ctrl+A + Delete
          for(let k=0;k<2;k++){ await send('Input.dispatchKeyEvent',{type:'keyDown',key:'a',code:'KeyA',windowsVirtualKeyCode:65,modifiers:2}); await send('Input.dispatchKeyEvent',{type:'keyUp',key:'a',code:'KeyA',windowsVirtualKeyCode:65,modifiers:2}); await sleep(200); await key('Delete','Delete',46); await sleep(300); }
          out.cleared=await ev(`const el=${pickCE}; return el?(el.innerText||'').trim().length:-1;`);
        }
        await typeText(content);
        await sleep(900);
        out.afterLen=await ev(`const el=${pickCE}; return el?(el.innerText||'').length:0;`);
        out.save=await clickFinder(`[...document.querySelectorAll('button')].find(e=>/^save$/i.test(window.__T(e)))`);
        await sleep(2500);
      }
    }

    if(STAGE==='workbook'){
      const WB=process.env.WB_PATH||path.join(KIT,'tasks/dm-coverage-audit/workbook.xlsx');
      out.before=await ev(`const b=[...document.querySelectorAll('input[type=file]')]; return b.length;`);
      out.click=await clickFinder(`[...document.querySelectorAll('button,a')].find(e=>/replace workbook/i.test(window.__T(e)))`);
      await sleep(1500);
      // locate the file input and set the file via CDP
      const doc=await send('DOM.getDocument',{depth:-1});
      const q=await send('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type=file]'});
      if(!q.nodeId){ out.fileInput='not-found'; }
      else { await send('DOM.setFileInputFiles',{files:[WB],nodeId:q.nodeId}); out.fileInput='set:'+WB; }
      await sleep(1800);
      out.modalBtns=await ev(`return [...document.querySelectorAll('button,[role=button]')].filter(e=>e.offsetParent).map(window.__T).filter(Boolean).slice(0,30);`);
      // importWorkbook answers {status:"replace"} and the page then shows Cancel / Replace: wait for the EXACT
      // "Replace" button (clicking earlier hit the transient "Uploading…" button and the replace never happened)
      out.confirm=null;
      for(let k=0;k<15 && !out.confirm;k++){
        await sleep(2000);
        out.confirm=await clickFinder(`[...document.querySelectorAll('button,[role=button]')].filter(e=>e.offsetParent).find(e=>/^replace$/i.test(window.__T(e).trim()))`);
      }
      // poll for upload completion / errors
      out.poll=[];
      for(let k=0;k<12;k++){
        await sleep(3000);
        const s=await ev(`
          const bt=[...document.querySelectorAll('button')].map(window.__T);
          const uploading=bt.some(t=>/uploading/i.test(t));
          const body=document.body.innerText;
          const err=(body.match(/[^\\n]*(could not|couldn't|failed|invalid|error|not a valid|rejected|too (large|big)|unsupported)[^\\n]*/i)||[])[0]||null;
          const wb=[...document.querySelectorAll('button,a,[role=button]')].map(window.__T).find(t=>/^2\\.\\s*Workbook/.test(t))||null;
          return {uploading, err, wb};`);
        out.poll.push(s);
        if(!s.uploading) break;
      }
      // keep the tab open so the upload + server-side parse can finish (closing early aborted uploads)
      await sleep(Number(process.env.WB_WAIT||'30000'));
    }

    out.ok=true;
  }catch(e){out.error=e.message; out.stack=(e.stack||'').slice(0,400);}
  finally{ try{ws.close()}catch(e){} try{await req(port,'/json/close/'+tab.id)}catch(e){} }
  process.stdout.write(JSON.stringify(out,null,1)+'\n',()=>process.exit(0));
})().catch(e=>{console.error('ERR '+e.message);process.exit(1)});
