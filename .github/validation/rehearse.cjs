'use strict';
// Rehearse the actual staging path using real Git objects in an isolated bare repo.
// No network, GitHub token, remote mutation or execution of candidate application code.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm'),cp=require('node:child_process');
const verify=require('./verify.cjs'),{stagePatch,reconstruct}=require('./stage.cjs');
const hash=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const need=verify.need;
const exec=(args,opts={})=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:8*1024*1024,...opts}).trim();
const report={schema:'fidorla-rehearsal-1',state:'failed',checks:[],scope:'Actual baseline and real isolated Git objects; simulated GitHub transport; no remote writes or candidate execution.'};
let temp;
(async()=>{
 try{
  const original=fs.readFileSync('index.html','utf8');
  const identity={commit:exec(['rev-parse','HEAD']),tree:exec(['rev-parse','HEAD^{tree}']),blob:exec(['rev-parse','HEAD:index.html']),sha256:hash(original)};
  report.original=identity;
  need(!process.env.GITHUB_SHA||process.env.GITHUB_SHA===identity.commit,'Checkout mismatch');
  const parser=verify.scripts(original).rows.filter(x=>/\bid\s*=\s*["']studio79-acorn["']/i.test(x.attr));
  need(parser.length===1,'Trusted parser missing');
  const sandbox={};vm.runInNewContext(parser[0].code,sandbox,{timeout:5000});
  const parse=sandbox.acorn.parse;
  const anchor='function splitKnown(text,known){';
  const offset=original.indexOf(anchor);
  need(offset>=0&&original.lastIndexOf(anchor)===offset,'Rehearsal anchor missing or ambiguous');
  const edits=[{function:'Memory233.splitKnown',offset:offset+anchor.length,before:'',after:' /* isolated staging rehearsal */'}];
  const candidate=reconstruct(original,edits);
  const p={format:'fidorla-github-patch-1',repository:'jimborne-png/Fidorla',branch:'main',path:'index.html',baseCommit:identity.commit,baseTree:identity.tree,baseBlob:identity.blob,baseSha256:identity.sha256,candidateSha256:hash(candidate),offsetUnit:'UTF-16',edits,validation:'static-only'};
  p.packageSha256=hash(JSON.stringify(p));
  report.validation=verify.validatePatch(original,p,identity,parse,hash,p.packageSha256);
  report.checks.push('Actual HTML anchor, reconstructed candidate and independent static validator');
  temp=fs.mkdtempSync(path.join(os.tmpdir(),'fidorla-rehearsal-'));
  const objectDir=exec(['rev-parse','--path-format=absolute','--git-path','objects']);
  const env={...process.env,GIT_AUTHOR_NAME:'Fidorla rehearsal',GIT_AUTHOR_EMAIL:'rehearsal@example.invalid',GIT_COMMITTER_NAME:'Fidorla rehearsal',GIT_COMMITTER_EMAIL:'rehearsal@example.invalid',GIT_INDEX_FILE:path.join(temp,'index')};
  const git=(args,input)=>exec(['--git-dir='+temp,...args],{env,input});
  git(['init','--bare']);
  fs.writeFileSync(path.join(temp,'objects','info','alternates'),objectDir+'\n');
  git(['update-ref','refs/heads/main',identity.commit]);
  const calls=[];
  const branch='fidorla/patch-'+p.packageSha256,ref='refs/heads/'+branch;
  const api=async(method,url,body,missing=false)=>{
   calls.push({method,url});
   if(method==='GET'&&url==='/git/ref/heads/main')return {ref:'refs/heads/main',object:{sha:git(['rev-parse','refs/heads/main'])}};
   if(method==='GET'&&url==='/git/ref/heads/'+branch){
    try{return {ref,object:{sha:git(['show-ref','--verify','--hash',ref])}};}catch(e){if(missing)return null;throw e;}
   }
   if(method==='POST'&&url==='/git/blobs'){
    need(body.encoding==='base64','Unexpected blob encoding');return {sha:git(['hash-object','-w','--stdin'],Buffer.from(body.content,'base64'))};
   }
   if(method==='POST'&&url==='/git/trees'){
    need(body.base_tree===identity.tree&&body.tree.length===1&&body.tree[0].path==='index.html'&&body.tree[0].mode==='100644','Unexpected tree scope');
    git(['read-tree',body.base_tree]);git(['update-index','--cacheinfo','100644,'+body.tree[0].sha+',index.html']);return {sha:git(['write-tree'])};
   }
   if(method==='POST'&&url==='/git/commits'){
    need(body.parents.length===1&&body.parents[0]===identity.commit,'Unexpected parent');
    return {sha:git(['commit-tree',body.tree,'-p',body.parents[0],'-m',body.message])};
   }
   if(method==='POST'&&url==='/git/refs'){
    need(body.ref===ref,'Unexpected ref');git(['update-ref',ref,body.sha,'0'.repeat(40)]);return {ref,object:{sha:git(['rev-parse',ref])}};
   }
   if(method==='GET'&&/^\/git\/commits\/[a-f0-9]{40}$/.test(url)){
    const sha=url.split('/').pop();return {sha,tree:{sha:git(['rev-parse',sha+'^{tree}'])},parents:git(['show','-s','--format=%P',sha]).split(' ').map(sha=>({sha}))};
   }
   if(method==='GET'&&/^\/git\/trees\/[a-f0-9]{40}$/.test(url)){
    const sha=url.split('/').pop();return {sha,tree:git(['ls-tree',sha,'index.html']).split('\n').map(line=>{const [mode,type,blob,file]=line.split(/\s+/);return {mode,type,sha:blob,path:file};})};
   }
   throw Error('Unexpected rehearsal operation: '+method+' '+url);
  };
  const staged={state:'failed'};
  const args={api,identity,packageHash:p.packageSha256,candidate,candidateHash:p.candidateSha256,hash,base64:s=>Buffer.from(s,'utf8').toString('base64'),createPR:false,report:staged};
  await stagePatch(args);
  need(staged.state==='staged'&&staged.branchVerified,'Staging did not confirm branch');
  report.checks.push('Production stagePatch executed against real isolated Git objects');
  need(git(['rev-parse','refs/heads/main'])===identity.commit&&exec(['rev-parse','HEAD'])===identity.commit,'Main changed');
  need(git(['diff','--name-only',identity.commit,staged.candidateCommit])==='index.html','Unexpected changed files');
  const readback=cp.execFileSync('git',['--git-dir='+temp,'show',staged.candidateCommit+':index.html'],{env,maxBuffer:8*1024*1024});
  need(hash(readback)===p.candidateSha256&&readback.equals(Buffer.from(candidate,'utf8')),'Candidate bytes differ');
  report.checks.push('Main unchanged, exactly index.html changed, candidate bytes and SHA-256 confirmed');
  const before=calls.length;let blocked=false;
  try{await stagePatch({...args,report:{}});}catch(e){blocked=String(e.message).includes('already exists');}
  need(blocked&&calls.slice(before).every(c=>c.method==='GET'),'Duplicate branch was not rejected before writes');
  report.checks.push('Duplicate patch rejected without writes');
  report.staging={state:staged.state,branch:staged.branch,branchVerified:staged.branchVerified,candidateCommit:staged.candidateCommit,candidateBlob:staged.candidateBlob,packageSha256:staged.packageSha256};
  report.state='passed';
 }catch(e){report.error=String(e.message||e).slice(0,1000);process.exitCode=1;}
 finally{if(temp)fs.rmSync(temp,{recursive:true,force:true});fs.writeFileSync('rehearsal-report.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));}
})();
