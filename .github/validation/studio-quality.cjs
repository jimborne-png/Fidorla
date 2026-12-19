'use strict';
// Local integration. No provider, network or generated-code execution.
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const html=fs.readFileSync('index.html','utf8');
const section=(start,end)=>{
 const a=html.indexOf(start),b=html.indexOf(end,a);
 assert.ok(a>=0&&b>a);return html.slice(a,b);
};
const code=['FidorlaTaskMemory304','Experience217','CognitiveEngine'].map(x=>section('const '+x+'=(()=>{','\n})();')+'\n})();\n').join('')+
 section('async function askWithTaskMemory','return {ask:askWithTaskMemory')+'return {run:askWithTaskMemory,memory:FidorlaTaskMemory304,engine:CognitiveEngine}';
function fixture(){
 const db=new Map(),calls=[];
 let project='p';
 const env={Storage:{get:async(_,id)=>structuredClone(db.get(id)),put:async(_,row)=>db.set(row.id,structuredClone(row))},
  Vault:{redact:String},FidorlaProjects:{id:()=>project},Modal:{confirm:async()=>true},isNonSensitiveWorkText:x=>typeof x==='string'&&!x.includes('SECRET'),
  Context211:{profile:()=>''},Dialogue71:{simple:()=>false},
  sha256Text:async t=>require('crypto').createHash('sha256').update(t).digest('hex'),
  ask:async(system,text,budget,opts)=>{
   const data=JSON.parse(text),a=opts.qualityAttempt,stage=a?.stage;
   calls.push({stage,data,budget,opts});
   if(!stage)return 'simple';
   Object.assign(a,{provider:'sim',model:'fake'});
   if(f.interrupt)await f.interrupt(stage,data);
   if(stage==='planning')return JSON.stringify({goals:data.criteria.map((key,i)=>({key,before:'Alt',action:'Verbessere '+key,problem:'Unklarer Bezug',preserve:false}))});
   if(stage==='execution')return f.execute(data);
   return JSON.stringify(f.review(data));
  }};
 const f={...new Function(...Object.keys(env),code)(...Object.values(env)),calls,db,switch:()=>{project='other'},
  execute:()=> 'Neu und klar',
  review:d=>({pass:true,evidence:d.goals.map(g=>({key:g.key,after:'Neu',benefit:'Konkrete Zuordnung',improved:true}))}),
  start:(studio='text',request='Überarbeite eigenständig',extra={})=>f.run('Originalvertrag',JSON.stringify({request,previous:'Alt'}),900,{qualityStudio:studio,...extra})};
 return f;
}
for(const domain of ['image','video','game','model','audio','text','analysis','code']){
 test(domain+' uses the project ledger and passes the exact plan to execution and review',async()=>{
  const f=fixture();assert.equal(await f.start(domain),'Neu und klar');
  assert.deepEqual(f.calls.map(x=>x.stage),['planning','execution','testing']);
  assert.deepEqual(f.calls[1].data.qualityPlan.goals,f.calls[2].data.goals);
  const [rec]=await f.memory.inventory();
  assert.equal(rec.quality.studio,domain);
  assert.equal(rec.phase,'closed');
  assert.equal(rec.quality.phase,'reviewed');
  assert.deepEqual(rec.checkpoint.tests,[]);
  assert.equal(rec.quality.evidence.length,rec.quality.criteria.length);
 });
}
test('Named gap is repaired once, recurring gaps and outcome scores reach the next plan within the project',async()=>{
 const f=fixture(),ok=f.review;
 f.review=d=>d.output==='Neu und klar'?{...ok(d),pass:false,failedKeys:[d.criteria[0]],reason:'Zielgruppe unklar'}:ok(d);
 f.execute=d=>d.qualityPlan.repair?'Neu und verständlich':'Neu und klar';
 for(let i=0;i<3;i++)assert.equal(await f.start('text','Verbessere den Bericht '+i),'Neu und verständlich');
 assert.match(f.calls[3].data.qualityPlan.repair,/Zielgruppe/);
 assert.equal(f.calls[10].data.attention.length,1);
 assert.ok(f.calls[11].budget>900);
 assert.ok(f.calls[11].opts.qualityAttempt.scores['sim|fake'].n>=4);
 f.switch();await f.start('text','Verbessere den Bericht 9');
 assert.deepEqual(f.calls[15].data.attention,[]);
});
test('Model, time and output limits recover in place, never bypass terminal decisions',async()=>{
 for(const error of [{http:429},{name:'TimeoutError'},{outputLimit:true}]){
  const f=fixture();let stop=true;
  f.interrupt=stage=>{if(stop&&stage==='testing'){stop=false;throw Object.assign(Error('limit'),error)}};
  assert.equal(await f.start(),'Neu und klar');
  assert.deepEqual(f.calls.map(x=>x.stage),['planning','execution','testing','testing']);
 }
 const f=fixture();f.interrupt=()=>{throw Object.assign(Error('policy'),{terminal:true,http:429})};
 await assert.rejects(f.start(),/policy/);assert.equal(f.calls.length,1);
});
test('Persisted draft and plan survive interruption and identical resubmission without another generation',async()=>{
 const f=fixture();f.interrupt=s=>{if(s==='testing')throw Error('timeout')};
 await assert.rejects(f.start(),/timeout/);
 f.interrupt=null;
 assert.equal(await f.start(),'Neu und klar');
 assert.equal(f.calls.filter(x=>x.stage==='execution').length,1);
 assert.equal(f.calls.filter(x=>x.stage==='planning').length,1);
});
test('Fabricated evidence, unchanged output and project switches fail closed',async()=>{
 for(const result of ['Alt','rein kosmetisch']){
  const f=fixture();f.execute=()=>result;
  await assert.rejects(f.start(),/Studio-Prüfung/);assert.ok(f.calls.length<=5);
 }
 const f=fixture();f.interrupt=()=>f.switch();
 await assert.rejects(f.start(),/Projekt gewechselt/);assert.equal(f.calls.length,1);
});
test('Local formatting and easy drafts incur no additional calls',async()=>{
 const f=fixture();await f.start('text','Nur das Format verbessern');await f.start('image','Blumen');
 assert.deepEqual(f.calls.map(x=>x.stage),[undefined,undefined]);
});
test('Prior observed model outcomes influence the real ranking',async()=>{
 const f=fixture(),p=await f.engine.prepare('','{}',900,{qualityAttempt:{deep:true,scores:{'sim|B':{n:4,sum:3},'sim|A':{n:4,sum:-2}}}});
 assert.equal(p.depth,'deep');assert.equal(f.engine.reorder([{p:'sim',m:'A'},{p:'sim',m:'B'}],p)[0].m,'B');
});
test('Repeated dependency gaps transfer as a scoped diagnostic, not source material',async()=>{
 const f=fixture(),ok=f.review;
 f.execute=d=>d.qualityPlan.repair?'Neu und verständlich':'Neu und klar';
 f.review=d=>d.output==='Neu und klar'?{...ok(d),pass:false,failedKeys:[d.criteria[2]],reason:'Zusammenhang fehlt'}:ok(d);
 for(let i=0;i<2;i++)await f.start('text','Verbessere Geheimprojekt '+i);
 f.review=ok;
 await f.start('video','Optimiere Kontinuität');
 const input=f.calls[10].data;
 assert.equal(input.lessons[0].observations,2);
 assert.match(input.lessons[0].key,/Kontinuität/);
 assert.doesNotMatch(JSON.stringify(input),/Geheimprojekt/);
});
test('Denied provider response stops before the next phase',async()=>{
 const f=fixture();
 f.execute=()=>JSON.stringify({allowed:false});
 await assert.rejects(f.start('image'),/nicht freigegeben/);
 assert.deepEqual(f.calls.map(x=>x.stage),['planning','execution']);
});
test('Structured studio result excludes internal review and respects outer refusal',async()=>{
 const f=fixture(),result={allowed:true,text:'Neu und klar'};
 f.execute=()=>JSON.stringify({result,review:'internal'});
 assert.deepEqual(JSON.parse(await f.start('video')),result);
 const blocked=fixture();
 blocked.execute=()=>JSON.stringify({allowed:false,result});
 await assert.rejects(blocked.start('video'),/nicht freigegeben/);
});
test('P29 feedback is bound to the exact project request and influences later model order',async()=>{
 const f=fixture(),api=f.engine;
 const profile=text=>api.prepare('',JSON.stringify({currentUserMessage:text}),700,{dialogue:true});
 const turns=text=>[{project:'p',role:'user',t:text},{project:'p',role:'assistant',t:'Einschätzung'}];
 for(let i=0;i<3;i++){
  const request='Meine Beziehung macht mir Sorgen '+i;
  const p=await profile(request);
  assert.match(p.instruction,/Gefühle/);
  await api.record({posts:1,provider:'fixture',model:'A',state:'erfolgreich'},p);
  assert.equal(await api.observeFeedback('Falsch',turns('Andere Frage'),'p'),null);
  const event=await api.observeFeedback('Falsch',turns(request),'p');
  assert.equal(event.model,'A');
 }
 const list=[{p:'fixture',m:'A'},{p:'fixture',m:'B'}];
 assert.equal(api.reorder(list,await profile('Meine Beziehung macht mir Sorgen'))[0].m,'B');
 f.switch();
 assert.equal(api.reorder(list,await profile('Meine Beziehung macht mir Sorgen'))[0].m,'A');
});
