// Fidorla local text inference; no tool or provider API calls.
const CDN='https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/';
const MODEL='onnx-community/gemma-3-270m-it-ONNX',REV='2dbbfdb1b59bd034eb959428c6a7da9dd7ea27f0';
let generator=null,busy=false;
async function generate(messages,max){
 const output=await generator(messages,{max_new_tokens:max,do_sample:false,return_full_text:false});
 const value=output?.[0]?.generated_text;
 const text=typeof value==='string'?value:Array.isArray(value)&&value.at(-1)?.role==='assistant'?value.at(-1).content:null;
 if(typeof text!=='string'||!text.trim()||text.length>6000)throw Error('EMPTY_RESULT');
 return text.trim();
}
self.onmessage=async e=>{
 const {id,action,download,messages}=e.data||{};if(typeof id!=='string'||busy)return;busy=true;let phase='Laufzeit',lastFile='';
 const result=d=>self.postMessage({id,type:'result',...d});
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
   phase='Testgenerierung';const probe=await generate([{role:'user',content:'Antworte mit einem kurzen Gruß.'}],16);result({ready:true,probe});
  }else if(action==='generate'&&generator&&Array.isArray(messages)&&messages.length>=1&&messages.length<=7&&messages.length%2===1&&messages.every((m,i)=>m?.role===(i%2?'assistant':'user')&&typeof m.content==='string'&&m.content.trim()&&m.content.length<=8000)&&messages.reduce((n,m)=>n+m.content.length,0)<=12000){
   phase='Generierung';result({text:await generate(messages,112)});
  }else throw Error('INVALID_ACTION');
 }catch(e){const name=String(e?.name||'Error').replace(/[^a-zA-Z0-9]/g,'').slice(0,30);const detail=action==='load'?String(e?.message||e||'').replace(/https?:\/\/[^\s"'<>]+/g,u=>u.split(/[?#]/)[0].split('/').pop()).replace(/[\r\n\t]+/g,' ').slice(0,105):'Lokale Textgenerierung fehlgeschlagen';self.postMessage({id,type:'error',error:phase+' ('+name+'): '+detail+(lastFile?' · Datei '+lastFile:'')});}
 finally{busy=false;}
};
