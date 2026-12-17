import {spawn} from 'node:child_process';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
const teamRoot='/tmp/yk-day/nishmat_s58_s101';
const stamp=process.env.EXPORT_STAMP||'exports';
const root=teamRoot+'/'+stamp;
const cache=await fs.mkdtemp(path.join(os.tmpdir(),'day2-html-review-'));
const server=spawn('/usr/bin/python3',['-m','http.server','57737','--bind','127.0.0.1','--directory',root],{stdio:'ignore'});
const chrome=spawn('/usr/bin/google-chrome',['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--remote-debugging-port=57738','--user-data-dir='+cache,'about:blank'],{stdio:'ignore'});
const delay=ms=>new Promise(r=>setTimeout(r,ms));let ws;
try {
 let target;
 for(let i=0;i<100;i++){try{target=await(await fetch('http://127.0.0.1:57738/json/new?about:blank',{method:'PUT'})).json();break;}catch{await delay(100);}}
 if(!target)throw Error('Chrome did not start');
 ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let sequence=0;const pending=new Map(),errors=[],openedWindows=[];
 ws.onmessage=event=>{const value=JSON.parse(event.data);if(value.id){const item=pending.get(value.id);if(item){pending.delete(value.id);value.error?item.reject(Error(JSON.stringify(value.error))):item.resolve(value.result);}}else if(value.method==='Page.windowOpen'){openedWindows.push(value.params);}else if(value.method==='Runtime.exceptionThrown'){errors.push(value.params.exceptionDetails.text);}};
 function rpc(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 async function evaluate(expression){const r=await rpc('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;}
 await rpc('Page.enable');await rpc('Runtime.enable');
 async function navigate(name,width=1280){await rpc('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});await rpc('Page.navigate',{url:'http://127.0.0.1:57737/'+name+'/book.html'});for(let i=0;i<100;i++){await delay(80);if(await evaluate("document.readyState==='complete'&&!!document.getElementById('os-book')"))break;}await delay(250);}
 async function screenshot(file,needle){if(needle)await evaluate(`(()=>{const n=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].find(n=>n.textContent.trim()===${JSON.stringify(needle)});if(n)window.scrollTo(0,n.getBoundingClientRect().top+window.scrollY-65);return !!n;})()`);await delay(400);const r=await rpc('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(file,Buffer.from(r.data,'base64'));}




const identities={"yotzer_hakol_yodukha": "urn:x-opensiddur:text:prayer:yotzer_or/hakol_yodukha", "el_adon": "urn:x-opensiddur:text:poem:el_adon", "yotzer_lael_asher_shavat": "urn:x-opensiddur:text:prayer:yotzer_or/lael_asher_shavat", "yotzer_hameir_weekday": "urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/weekday_yotzer", "silent_ordinary_penalties_1": "urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/silent_occurrences/ordinary_penalties_1", "silent_frankfurt_penalties_1": "urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/silent_occurrences/frankfurt_penalties_1"};
const qaddeshenu="urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/silent_occurrences/qaddeshenu";
const insertions={
 vattitten:{id:'urn:x-opensiddur:text:prayer:amidah/vattitten_lanu_hashem',scopes:2},
 mechal:{id:'urn:x-opensiddur:text:prayer:amidah/mechal_laavonoteinu',scopes:1},
 retzeh:{id:'urn:x-opensiddur:text:prayer:amidah/melokh_al_kol_haolam/retzeh_vimnuchatenu',scopes:1},
 vehanchilenu:{id:'urn:x-opensiddur:text:prayer:amidah/melokh_al_kol_haolam/vehanchilenu',scopes:1},
 hatimah:{id:'urn:x-opensiddur:text:prayer:melekh_mochel_vesoleach',scopes:1}
};
 const report={scope:'Every one of six silent-Amidah Shabbat insertions, each language, five routes; qaddeshenu legacy metric covers its first rendered fragment only.',profiles:{}};
 for(const name of ['documentary_hebrew','documentary_parallel']){
  report.profiles[name]={};await navigate(name,390);
  for(const [label,shabbat,frankfurt] of [['unknown',null,null],['shabbat-main',true,false],['weekday-main',false,false],['shabbat-frankfurt',true,true],['weekday-frankfurt',false,true]]){
   const values={};if(shabbat!==null)values['opensiddur:holiday-aggregate']={shabbat};if(frankfurt!==null)values['opensiddur:rite']={frankfurt_am_main:frankfurt};
   await evaluate(`(()=>{const b=JSON.parse(document.getElementById('os-book').textContent);localStorage.setItem('opensiddur:'+b.id+':settings',JSON.stringify(${JSON.stringify(values)}));})()`);
   await rpc('Page.reload');await delay(650);
   const state=await evaluate(`(()=>{const ids=${JSON.stringify(identities)};function shown(n){if(!n)return false;for(let a=n;a;a=a.parentElement)if(getComputedStyle(a).display==='none')return false;return true;}const routes=Object.fromEntries(Object.entries(ids).map(([k,id])=>[k,shown(document.getElementById(id))]));const q=document.getElementById(${JSON.stringify(qaddeshenu)});if(!q)throw Error('No qaddeshenu');return {routes,brackets:[...q.querySelectorAll('.cm-br')].filter(shown).length};})()`);
   for(const key of ['yotzer_hakol_yodukha','el_adon','yotzer_lael_asher_shavat'])if(state.routes[key]!== (shabbat!==false))throw Error(JSON.stringify({name,label,key,state}));
   if(state.routes.yotzer_hameir_weekday!==(shabbat!==true)||state.routes.silent_ordinary_penalties_1!==(frankfurt!==true)||state.routes.silent_frankfurt_penalties_1!==(frankfurt!==false))throw Error(JSON.stringify({name,label,state}));
   if(shabbat!==null&&state.brackets!==0)throw Error('Settled Shabbat retained selection brackets '+JSON.stringify({name,label,state}));
   if(shabbat===null&&state.brackets===0)throw Error('Undecided Shabbat lost its marked scope');
   state.silent_insertions=await evaluate(`(()=>{
    const specs=${JSON.stringify(insertions)};function shown(n){for(let a=n;a;a=a.parentElement)if(getComputedStyle(a).display==='none')return false;return true;}
    return Object.fromEntries(Object.entries(specs).map(([key,spec])=>{
      const anchor=document.getElementById(spec.id);if(!anchor)throw Error('Missing insertion '+key);
      const container=anchor.closest('.par')||anchor.closest('section');
      const cols=container.matches('.par')?[...container.querySelectorAll(':scope > .col')]:[container];
      return [key,cols.map(col=>({lang:col.getAttribute('lang')||'he',scopes:[...col.querySelectorAll('.cm-open.cm-marked')].filter(op=>{if(cols.length!==1||!['retzeh','vehanchilenu'].includes(key))return true;const cid=[...op.classList].find(c=>/^m[0-9]+$/.test(c)).slice(1);return anchor.classList.contains('c'+cid);}).map(op=>{
       const cid=[...op.classList].find(c=>/^m[0-9]+$/.test(c)).slice(1);
       const words=[...col.querySelectorAll('.c'+cid)].filter(n=>!n.matches('.anchor,.pb,.scan-link,.cm')&&n.textContent.trim());
       return {cid,text:words.map(n=>n.textContent).join(''),visible:words.some(shown),brackets:[...col.querySelectorAll('.m'+cid+' .cm-br')].filter(shown).length};
      })}))];
    }));
   })()`);
   for(const [key,cols] of Object.entries(state.silent_insertions)){
    if(cols.length!==(name==='documentary_parallel'?2:1))throw Error('Wrong language columns '+key);
    for(const col of cols){
     if(col.scopes.length!==insertions[key].scopes)throw Error(JSON.stringify({name,label,key,col}));
     for(const scope of col.scopes){
      if(!scope.text.trim()||scope.visible!==(shabbat!==false)||scope.brackets!==(shabbat===null?2:0))throw Error(JSON.stringify({name,label,key,col,scope}));
     }
    }
   }
   report.profiles[name][label]=state;
  }
 }
 await fs.writeFile(teamRoot+'/review/browser_condition_routes.json',JSON.stringify(report,null,2)+'\n');
}finally{if(ws)ws.close();chrome.kill('SIGTERM');server.kill('SIGTERM');await delay(300);await fs.rm(cache,{recursive:true,force:true});}
