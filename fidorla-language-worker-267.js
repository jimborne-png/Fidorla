// Fidorla local text inference; no tool or provider API calls.
const CDN='https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/';
const MODEL='onnx-community/gemma-3-270m-it-ONNX',REV='2dbbfdb1b59bd034eb959428c6a7da9dd7ea27f0';
const WORKER_REV='269';
let generator=null,busy=false;
function quality(text,question=''){
 const words=v=>String(v||'').normalize('NFKC').toLowerCase().match(/[\p{L}\p{N}]+/gu)||[];
 const w=words(text),q=words(question);
 if(!w.length||String(text).length>6000)return 'Leere oder überlange Antwort';
 if(q.length&&w.join(' ')===q.join(' '))return 'Frage wiederholt';
 if(/\b(?:lokaler sprachtest|teilnahme an einem lokalen sprachtest|(?:folgende|aktuelle) anfrage enthalten|(?:anfrage|aufgabenstellung) ist in der regel)\b/iu.test(text))return 'Metatext statt Antwort';
 for(let n=2;n<=5;n++){const counts=new Map();for(let i=0;i+n<=w.length;i++){const k=w.slice(i,i+n).join(' ');const count=(counts.get(k)||0)+1;counts.set(k,count);if(count>=3&&n>=3||count>=4&&n===2)return 'Wiederholungsschleife';}}
 if(w.length>=16&&new Set(w).size/w.length<.35)return 'Zu geringe Wortvielfalt';
 if(w.length>=25&&!/[.!?…]["'»”)]*\s*$/u.test(text))return 'Antwort wahrscheinlich abgeschnitten';
 return '';
}
async function generate(messages,max,retry=false){
 const question=messages.at(-1)?.content||'';
 let reason='Keine Modellantwort';
 for(let attempt=0;attempt<(retry?2:1);attempt++){
  const output=await generator(messages,{max_new_tokens:max,do_sample:attempt===1,repetition_penalty:1.15,no_repeat_ngram_size:4,return_full_text:false,...(attempt?{temperature:0.65,top_p:0.9,top_k:40}:{})});
  const value=output?.[0]?.generated_text;
  const text=typeof value==='string'?value.trim():Array.isArray(value)&&value.at(-1)?.role==='assistant'?String(value.at(-1).content||'').trim():'';
  reason=quality(text,question);if(!reason)return {text,attempts:attempt+1};
 }
 return {text:null,reason,attempts:retry?2:1};
}
self.onmessage=async e=>{
 const {id,action,download,messages}=e.data||{};if(typeof id!=='string'||busy)return;busy=true;let phase='Laufzeit',lastFile='';
 const result=d=>self.postMessage({id,type:'result',workerRev:WORKER_REV,...d});
 try{
  if(action==='load'){
   if(!generator){
    const {pipeline,env}=await import(CDN+'transformers.min.js');
    env.allowLocalModels=false;env.allowRemoteModels=download===true;env.useBrowserCache=true;env.useWasmCache=true;
    const ort=env.backends.onnx;ort.wasm.numThreads=1;ort.wasm.proxy=false;
    // Gemma Q4 needs the CPU GatherBlockQuantized kernel, not the asyncify WebGPU build.
    const version=String(ort.versions?.web||'');if(!/^[0-9][0-9A-Za-z.+-]*$/.test(version))throw Error('ONNX-Runtime-Version unbekannt');
    const dist='https://cdn.jsdelivr.net/npm/onnxruntime-web@'+version+'/dist/';
    ort.wasm.wasmPaths={mjs:dist+'ort-wasm-simd-threaded.mjs',wasm:dist+'ort-wasm-simd-threaded.wasm'};
    phase='Modelldateien';
    generator=await pipeline('text-generation',MODEL,{revision:REV,dtype:'q4',device:'wasm',local_files_only:download!==true,progress_callback:x=>{const file=String(x.file||'').split('/').pop().replace(/[^a-zA-Z0-9_.-]/g,'').slice(0,50);if(file)lastFile=file;self.postMessage({id,type:'progress',label:(x.status==='progress'&&Number.isFinite(x.progress)?'Download '+Math.round(x.progress)+' %':'Modell '+String(x.status||'laden').slice(0,25))+(file?' · '+file:'')});}});
    env.allowRemoteModels=false;
   }
   phase='Testgenerierung';const probe=await generate([{role:'user',content:'Hallo!'}],32,true);result({ready:true,probe:probe.text,probeReason:probe.reason||'',attempts:probe.attempts});
  }else if(action==='generate'&&generator&&Array.isArray(messages)&&messages.length>=1&&messages.length<=7&&messages.length%2===1&&messages.every((m,i)=>m?.role===(i%2?'assistant':'user')&&typeof m.content==='string'&&m.content.trim()&&m.content.length<=8000)&&messages.reduce((n,m)=>n+m.content.length,0)<=12000){
   phase='Generierung';result(await generate(messages,96,true));
  }else throw Error('INVALID_ACTION');
 }catch(e){const name=String(e?.name||'Error').replace(/[^a-zA-Z0-9]/g,'').slice(0,30);const detail=action==='load'?String(e?.message||e||'').replace(/https?:\/\/[^\s"'<>]+/g,u=>u.split(/[?#]/)[0].split('/').pop()).replace(/[\r\n\t]+/g,' ').slice(0,105):'Lokale Textgenerierung fehlgeschlagen';self.postMessage({id,type:'error',error:phase+' ('+name+'): '+detail+(lastFile?' · Datei '+lastFile:'')});}
 finally{busy=false;}
};
