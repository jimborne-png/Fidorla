'use strict';
// Chromium executes the actual studios, IndexedDB and local validators. Only model responses are fixtures.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const html=require('node:fs').readFileSync('index.html','utf8')
   .replace('MainMenu80.mount();','window.lab={TextStudio,VideoStudio,Router,FidorlaTaskMemory304,Storage};MainMenu80.mount();')
   .replace('async function ask(system,user,budget=700,opts={}){','async function ask(system,user,budget=700,opts={}){return window.provider(JSON.parse(Context211.prepare(system,user,"openai",budget,0).user),opts);} async function unused(system,user,budget=700,opts={}){');
  await page.route('**/*',r=>r.request().url()==='http://localhost:7124/'?r.fulfill({contentType:'text/html',body:html}):r.abort());
  await page.goto('http://localhost:7124/');
  await page.waitForFunction(()=>window.lab);
  await page.waitForTimeout(500);
  const result=await page.evaluate(async()=>{
   const {TextStudio,VideoStudio,Storage,Router,FidorlaTaskMemory304}=lab;
   const by=id=>document.getElementById(id);
   const wait=async ready=>{
    for(let i=0;i<200;i++){if(await ready())return;await new Promise(r=>setTimeout(r,25))}
    throw Error('Timeout '+by('toolBody').textContent.slice(-500));
   };
   const click=label=>{const all=[...by('toolBody').querySelectorAll('button')];const b=all.find(x=>x.textContent.includes(label));if(!b)throw Error(label+' '+all.map(x=>x.textContent));b.click()};
   const timer=setInterval(()=>document.querySelector('dialog[open]:not(#toolDialog) form button')?.click(),40);
   const calls=[];
   const outputs={
    text:'Die Fähre legt um acht Uhr ab. Bitte vor der Abfahrt einsteigen.',
    video:{allowed:true,title:'Morgengrauen',character:'Fähre',shots:['Hafen','Leinen los','Überfahrt','Ankunft'].map((scene,i)=>({scene,seconds:4+i,camera:'left'}))},
    code:'function add(a,b){return a+b}',
    analysis:'Messung 4 s. Ursache unbekannt.'
   };
   window.provider=(data,opts)=>{
    const {stage,studio}=opts.qualityAttempt;
    calls.push(studio+'/'+stage);
    const anchor={text:'Fähre',video:'Hafen',code:'return a-b',analysis:'Messung 4 s'}[studio];
    if(stage==='planning')return JSON.stringify({goals:data.criteria.map((key,i)=>({key,before:anchor,problem:'Befund '+key,action:'Prüfe '+key,preserve:i===1&&studio!=='code'}))});
    if(stage==='execution'){
     if(studio==='text'&&!data.qualityPlan.repair)return 'Die Fähre ist da.';
     if(studio==='text'&&!data.qualityPlan.repair.includes('Abfahrtszeit'))throw Error('Missing feedback');
     return studio==='video'?JSON.stringify(outputs.video):outputs[studio];
    }
    const fail=data.output==='Die Fähre ist da.';
    const quote={text:'acht Uhr',video:'Ankunft',code:'return a+b',analysis:'Ursache unbekannt'}[studio];
    return JSON.stringify({pass:!fail,reason:fail?'Abfahrtszeit fehlt':'',failedKeys:fail?[data.criteria[0]]:[],
     evidence:data.goals.map(g=>({key:g.key,after:g.preserve?anchor:quote,benefit:'Bezug zu '+g.key,improved:!g.preserve}))});
   };
   await TextStudio.open(null,'Überarbeite den Fahrplan verständlich.');
   const editor=document.querySelector('[aria-label="Dokumenttext"]');
   editor.value='Die Fähre fährt um acht.';editor.dispatchEvent(new Event('input'));
   click('KI-Auftrag ausführen');
   await wait(async()=> (await TextStudio.active())?.data?.text===outputs.text);
   const undo=(await TextStudio.active()).data.undo;
   by('toolDialog').close();await new Promise(r=>setTimeout(r,80));by('toolBody').replaceChildren();
   const shots=['Hafen','Aufbruch','Wasser','Land'].map(scene=>({scene,seconds:3}));
   await Storage.put('assets',{id:'videoStudio',data:{project:{allowed:true,title:'Alt',shots}}});
   const stop=VideoStudio.open(by('toolBody'),'Optimiere Timing und Übergänge.');
   by('toolDialog').showModal();await new Promise(r=>setTimeout(r,300));
   click('Storyboard erstellen / ändern');
   await wait(async()=> (await Storage.get('assets','videoStudio'))?.data?.project?.title==='Morgengrauen');
   const saved=(await Storage.get('assets','videoStudio')).data.project;stop();clearInterval(timer);
   const code=await Router.ask('Code',JSON.stringify({request:'Korrigiere add',previous:'function add(a,b){return a-b}'}),1500,{qualityStudio:'code',json:false});
   const analysis=await Router.ask('Analyse',JSON.stringify({request:'Analysiere Messung',source:'Messung 4 s'}),1000,{qualityStudio:'analysis',json:false});
   const tasks=await FidorlaTaskMemory304.inventory();
   return {undo,shots:saved.shots,code,analysis,calls,states:tasks.map(t=>t.quality.phase)};
  });
  assert.equal(result.undo,'Die Fähre fährt um acht.');
  assert.deepEqual(result.shots.map(s=>s.seconds),[4,5,6,7]);
  assert.equal(result.shots.at(-1).scene,'Ankunft');
  assert.equal(result.analysis,'Messung 4 s. Ursache unbekannt.');
  assert.equal(result.code,'function add(a,b){return a+b}');
  // Execute only the known literal test function after strict equality.
  assert.equal(require('node:vm').runInNewContext(result.code+';add(2,3)',{}, {timeout:300}),5);
  assert.deepEqual(result.states,Array(4).fill('reviewed'));
  assert.equal(result.calls.length,14);
  assert.deepEqual(errors,[]);
  console.log('Chromium: text UI and undo, video UI and shot timing, code and analysis router, IndexedDB receipts, local add(2,3) passed');
 }finally{await browser.close()}
})();
