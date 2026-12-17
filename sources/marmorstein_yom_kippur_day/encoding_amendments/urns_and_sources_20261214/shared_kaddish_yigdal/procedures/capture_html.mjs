import fs from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {pathToFileURL} from 'node:url';
const [,,dir]=process.argv;
const profile=await fs.mkdtemp('/tmp/yk-html-cdp-');
const chrome=spawn('google-chrome',['--headless=new','--disable-gpu','--disable-dev-shm-usage','--no-first-run',`--user-data-dir=${profile}`,'--remote-debugging-port=0','about:blank'],{stdio:'ignore'});
let ws;const pending=new Map();let serial=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try {
 let port;for(let n=0;n<100;n++){try {port=(await fs.readFile(profile+'/DevToolsActivePort','utf8')).split('\n')[0];break;}catch{await sleep(100);}}
 if(!port)throw Error('Chrome did not start');
 const targets=await(await fetch(`http://127.0.0.1:${port}/json/list`)).json();ws=new WebSocket(targets.find(x=>x.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}});
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 const evaluate=async expression=>(await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true})).result.value;
 await call('Page.enable');await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1000,deviceScaleFactor:1,mobile:false});
 const records=[];
 for(const variant of ['documentary_hebrew','documentary_parallel','kaddish_hebrew']) {
  await call('Page.navigate',{url:pathToFileURL(dir+'/'+variant+'.html').href});await sleep(1200);await evaluate('document.fonts.ready.then(()=>true)');
  for(const [label,id] of (variant==='kaddish_hebrew'?[['opening',null]]:[['opening',null],['middle','urn:x-opensiddur:text:poem:yigdal/7'],['ending','urn:x-opensiddur:text:poem:yigdal/13']])) {
   const report=await evaluate(`(async()=>{const id=${JSON.stringify(id)};const el=id?document.getElementById(id):document.body;if(!el)throw Error('missing '+id);let node=el;if(node.classList?.contains('anchor')&&node.nextElementSibling)node=node.nextElementSibling;while(node&&(node.getBoundingClientRect().height<1 || node.getBoundingClientRect().width<1))node=node.parentElement;node.scrollIntoView({block:'start'});await new Promise(r=>setTimeout(r,900));return {id,scrollY,viewport:innerHeight,height:document.documentElement.scrollHeight,rect:node.getBoundingClientRect().toJSON(),text:node.innerText?.slice(0,350),visibility:getComputedStyle(node).contentVisibility};})()`);
   const image=await call('Page.captureScreenshot',{format:'png'});await fs.writeFile(dir+'/'+variant+'_cdp_'+label+'.png',Buffer.from(image.data,'base64'));records.push({variant,label,...report});
  }
 }
 await fs.writeFile(dir+'/cdp_capture_report.json',JSON.stringify(records,null,2)+'\n');console.log(records);
} finally {ws?.close();chrome.kill('SIGTERM');}
