'use strict';
// A GitHub-authorized, single-purpose writer. No candidate code execution, main writes,
// force updates, workflow edits, or user-supplied URLs. Review/merge stays separate.
const REPOSITORY='jimborne-png/Fidorla',hex40=/^[a-f0-9]{40}$/,hex64=/^[a-f0-9]{64}$/;
function need(ok,msg){if(!ok)throw Error(msg);}
function sha(v){need(typeof v==='string'&&hex40.test(v),'Invalid Git object SHA');return v;}
function branchFor(hash){need(typeof hash==='string'&&hex64.test(hash),'Invalid package SHA-256');return 'fidorla/patch-'+hash;}
function reconstruct(original,edits){let pos=0,out='';for(const e of edits){out+=original.slice(pos,e.offset)+e.after;pos=e.offset+e.before.length;}return out+original.slice(pos);}
async function stagePatch({api,identity,packageHash,candidate,candidateHash,hash,base64,createPR,report}){
 need(identity&&hex40.test(identity.commit)&&hex40.test(identity.tree)&&hex40.test(identity.blob),'Invalid original identity');
 need(typeof candidate==='string'&&candidate.length<=4000000&&hash(candidate)===candidateHash,'Candidate hash mismatch before staging');
 const branch=branchFor(packageHash),ref='refs/heads/'+branch,refPath='/git/ref/heads/'+branch;
 report.branch=branch;report.baseCommit=identity.commit;report.packageSha256=packageHash;report.candidateSha256=candidateHash;
 const current=await api('GET','/git/ref/heads/main');need(sha(current.object?.sha)===identity.commit,'main changed before staging');
 const existing=await api('GET',refPath,null,true);need(existing===null,'Patch branch already exists; inspect existing branch, do not overwrite');
 const blob=sha((await api('POST','/git/blobs',{content:base64(candidate),encoding:'base64'})).sha);
 const newTree=sha((await api('POST','/git/trees',{base_tree:identity.tree,tree:[{path:'index.html',mode:'100644',type:'blob',sha:blob}]})).sha);
 const commit=sha((await api('POST','/git/commits',{message:'Fidorla reviewed patch candidate '+packageHash,tree:newTree,parents:[identity.commit]})).sha);
 report.candidateCommit=commit;report.candidateBlob=blob;
 const again=await api('GET','/git/ref/heads/main');need(sha(again.object?.sha)===identity.commit,'main changed; no branch created');
 const created=await api('POST','/git/refs',{ref,sha:commit});need(created.ref===ref&&created.object?.sha===commit,'Branch creation response not confirmed');
 const readback=await api('GET',refPath);need(readback.ref===ref&&readback.object?.sha===commit,'Branch readback mismatch');
 const gitCommit=await api('GET','/git/commits/'+commit);
 need(gitCommit.sha===commit&&gitCommit.tree?.sha===newTree&&Array.isArray(gitCommit.parents)&&gitCommit.parents.length===1&&gitCommit.parents[0].sha===identity.commit,'Commit readback mismatch');
 const gitTree=await api('GET','/git/trees/'+newTree);
 need(gitTree.sha===newTree&&Array.isArray(gitTree.tree)&&gitTree.tree.some(x=>x.path==='index.html'&&x.sha===blob&&x.mode==='100644'),'Candidate tree readback mismatch');
 report.branchVerified=true;report.compareUrl='https://github.com/'+REPOSITORY+'/compare/main...'+branch+'?expand=1';
 const after=await api('GET','/git/ref/heads/main');
 if(after.object?.sha!==identity.commit){report.state='staged-base-moved';report.note='main changed after branch creation; review/rebase externally, no merge.';return report;}
 report.state='staged';
 if(createPR){
  try{
   const pr=await api('POST','/pulls',{title:'Fidorla patch candidate '+packageHash.slice(0,12),head:branch,base:'main',draft:true,body:'Independent static validation completed. Human review and functional testing required. No automatic merge.\n\nBase commit: '+identity.commit+'\nCandidate commit: '+commit+'\nPatch SHA-256: '+packageHash+'\nCandidate SHA-256: '+candidateHash});
   need(pr.head?.sha===commit&&pr.base?.ref==='main'&&Number.isSafeInteger(pr.number),'Pull request readback mismatch');
   report.pullRequest={number:pr.number,url:'https://github.com/'+REPOSITORY+'/pull/'+pr.number,draft:pr.draft===true};report.state='draft-pr-created';
  }catch(e){report.note='Branch staged; automatic draft PR not confirmed: '+String(e.message||e).slice(0,300)+'. Use compare URL.';}
 }
 return report;
}
async function selfTest(hash){
 const identity={commit:'a'.repeat(40),tree:'b'.repeat(40),blob:'c'.repeat(40)},candidate='candidate',packageHash='d'.repeat(64),candidateHash=hash(candidate),blob='e'.repeat(40),tree='f'.repeat(40),commit='1'.repeat(40),branch=branchFor(packageHash),ref='refs/heads/'+branch,refPath='/git/ref/heads/'+branch;
 const rows=[];
 async function run(name,opts,expect){
  const calls=[],report={state:'failed'};let reads=0;
  const api=async(method,path,body,missing)=>{calls.push({method,path,body});
   if(method==='GET'&&path==='/git/ref/heads/main'){reads++;return {object:{sha:opts.staleAt===reads?'2'.repeat(40):identity.commit}};}
   if(method==='GET'&&path===refPath)return calls.some(x=>x.method==='POST'&&x.path==='/git/refs')?{ref,object:{sha:opts.badReadback?'2'.repeat(40):commit}}:opts.existing?{ref,object:{sha:commit}}:null;
   if(method==='POST'&&path==='/git/blobs')return {sha:blob};
   if(method==='POST'&&path==='/git/trees')return {sha:tree};
   if(method==='POST'&&path==='/git/commits')return {sha:commit};
   if(method==='POST'&&path==='/git/refs')return {ref:body.ref,object:{sha:body.sha}};
   if(method==='GET'&&path==='/git/commits/'+commit)return {sha:commit,tree:{sha:tree},parents:[{sha:identity.commit}]};
   if(method==='GET'&&path==='/git/trees/'+tree)return {sha:tree,tree:[{path:'index.html',mode:'100644',sha:blob}]};
   if(method==='POST'&&path==='/pulls'){if(opts.prDenied)throw Error('HTTP 403');return {number:42,head:{sha:commit},base:{ref:'main'},draft:true};}
   throw Error('Unexpected mocked endpoint');
  };
  let error=null;try{await stagePatch({api,identity,packageHash,candidate,candidateHash:opts.badHash?'0'.repeat(64):candidateHash,hash,base64:s=>s,createPR:opts.pr===true,report});}catch(e){error=e.message;}
  const noMainWrites=calls.every(c=>c.method==='GET'||(c.method==='POST'&&['/git/blobs','/git/trees','/git/commits','/git/refs','/pulls'].includes(c.path)&&!(c.path==='/git/refs'&&c.body.ref!==ref)&&!(c.path==='/git/trees'&&(c.body.tree.length!==1||c.body.tree[0].path!=='index.html'))));
  rows.push({name,ok:noMainWrites&&expect({calls,report,error})});
 }
 const created=x=>x.calls.some(c=>c.method==='POST'&&c.path==='/git/refs');
 const pr=x=>x.calls.some(c=>c.path==='/pulls');
 await run('stage and read back only dedicated branch',{},x=>!x.error&&x.report.branchVerified&&x.report.state==='staged'&&created(x)&&!pr(x));
 await run('draft PR only when requested',{pr:true},x=>!x.error&&x.report.state==='draft-pr-created'&&pr(x));
 await run('PR permission failure preserves staged branch',{pr:true,prDenied:true},x=>!x.error&&x.report.state==='staged'&&x.report.note.includes('403'));
 await run('stale base before writes',{staleAt:1},x=>!!x.error&&x.calls.every(c=>c.method==='GET'));
 await run('stale base before ref creation',{staleAt:2},x=>!!x.error&&!created(x));
 await run('main moves after staging; no PR',{staleAt:3,pr:true},x=>!x.error&&x.report.state==='staged-base-moved'&&!pr(x));
 await run('existing branch never overwritten',{existing:true},x=>!!x.error&&x.calls.every(c=>c.method==='GET'));
 await run('candidate digest mismatch before network',{badHash:true},x=>!!x.error&&x.calls.length===0);
 await run('wrong branch readback blocks PR',{badReadback:true,pr:true},x=>!!x.error&&!pr(x));
 need(rows.every(x=>x.ok),'Stage self-tests failed: '+JSON.stringify(rows));return rows;
}

