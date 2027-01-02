"""Real legacy import, mixed-release rejection and offline upgrade on loopback."""
import re, shutil, subprocess, sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

previous='2966db65656c61b046e4939e6010eca658aee0dc'
if '--from-366' in sys.argv:
    previous='cc2ebd8c24f266b92809b0aec1da218a17093eba'
start_version='2.3.366' if '--from-366' in sys.argv else '2.3.365'
if '--from-385' in sys.argv:
    previous='3d04e9bb4f6a5a14065dfcb1780891cb13c830de'
    start_version='2.3.385'
if '--from-386' in sys.argv:
    previous='8529b7914fc84508e03cc43af1f76b1816a9be80'
    start_version='2.3.386'
if '--from-387' in sys.argv:
    previous='a27419d60d3c4166a2766c4a32fe88cadcd5e5ef'
    start_version='2.3.387'
if '--from-388' in sys.argv:
    previous='d3a397be16cb639693aa612e76e34165359ef74e'
    start_version='2.3.388'
if '--from-389' in sys.argv:
    previous='f4fe40ed8a546ef9dbf652796585f94bf16b8e02'
    start_version='2.3.389'
if '--from-390' in sys.argv:
    previous='732bb6521ceca0dc042f55f033a6f76c0f2dc811'
    start_version='2.3.390'
if '--from-391' in sys.argv:
    previous='c27358668160d87210ad0f0e81ed0182c5d8e01f'
    start_version='2.3.391'
if '--from-392' in sys.argv:
    previous='a1832ac64be1a8394c0b99e1804d03d024ea6f1c'
    start_version='2.3.392'
if '--from-393' in sys.argv:
    previous='79b339b3905391a85b79894dfc28a3d75f03ab39'
    start_version='2.3.393'
if '--from-394' in sys.argv:
    previous='3c45b8e858a0c2fe281500158e5938758dd29b13'
    start_version='2.3.394'
if '--from-395' in sys.argv:
    previous='4685de3f9e9e8be0b5850a72f5855c294a3f0869'
    start_version='2.3.395'
if '--from-396' in sys.argv:
    previous='ed688432c14bd17857b4495263db795f7a079b9c'
    start_version='2.3.396'
