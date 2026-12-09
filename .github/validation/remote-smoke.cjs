'use strict';
// Fixed, explicitly requested remote integration probe; no arbitrary patch input.
const fs=require('node:fs'),crypto=require('node:crypto'),vm=require('node:vm'),cp=require('node:child_process');
const verify=require('./verify.cjs'),{stagePatch,reconstruct}=require('./stage.cjs'),need=verify.need;
const repo='jimborne-png/Fidorla',hash=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8'}).trim();
const report={schema:'fidorla-remote-smoke-1',state:'failed',runId:process.env.GITHUB_RUN_ID||null,scope:'Fixed comment-only candidate; actual GitHub API; no merge or deployment.'};
(async()=>{
 try{
  need(process.env.GITHUB_REPOSITORY===repo&&process.env.GITHUB_REF==='refs/heads/main'&&process.env.GITHUB_EVENT_NAME==='push'&&process.env.GITHUB_RUN_ATTEMPT==='1','Unauthorized smoke context');
  const event=JSON.parse(fs.readFileSync(process.env.GITHUB_EVENT_PATH,'utf8'));
  need(event.head_commit?.message==='Authorize one fixed Fidorla remote staging smoke test'&&event.after===process.env.GITHUB_SHA,'Explicit smoke commit required');
  need(fs.readFileSync('.github/validation/remote-smoke-request.json','utf8').trim()==='{"request":"remote-smoke-1"}','Unknown smoke request');
  const original=fs.readFileSync('index.html','utf8'),identity={commit:git('rev-parse','HEAD'),tree:git('rev-parse','HEAD^{tree}'),blob:git('rev-parse','HEAD:index.html'),sha256:hash(original)};
  need(identity.commit===process.env.GITHUB_SHA,'Checkout identity mismatch');report.original=identity;
  const bytes=Buffer.from(original,'utf8'),blobHash=b=>crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
  need(blobHash(bytes)===identity.blob,'Checkout blob mismatch');
  const parsers=verify.scripts(original).rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  need(parsers.length===1,'Trusted parser missing');const sandbox={};vm.runInNewContext(parsers[0].code,sandbox,{timeout:5000});
  const anchor='function splitKnown(text,known){',i=original.indexOf(anchor);
  need(i>=0&&original.lastIndexOf(anchor)===i,'Missing or ambiguous anchor');
  const edits=[{function:'Memory233.splitKnown',offset:i+anchor.length,before:'',after:' /* remote staging smoke test 1 */'}];
  const candidate=reconstruct(original,edits),p={format:'fidorla-github-patch-1',repository:repo,branch:'main',path:'index.html',baseCommit:identity.commit,baseTree:identity.tree,baseBlob:identity.blob,baseSha256:identity.sha256,candidateSha256:hash(candidate),offsetUnit:'UTF-16',edits,validation:'static-only'};
  p.packageSha256=hash(JSON.stringify(p));
  report.validation=verify.validatePatch(original,p,identity,sandbox.acorn.parse,hash,p.packageSha256);
  const token=process.env.FIDORLA_STAGE_TOKEN;need(typeof token==='string'&&token.length>10,'Job token unavailable');
  const branch='fidorla/patch-'+p.packageSha256,ref='refs/heads/'+branch,expectedBlob=blobHash(Buffer.from(candidate,'utf8'));
  const api=async(method,url,body,allow404=false)=>{
   const get=url==='/git/ref/heads/main'||url==='/git/ref/heads/'+branch||/^\/git\/(?:commits|trees|blobs)\/[a-f0-9]{40}$/.test(url);
   let post=false;
   if(method==='POST'){
    if(url==='/git/blobs')post=body.encoding==='base64'&&body.content===Buffer.from(candidate,'utf8').toString('base64');
    if(url==='/git/trees')post=body.base_tree===identity.tree&&body.tree.length===1&&body.tree[0].path==='index.html'&&body.tree[0].sha===expectedBlob&&body.tree[0].mode==='100644';
    if(url==='/git/commits')post=body.parents.length===1&&body.parents[0]===identity.commit;
    if(url==='/git/refs')post=body.ref===ref;
   }
   need(method==='GET'&&get||method==='POST'&&post,'Operation outside fixed probe scope');
   const res=await fetch('https://api.github.com/repos/'+repo+url,{method,redirect:'error',signal:AbortSignal.timeout(30000),headers:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{})});
   if(allow404&&res.status===404)return null;
   need(res.ok,'GitHub HTTP '+res.status+' for '+method+' '+url);return await res.json();
  };
  report.staging={state:'failed'};
  await stagePatch({api,identity,packageHash:p.packageSha256,candidate,candidateHash:p.candidateSha256,hash,base64:s=>Buffer.from(s,'utf8').toString('base64'),createPR:false,report:report.staging});
  need(report.staging.branchVerified&&report.staging.state==='staged'&&report.staging.candidateBlob===expectedBlob,'Remote staging not confirmed');
  const remote=await api('GET','/git/blobs/'+expectedBlob);
  need(remote.sha===expectedBlob&&remote.encoding==='base64','Remote blob identity mismatch');
  const actual=Buffer.from(remote.content,'base64');
  need(actual.equals(Buffer.from(candidate,'utf8'))&&hash(actual)===p.candidateSha256,'Remote candidate bytes differ');
  const newCommit=await api('GET','/git/commits/'+report.staging.candidateCommit);
  const baseTree=await api('GET','/git/trees/'+identity.tree),newTree=await api('GET','/git/trees/'+newCommit.tree.sha);
  need(!baseTree.truncated&&!newTree.truncated,'Tree truncated');
  const normalize=t=>t.tree.map(x=>[x.path,x.mode,x.type,x.path==='index.html'?'candidate':x.sha]).sort((a,b)=>a[0].localeCompare(b[0]));
  need(JSON.stringify(normalize(baseTree))===JSON.stringify(normalize(newTree)),'Other tree entries changed');
  need((await api('GET','/git/ref/heads/main')).object.sha===identity.commit,'Main moved during smoke');
  report.checks=['Independent static validation','Production stagePatch with real GitHub API','Branch, commit and blob readback','Exact candidate bytes and SHA-256','Only index.html differs in candidate tree','Main unchanged'];
  report.state='passed';
 }catch(e){report.error=String(e.message||e).slice(0,1000);process.exitCode=1;}
 finally{fs.writeFileSync('remote-smoke-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
})();
