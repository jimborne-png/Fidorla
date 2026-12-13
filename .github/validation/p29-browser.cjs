'use strict';
// Local provider fixtures. Real chat, project storage, editor, game sandbox and Web Audio.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message.slice(0,170))});
  const html=require('fs').readFileSync('index.html','utf8')
   .replace('if(!ChatFirst237.handle(text))send(text)','if(!ChatFirst237.handle(text))window.sent=send(text)')
   .replace('hasText:()=>!Local65.offline()&&order.some(p=>!!keyFor(p))','hasText:()=>true')
   .replace('MainMenu80.mount();','window.lab={Storage,Studios,Core210,Goal78,StudioDevelopment79,FidorlaProjects,Dialogue71,AutoWeb308,CognitiveEngine};MainMenu80.mount();')
   .replace('async function ask(system,user,budget=700,opts={}){','async function ask(system,user,budget=700,opts={}){return window.provider(JSON.parse(user),opts,system);');
  await page.route('**/*',r=>r.request().url()==='http://localhost:7125/'?r.fulfill({contentType:'text/html',body:html}):r.abort());
  await page.goto('http://localhost:7125/');
  await page.waitForFunction(()=>window.lab,null,{timeout:2800});await page.waitForTimeout(500);
  await page.evaluate(async()=>{
   window.approvals=0;
   window.allow=true;setInterval(()=>{
    const ok=[...document.querySelectorAll('.chatFirstApproval button,dialog[open] button')].find(x=>!x.disabled&&(allow?/^(Ja|Bestätigen)$/:/^(Nein|Abbrechen)$/).test(x.textContent));
    if(ok){approvals++;ok.click()}
   },40);
   window.prev=[];
   window.provider=(data,opts,system)=>{
    const stage=opts.qualityAttempt?.stage;
    const wave=data.sourceRef?.part==='exportWav'||data.input?.sourceRef?.part==='exportWav';
    const before=wave?'WAV wird gerendert':'const start=c.currentTime+.06',after=wave?'WAV wird berechnet':'const start=c.currentTime+.04';
    if(data.studio==='studio:game')return JSON.stringify({prompt:data.request});
    if(stage==='planning')return JSON.stringify({goals:data.criteria.map(key=>({key,problem:'Darstellung',before:data.studio==='code'?before:'lime',action:'Kontrast verbessern',preserve:false}))});
    if(stage==='testing')return JSON.stringify({pass:true,evidence:data.goals.map(g=>({key:g.key,after:data.studio==='code'?after:'yellow',benefit:'Kontrast',improved:true}))});
    if(data.sourceRef){
     if(!data.source.includes(before)||data.sourceRef.sha256.length!==64||data.request.length<=1800)throw Error('Missing audio source');
     return JSON.stringify({edits:[{before,after}]});
    }
    if(data.style||data.lyrics!==undefined)return JSON.stringify({allowed:true,title:'Synth',bpm:180,sections:Array.from({length:6},()=>({name:'Verse',bars:2,lyrics:['Test'],lead:[60],bass:[36],chords:[[60,64,67]],drums:[1]}))});
    if(data.request&&'previous'in data){
     prev.push(data.previous);
     return '<html><title>Snake</title><canvas width="300" height="180"></canvas><script>const canvas=document.querySelector("canvas"),ctx=canvas.getContext("2d");let x=10;function draw(){ctx.clearRect(0,0,300,180);ctx.fillStyle="'+(data.previous?'yellow':'lime')+'";ctx.fillRect(x,10,30,10);canvas.dataset.x=x}draw();onkeydown=e=>{if(e.key==="ArrowRight"){x+=10;draw()}}</script></html>';
    }
    if(data.currentUserMessage){
     window.dialogue=data;
     return JSON.stringify({intent:'CHAT',answer:'Eine Vermutung ist kein Beweis.'});
    }
    throw Error('Unexpected provider input '+Object.keys(data));
   };
   await lab.Storage.put('assets',{id:'gameLab',data:{project:{title:'Flesh X'},source:'old-private-source'}});
   window.run=async t=>{
    document.getElementById('prompt').value=t;document.getElementById('composer').requestSubmit(); await Promise.race([window.sent,new Promise((_,reject)=>setTimeout(()=>reject(Error(t+' '+document.querySelector('dialog[open]')?.innerText.slice(-250)+' '+document.querySelector('#messages')?.innerText.slice(-250))),20000))]);
    return document.getElementById('messages').lastElementChild?.textContent.slice(-390);
   };
  });
  assert.deepEqual(await page.evaluate(()=>[1800,1801].flatMap(n=>['DEVELOP_STUDIO','BUILD_TOOL'].map(intent=>lab.Goal78.issue208({intent,toolId:'studio:audio',section:'render',source:'A'.repeat(n)})))),[null,null,'GOAL_STUDIO_ID_SOURCE_MAX_1800','GOAL_SOURCE_TEXT_MAX_1800']);
  const run=t=>page.evaluate(t=>run(t),t);
  assert.match(await run('Hast du ein Spiele-Studio?'),/3D-Generator/);
  assert.match(await run('Erstelle ein neues Snake-Spiel'),/IndexedDB zurückgelesen/);
  const frame=page.frameLocator('iframe[title="Isoliertes HTML5-Spiel"]').locator('canvas');
  await frame.waitFor({timeout:4000});
  await frame.click();await page.keyboard.press('ArrowRight');
  assert.equal(await frame.getAttribute('data-x'),'20');
  await page.evaluate(()=>document.querySelector('#toolDialog').close());
  assert.match(await run('Optimieren'),/IndexedDB zurückgelesen/);
  assert.deepEqual(await page.evaluate(()=>[prev.length,prev[0],prev[1]?.includes('lime')]),[2,null,true]);
  await page.evaluate(()=>document.querySelector('#toolDialog').close());
  assert.deepEqual(await page.evaluate(async()=>{
   const {Storage,Studios}=lab;
   const games=(await Storage.all('assets')).filter(a=>a.kind==='game');
   const old=games.find(a=>a.data?.project?.title==='Flesh X');
   const read=async()=> (await Storage.get('assets','gameLab')).data.source;
   const edited=await read();
   await Studios.activateGame(old);
   return [games.length,edited.includes('yellow'),await read()];
  }),[3,true,'old-private-source']);
  assert.match(await run('Entlade das Spiel'),/entladen/);
  assert.equal(await page.evaluate(async()=>(await lab.Storage.get('assets','gameLab')).data),null);
  assert.match(await run('Verbessere im Musikstudio die Tonerzeugung und den WAV-Export. '+ 'Beachte die Anschlagszeit. '.repeat(70)),/1\/2 einzeln geprüft/);
  await page.evaluate(()=>document.querySelector('#toolDialog').close());
  assert.match(await run('Weiter'),/2\/2 einzeln geprüft/);
  assert.equal(await page.evaluate(async()=>{
   const state=(await lab.Storage.get('memory','studio-development79:archive:'+lab.FidorlaProjects.id()+':studio:audio')).value;
   const candidate=await lab.StudioDevelopment79.assemble(state);
   return candidate.includes('const start=c.currentTime+.04')&&candidate.includes('WAV wird berechnet');
  }),true);
  const audio=await page.evaluate(async()=>{
   document.querySelector('#toolDialog').close();
   let asset;
   await lab.Studios.background('audio','Erzeuge Musik',{signal:new AbortController().signal,check(){},rows:[],record:a=>{if(a.kind==='audio')asset=a}});
   const blob=(await lab.Storage.get('assets',asset.id)).data.blob;
   const wav=await blob.arrayBuffer();
   return [blob.type,new Int16Array(wav,44).some(x=>Math.abs(x)>100)];
  });
  assert.deepEqual(audio,['audio/wav',true]);
  const count=await page.evaluate(()=>approvals);
  assert.match(await run('Meine Beziehung macht mir Sorgen. Ist mein Verdacht begründet?'),/Vermutung/);
  assert.match(await run('Reflektiere deine letzte Antwort und deine eigenen Vermutungen.'),/Vermutung/);
  assert.equal(await page.evaluate(()=>approvals),count);
  assert.equal(await page.evaluate(()=>JSON.stringify(dialogue).includes('Meine Beziehung')),true);
  await page.evaluate(()=>{window.allow=false});
  assert.match(await run('Erstelle ein neues Browser-Spiel'),/Keine Spielübertragung/);
  assert.equal(await page.evaluate(()=>prev.length),2);
  assert.deepEqual(errors,[]);
  console.log('Chromium P29: game creation, controls, edit, unload, audio development, non-silent WAV, topic switch, reflection passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