names=['index.html','sw.js']
old={n:subprocess.check_output(['git','show',previous+':'+n]) for n in names}
new={n:Path(n).read_bytes() for n in names}
files=old.copy()
version=re.search(rb"const CACHE = 'fidorla-v([\d.]+)'",new['sw.js'])[1].decode()
class Server(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        name=self.path[1:] or 'index.html'
        data=b'<title>Seed</title>' if name=='blank' else files.get(name)
        if not data:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type','text/javascript' if name=='sw.js' else 'text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
server=ThreadingHTTPServer(('127.0.0.1',0),Server)
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)+'/'
snapshot="""async()=> {
 const db=await new Promise(r=>{const q=indexedDB.open('FidorlaCoreDB');q.onsuccess=()=>r(q.result)});
 const get=(s,id)=>new Promise(r=>{const q=db.transaction(s).objectStore(s).get(id);q.onsuccess=()=>r(q.result)});
 const data=await Promise.all(['migration','legacy:FidorlaDB:memory:note','identity363:legacy','task-memory:v1','chat'].map(id=>get('memory',id)).concat(get('tools','legacytest')));
 db.close();return data
}"""
update="""async()=> {
 const r=await navigator.serviceWorker.getRegistration();
 const pending=new Promise(resolve=>{
  r.addEventListener('updatefound',()=>{
   const candidate=r.installing;
   candidate.onstatechange=()=>{if(['activated','redundant'].includes(candidate.state))resolve(candidate.state)};
  },{once:true});
  setTimeout(()=>resolve('timeout'),12000);
 });
 await r.update();return await pending;
}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=b.new_page()
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    ev=page.evaluate
    page.goto(url+'blank')
    ev("""()=>new Promise(resolve=>{
      const q=indexedDB.open('FidorlaDB',1);
      q.onupgradeneeded=()=>{
       const s=q.result.createObjectStore('memory',{keyPath:'id'});
       s.put({id:'note',value:'Archivzeichen'});
       s.put({id:'main',value:{turns:[{role:'user',project:'legacy',t:'Alte Unterhaltung'}],rules:[],facts:[]}});
       q.result.createObjectStore('tools',{keyPath:'id'}).put({id:'legacytest',name:'Beispiel',html:'<p>Abakus</p>'});
      };
      q.onsuccess=()=>{q.result.close();resolve(true)}
    })""")
    page.goto(url)
    assert start_version in page.title()
    page.locator('#messages').get_by_text('Alte Unterhaltung').first.wait_for()
    ev("""async()=>{await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await navigator.serviceWorker.ready}""")
    page.wait_for_function('!!navigator.serviceWorker.controller')
    ev("""()=>new Promise(resolve=>{
     const q=indexedDB.open('FidorlaCoreDB');
     q.onsuccess=()=>{
      const db=q.result,tx=db.transaction('memory','readwrite'),s=tx.objectStore('memory');
      s.put({id:'identity363:legacy',value:{schema:1,project:'legacy',versions:[{field:'Interessen',text:'Ich liebe Cyanotypie.',parent:0,id:'probe',time:Date.now(),source:'Eigener Entwurf',reason:'Meine Wahl'}]}});
      s.put({id:'task-memory:v1',value:{version:2,tasks:[{id:'beispiel',phase:'testing',project:'legacy',events:[]}]}});
      tx.oncomplete=()=>{db.close();resolve(true)}
     }
    })""")
    before=ev(snapshot)
    assert before[0]['value'] and before[1]['value']=='Archivzeichen' and 'Abakus' in str(before[-1])
    files['sw.js']=new['sw.js']
    assert ev(update)=='redundant'
    assert ev('caches.keys()')==['fidorla-v'+start_version] and ev(snapshot)==before
    print('Mismatched HTML refused, old cache and data intact')
    files.update(new)
    assert ev(update)=='activated'
    page.context.set_offline(True)
    response=page.reload()
    assert response.from_service_worker and response.headers['x-fidorla-version']==version and version in page.title()
    page.locator('#messages').get_by_text('Alte Unterhaltung').first.wait_for()
    assert ev('caches.keys()')==['fidorla-v'+version] and ev(snapshot)==before
    page.locator('#prompt').fill('Was ist dein Hobby?')
    page.locator('#send').click()
    page.locator('#messages').get_by_text('Ich liebe Cyanotypie.').first.wait_for()
    assert ev(snapshot)[:4]==before[:4] and not errors,errors
    print('Legacy migration, offline upgrade, user chat, work, profile, tool and offline answer OK',version)
    # Simulate the missing marker of an interrupted import with newer records already present.
    page.wait_for_function("""async()=> {
      const db=await new Promise(r=>{const q=indexedDB.open('FidorlaCoreDB');q.onsuccess=()=>r(q.result)});
      const chat=await new Promise(r=>{const q=db.transaction('memory').objectStore('memory').get('chat');q.onsuccess=()=>r(q.result)});
      db.close();return JSON.stringify(chat).includes('Cyanotypie')
    }""")
    current=ev(snapshot)
    ev("""()=>new Promise(resolve=>{
      const q=indexedDB.open('FidorlaCoreDB');
      q.onsuccess=()=>{
       const db=q.result,tx=db.transaction('memory','readwrite');
       tx.objectStore('memory').delete('migration');
       tx.oncomplete=()=>{db.close();resolve(true)}
      }
    })""")
    page.reload()
    page.locator('#messages').get_by_text('Ich liebe Cyanotypie.').first.wait_for()
    assert ev(snapshot)==current and not errors,errors
    print('Interrupted migration retry preserved the newer chat')
    b.close()
server.shutdown()
