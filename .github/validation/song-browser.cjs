// Run from the repository root with Playwright and Chromium. Only the provider is simulated.
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium'});
 try{
 const page=await browser.newPage();
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const html=require('fs').readFileSync('index.html','utf8')
 .replace('if(!ChatFirst237.handle(text))send(text)','if(!ChatFirst237.handle(text))window.sent=send(text)')
 .replace('MainMenu80.mount();','window.testApp={UI,Storage,FidorlaProjects,Experience217};MainMenu80.mount();')
 .replace('async function ask(system,user,budget=700,opts={}){','async function ask(system,user,budget=700,opts={}){const simulated=await window.model(JSON.parse(Context211.prepare(system,Vault.redact(user),"openai",budget,0).user),opts);if(opts.validate&&!opts.validate(JSON.parse(simulated)))throw Error("Invalid simulated response");return simulated;');
 await page.route('**/*',route=>route.request().url()==='http://localhost:7123/'?route.fulfill({contentType:'text/html',body:html}):route.abort());
 await page.goto('http://localhost:7123/');
 await page.waitForFunction(()=>window.testApp,null,{timeout:4000});
 await page.waitForTimeout(500);
 const original=require('node:fs').readFileSync(__dirname+'/dancing-cucumber-v2.txt','utf8').trim();
 const data=await page.evaluate(async original=>{
 const {Storage,FidorlaProjects}=testApp,log=[],outputs=[];
 await Storage.put('memory',{id:'core210:experiences',value:[{text:'Grundsätzlich sollen meine Style-Prompts BPM, Tonart und Taktart enthalten.',scope:'projektübergreifend'},{text:'Grundsätzlich sollen meine Songtexte natürliche Reime enthalten.',scope:'projektübergreifend'},{text:'Grundsätzlich sollen meine Songtexte musikalische Struktur besitzen.',scope:'projektübergreifend'}]});
 await Storage.put('memory',{id:'development74:ledger',value:{rules:[{text:'Vollständiger Prompt im Copycode'}],events:[]}});
 window.model=async(x,opts)=>{
 log.push({mode:x.mode,pref:x.creativeExperiences?.find(e=>e.text.includes("Tonart"))?.text,parts:x.parts,rule:x.userRules?.[0],review:!!opts.songReview,planning:!!opts.songPlanning,base:x.work?.versionId,goals:x.goals});
 if(opts.songPlanning){
  if(!x.creativeExperiences.some(e=>e.text.includes('Tonart'))||!x.work.parts[2].includes('The room is shining bright'))throw Error('Missing source or preference');
  return JSON.stringify({goals:[
   {field:'style',before:'pop drums and vocals',problem:'No rock and roll pulse',action:'Specify tempo, key, meter and slap bass'},
   {field:'lyrics',before:'The room is shining bright',problem:'Generic chorus',action:'End on a pickle jar punchline'},
   {field:'lyrics',before:'We keep the rhythm in our hands',problem:'Abstract description',action:'Syncopate the pickle action'},
   {field:'lyrics',before:'[Chorus]',problem:'Recognizable chorus',action:'Preserve chorus after verse'},
   {field:'lyrics',before:'[Verse]',problem:'Missing bass cue',action:'Match the slap bass to the verse'}
  ].map((g,i)=>({...g,key:x.criteria[i],preserve:i===3}))});
 }
 if(opts.songReview)return JSON.stringify({identity:true,language:true,changes:x.mode==='revise',format:true,
  evidence:[
   ['145 BPM, E major, 4/4','Concrete rhythmic and tonal direction'],
   ['whole jar jumping','The jar image pays off the cucumber premise'],
   ['shook the mustard loose','Accented verbs give the line a beat'],
   ['[Chorus]','Chorus follows verse'],
   ['[Verse: slap bass on the offbeats]','Direction matches instrumentation']
  ].map(([after,benefit],i)=>({key:x.goals?.[i].key,after,benefit,improved:i!==3})),
  applications:x.memoryRefs?[{ref:x.memoryRefs.find(m=>m.type==='Präferenz').ref,after:x.verificationGap?'145 BPM, E major, 4/4':'145 BPM / E major / 4/4',effect:'Tempo, key and meter specified'}]:[],skipped:x.memoryRefs?.filter(m=>m.type==='Präferenz').slice(1).map(m=>({ref:m.ref,reason:'Refrainstruktur bleibt erhalten'}))});
 if(x.mode==='revise'&&(!x.goals?.[1].action.includes('punchline')||x.work.parts[2].includes('whole jar jumping')))throw Error('Plan or base missing');
 if(x.mode==='revise'&&!x.issue)return x.work.parts.map(v=>'\x60\x60\x60text\n'+v+'\n\x60\x60\x60').join('\n\n');
 log.push([x.work?.title,x.work?.revision,x.currentUserMessage]);
 if(!x.work)throw Error('wrong path');
 const title=x.work.title;
 const useDefaults=x.creativeExperiences.some(e=>e.text.includes('Tonart'));
 const parts=x.work.revision?[title,useDefaults?'145 BPM, E major, 4/4, rock and roll with slap bass':'rock',
 '[Verse: slap bass on the offbeats]\nThe pickle jumped the counter with a rhythm in his shoes\nHe took the diner floor and shook the mustard loose\n[Chorus]\nDancing Cucumber, spin me round tonight\nWe got the whole jar jumping in the jukebox light']:[title,110+' BPM, pop drums and vocals, rock and roll guitar','[Verse]\nThe pickle dances in the diner tonight\nWe keep the rhythm in our hands\n[Chorus]\n'+title+'\nThe room is shining bright'];
 if(x.mode==='revise')return '\x60\x60\x60json\n{"review":"interne Prüfung","goals":[]}\n\x60\x60\x60\n'+parts.map((v,i)=>'\x60\x60\x60'+['title','style','lyrics'][i]+'\n'+v+'\n\x60\x60\x60').join('\n\n');
 return parts.map(x=>'\x60\x60\x60text\n'+x+'\n\x60\x60\x60').join('\n\n');
 };
 const approvals=[];
 const timer=setInterval(()=>{
  const ok=[...document.querySelectorAll('.chatFirstApproval button,dialog[open] button')].find(x=>!x.disabled&&/^(Ja|Bestätigen)$/.test(x.textContent));
  if(ok){approvals.push(ok.textContent);ok.click()}
 },50);
 for(const t of ['Prüfe meine gespeicherten kreativen Präferenzen.','Schreibe einen vollständig neuen Song mit dem Titel „Dancing Cucumber“, englischer Rock ’n’ Roll im Elvis-Stil.',original,'Gib mir den Song „Dancing Cucumber“ unverändert wieder.']){
 document.getElementById('prompt').value=t;
 window.sent=null;
 document.getElementById('composer').requestSubmit();
 if(!window.sent)throw Error('Chat submission missing');
 await Promise.race([window.sent,new Promise((_,reject)=>setTimeout(()=>reject(Error('Timeout')),6000))]);
 const node=document.getElementById('messages').lastElementChild;
 outputs.push([...node.querySelectorAll('.chatCode pre')].map(e=>e.textContent.replace(/\n$/u,"")));
 log.push(node.textContent);
 }
 const active=(await Storage.get('memory','core210:work:'+FidorlaProjects.id()))?.value;
 clearInterval(timer);
 const project=FidorlaProjects.id();
 const tasks=(await Storage.get('memory','task-memory:v1')).value.tasks;
 const revision=tasks.find(x=>x.request===original);
 await testApp.Experience217.capture('Untersuche die Gedächtnisorganisation. Mehr Songtexte sollen erfasst werden.',[{role:'assistant',project,text:log.at(-1)}],project);
 const stored=(await Storage.get('memory','core210:experiences')).value;
 return {log,outputs,versions:active.versions,approvals,stored:stored.length,trace:revision?.memoryRefs,refs:active?.versions[1]?.memoryRefs,count:active?.versions.length,title:active?.versions[0]?.parts[0]};
 },original);

 const assert=require('node:assert/strict');
 assert.deepEqual(errors,[]);
 assert.equal(data.stored,3);
 const [inventory,draft,revision]=data.outputs;
 assert.equal(inventory.length,0);
 assert.equal(revision.length,3);
 assert.deepEqual(revision,data.versions[1].parts);
 assert.equal(revision[0],'Dancing Cucumber');
 assert.match(revision[1],/145 BPM, E major, 4\/4/);
 assert.notEqual(revision[2],draft[2]);
 assert.match(revision[2],/\[Verse: slap bass on the offbeats\][\s\S]+\[Chorus\][\s\S]+jukebox light$/);
 assert.doesNotMatch(data.log.at(-2),/Lokale Prüfung|IndexedDB/);
 assert.equal(data.approvals.length,3);
 assert.deepEqual(data.trace,data.refs);
 assert.equal(data.count,2);assert.equal(data.title,'Dancing Cucumber');
 const calls=data.log.filter(x=>x.mode);
 assert.equal(calls.length,7);
 assert.ok(calls[2].planning&&calls[5].review&&calls[6].review);
 assert.deepEqual(calls[5].parts,calls[6].parts);
 for(const call of calls.slice(2))assert.equal(call.base,data.versions[0].id);
 assert.deepEqual(calls[3].goals,calls[4].goals);
 assert.deepEqual(calls[4].goals,calls[5].goals.map(({problem,...goal})=>goal));
 assert.ok(data.versions[1].delivery.reportSeparated);
 assert.doesNotMatch(data.log.at(-2),/interne Prüfung/);
 assert.equal(data.versions[1].qualityReview.goals.length,5);
 assert.deepEqual(data.versions[1].qualityReview.observed.map(x=>x.quote),['145 BPM','4/4','E major']);
 assert.equal(data.versions[1].qualityReview.applications[0].after,'145 BPM, E major, 4/4');
 assert.equal(data.versions[1].qualityReview.baseVersionId,data.versions[0].id);
 for(const x of calls){assert.match(x.pref,/Tonart/);assert.match(x.rule,/Copycode/);}
 assert.equal(data.refs.length,4);assert.deepEqual(calls.map(x=>x.mode),['create','create','revise','revise','revise','revise','revise']);assert.match(data.log[0],/Lokale Prüfung/);assert.match(data.log.at(-1),/Originalabruf/);
 console.log('Chromium: local inspection, draft, grounded plan, unchanged response, retry, V2, task trace, replay and capture passed');
 }finally{await browser.close()}
})()
