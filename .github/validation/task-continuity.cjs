'use strict';
// Run with node --test .github/validation/task-continuity.cjs
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const html=fs.readFileSync('index.html','utf8');
function section(start,end){
 const a=html.indexOf(start),b=html.indexOf(end,a);
 assert.ok(a>=0&&b>a);
 return html.slice(a,b);
}
function fixture(){
 let db,project='A';
 const store={get:async()=>structuredClone(db),put:async(_,row)=>{db=structuredClone(row)}};
 const source=section('const FidorlaTaskMemory304=', '\n})();')+'\n})();\n'+
  section('async function askWithTaskMemory','return {ask:askWithTaskMemory');
 const load=new Function('Storage','Vault','FidorlaProjects','sha256Text','ask',source+
  '\nreturn {memory:FidorlaTaskMemory304,run:askWithTaskMemory}');
 const f=load(store,{redact:String},{id:()=>project},
  async t=>require('node:crypto').createHash('sha256').update(t).digest('hex'),
  (_,user,budget,opts)=>f.model(JSON.parse(user).taskMemory304,opts));
 f.prepare=()=>f.memory.prepare('','Auftrag',700,{development:true});
 f.call=(opts={})=>f.run('','Auftrag',700,{development:true,...opts});
 f.task=()=>db.value.tasks.find(t=>t.project===project);
 f.switchProject=()=>{project='B'};
 return f;
}
for(const size of [25,555])test('Retry restores planning and '+size+' streamed characters',async()=>{
 const f=fixture(),token=await f.prepare(),text='x'.repeat(size);
 await f.memory.checkpoint(token,{phase:'planning',summary:'Plan',nextStep:'Review',files:['app.js']});
 f.model=(_,opts)=>{opts.chunk(text.slice(0,512));opts.chunk(text);throw Error('offline')};
 await assert.rejects(f.call(),/offline/);
 assert.equal(f.task().phase,'blocked');
 assert.equal(f.task().partialOutput,text);
 f.model=ctx=>{
  assert.equal(ctx.active.phase,'planning');
  assert.equal(ctx.active.checkpoint.nextStep,'Review');
  assert.deepEqual(ctx.active.checkpoint.files,['app.js']);
  assert.equal(ctx.active.partialOutput,text);
  return 'OK';
 };
 await f.call();
 assert.equal(f.task().phase,'awaiting_verification');
 assert.ok(!f.task().partialOutput);
});
test('Verified work stays completed through a new model call',async()=>{
 const f=fixture();
 await f.memory.checkpoint(await f.prepare(),{phase:'completed',verified:true,tests:[{name:'check',passed:true}]});
 let received;
 f.model=(_,opts)=>{opts.chunk('x'.repeat(600));return 'OK'};
 await f.call({chunk:value=>{received=value}});
 assert.equal(received.length,600);
 assert.equal(f.task().phase,'completed');
 assert.ok(!f.task().partialOutput);
});
test('Recurrence stays within a project',async()=>{
 const f=fixture();
 await f.prepare();
 f.switchProject();
 f.model=ctx=>{assert.equal(ctx.recurrence.exactAttempts,1);assert.deepEqual(ctx.related,[]);return 'OK'};
 await f.call();
});
test('A failed retry without new text keeps the last output and interrupted stream',async()=>{
 const f=fixture();
 f.model=()=>'previous';
 await f.call();
 f.model=(_,opts)=>{opts.chunk('unfinished');throw Error('offline')};
 await assert.rejects(f.call(),/offline/);
 f.model=()=>{throw Error('offline')};
 await assert.rejects(f.call(),/offline/);
 assert.equal(f.task().lastOutput,'previous');
 assert.equal(f.task().partialOutput,'unfinished');
 assert.equal(f.task().resumePhase,'awaiting_verification');
});
test('Staging, validation, HTML and cache agree',()=>{
 const version=html.match(/<title>Fidorla ([\d.]+) /)[1];
 for(const [path,prefix] of [['sw.js','fidorla-v'],['.github/validation/verify.cjs',"validator:'"],['.github/validation/stage.cjs',"version:'"]]){
  assert.ok(fs.readFileSync(path,'utf8').includes(prefix+version+"'"),path);
 }
});