module.exports={stagePatch,reconstruct};

if(require.main===module)(async()=>{
 const fs=require('node:fs'),crypto=require('node:crypto'),vm=require('node:vm'),cp=require('node:child_process'),verify=require('./verify.cjs');
 const hash=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
 if(process.argv[2]==='--self-test'){console.log(JSON.stringify(await selfTest(hash),null,2));return;}
 const report={schema:'fidorla-staging-1',version:'2.3.199',state:'failed',runId:process.env.GITHUB_RUN_ID||null,runAttempt:process.env.GITHUB_RUN_ATTEMPT||null,branchVerified:false,scope:'Static validation and staging only. No candidate execution, main write, merge or deployment.'};
 try{
  need(process.env.GITHUB_EVENT_NAME==='workflow_dispatch'&&process.env.GITHUB_REF==='refs/heads/main'&&process.env.GITHUB_REPOSITORY===REPOSITORY,'Trusted manual main workflow required');
  const event=JSON.parse(fs.readFileSync(process.env.GITHUB_EVENT_PATH,'utf8'));
  need(event.inputs?.confirm_stage==='true','Explicit GitHub staging authorization required');
  const raw=event.inputs?.patch_json,declared=event.inputs?.package_sha256;
  need(typeof raw==='string'&&Buffer.byteLength(raw,'utf8')<=60000&&hex64.test(declared||''),'Input budget or package SHA-256');
  const p=JSON.parse(raw),original=fs.readFileSync('index.html','utf8'),git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8'}).trim();
  const identity={commit:git('rev-parse','HEAD'),tree:git('rev-parse','HEAD^{tree}'),blob:git('rev-parse','HEAD:index.html'),sha256:hash(original)};
  need(identity.commit===process.env.GITHUB_SHA,'Trusted checkout SHA mismatch');
  const bytes=Buffer.from(original,'utf8');need(crypto.createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex')===identity.blob,'Checkout blob mismatch');
  const vendor=verify.scripts(original).rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  need(vendor.length===1,'Trusted parser missing');const sandbox={};vm.runInNewContext(vendor[0].code,sandbox,{timeout:5000});
  need(typeof sandbox.acorn?.parse==='function','Trusted parser unavailable');const parse=sandbox.acorn.parse;
  const checked=verify.validatePatch(original,p,identity,parse,hash,declared);
  report.validation=checked;report.selfTests=await selfTest(hash);
  const candidate=reconstruct(original,p.edits);
  const token=process.env.FIDORLA_STAGE_TOKEN;need(typeof token==='string'&&token.length>10,'GitHub job token unavailable');
  const api=async(method,path,body,allow404=false)=>{
   const get=/^\/git\/ref\/heads\/(?:main|fidorla\/patch-[a-f0-9]{64})$|^\/git\/(?:commits|trees)\/[a-f0-9]{40}$/;
   need(method==='GET'&&get.test(path)||method==='POST'&&['/git/blobs','/git/trees','/git/commits','/git/refs','/pulls'].includes(path),'Disallowed GitHub operation');
   const res=await fetch('https://api.github.com/repos/'+REPOSITORY+path,{method,redirect:'error',signal:AbortSignal.timeout(15000),headers:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{})});
   if(allow404&&res.status===404)return null;
   need(res.ok,'GitHub HTTP '+res.status+' for '+method+' '+path);return await res.json();
  };
  await stagePatch({api,identity,packageHash:declared,candidate,candidateHash:checked.candidateSha256,hash,base64:s=>Buffer.from(s,'utf8').toString('base64'),createPR:event.inputs?.create_draft_pr==='true',report});
 }catch(e){report.error=String(e.message||e).slice(0,500);process.exitCode=1;}
 finally{fs.writeFileSync('staging-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));if(process.env.GITHUB_STEP_SUMMARY)fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,'## Fidorla staging\n\nState: **'+report.state+'**\n\nPackage: '+(report.packageSha256||'unconfirmed')+'\n\nCandidate commit: '+(report.candidateCommit||'unconfirmed')+'\n\n'+(report.compareUrl||'')+'\n\nNo automatic merge or deployment.\n');}
})().catch(e=>{console.error(String(e.message||e));process.exitCode=1;});
