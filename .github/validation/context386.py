"""P10. Real Chromium and IndexedDB with synthetic data. Providers intercepted by p34."""
import importlib.util
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
src=Path('index.html').read_text().replace('return {editTarget,creativeSelectTool',
 'window.lab={Scope299,Core210,Chain222,EvidenceCycle300,Host220,OpenWork305,Source234,Quality227};return {editTarget,creativeSelectTool')
def privacy():
    result=h.ev("""async()=>{
      const rows=[],p='legacy',signal=new AbortController().signal;
      for(const [i,c] of [{},{scope:'once'},{stalled:true},{cancelled:true},{},{},{}].entries()){
        rows.push({role:'user',t:'Aufgabe '+i,requestId:'u'+i,project:p,withdrawn:i===4},
          {role:'assistant',t:'Ergebnis '+i,requestId:i===5?'wrong':'u'+i,project:p,cognition:c,localDisplay:i===6});
      }
      rows.push({role:'assistant',t:'Aussen',project:'andere'});
      const save=await T.Storage.get('memory','chat');
      await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
      const ctx=await lab.Scope299.recentContext(p,signal);
      const data=[...ctx.pool.keys()],pick=id=>lab.Scope299.selection({refs:[id]},ctx).map(r=>r.id);
      if(save)await T.Storage.put('memory',save);
      return [data,pick('C2'),pick('C12'),T.CognitiveEngine.exchanges(rows,p).filter(b=>!b.skip&&!b.once).map(b=>b.a)];
    }""")
    assert result==[['C1','C2','C11','C12'],['C1','C2'],['C12'],['Ergebnis 0']],result
    print('PASS scope, local-only, withdrawal, request pairing')
if __name__=='__main__':
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as path:
        h.pw=pw
        h.boot(path,src)
        try:
            privacy()
            assert not h.errors,h.errors
        finally:
            h.browser.close()
