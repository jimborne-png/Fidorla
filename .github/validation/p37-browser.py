"""P37. Real Chromium UI, sandboxed runtime tool and IndexedDB. Intercepted provider only."""
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
old='91563a0a50d31ac2e1d4ab7732c97e7a76c82266'
src=Path('index.html').read_text()
payloads=[]
code="""<!doctype html><meta name="fidorla-invoke" content="analyze_task">
<script>window.addEventListener('message',e=>{
 const m=e.data;
 if(e.source!==parent||m?.channel!=='fidorla-invoke'||m.method!=='analyze_task')return;
 parent.postMessage({channel:'fidorla-invoke-result',request:m.request,ok:!m.input.fail,
 result:m.input.invalid?42:{marker:'ZAUBERBLAU',size:m.input.text.length},error:'TESTFEHLER_813'},'*')
})</script>"""
def obj(**fields):
    return dict(type='object',additionalProperties=False,properties={k:dict(type=v) for k,v in fields.items()},required=list(fields))
sample=dict(text='Probe',fail=False,invalid=False)
schema=dict(description='Textlänge messen',input=obj(text='string',fail='boolean',invalid='boolean'),
            output=obj(marker='string',size='integer'),tests=[dict(input=sample,expected=dict(marker='ZAUBERBLAU',size=5))])
code+='<script type="application/json" id="fidorla-contract">'+json.dumps(dict(version='1',methods=dict(analyze_task=schema)))+'</script>'

def boot(path,source=src):
    h.boot(path,source)
    h.page.on('request',lambda r:payloads.append(r.post_data) if r.method=='POST' else None)

def install():
    h.ev("async code=>{await T.Storage.put('tools',{id:'probe37',name:'Testanalyse',active:0,versions:[{code}]})}",code)

def read(key):
    return h.ev("async key=>(await T.Storage.get('memory',key))?.value",key)

def direct(ok=True,**kw):
    before=len(payloads)
    q='Werkzeugaufruf: probe37 analyze_task '+json.dumps({**sample,'text':'EINGABE_LOKAL',**kw})
    h.submit(q,approve=[ok])
    assert len(payloads)==before
    return read('chat')['turns'][-1]

def follow(q,answer='Ich sehe den Vorgang.'):
    row,posts=h.submit(q,answer)
    assert len(posts)==1
    return row,posts[0][0]['context'].get('selfKnowledge',{}).get('invocation')

def check_private():
    for sentinel in ['ZAUBERBLAU','TESTFEHLER_813','EINGABE_LOKAL']:
        assert sentinel not in str(payloads),sentinel
    assert not h.errors,h.errors

def chain(share=False):
    q='Werkzeugkette: Verwende Testanalyse mit der Methode analyze_task für den Text Probe.'
    action=json.dumps(dict(action='call',toolId='probe37',method='analyze_task',input=sample))
    count=len(payloads)
    h.queue[:]=[action]
    h.loc('#prompt').fill(q)
    h.loc('#send').click()
    for _ in range(2):
        h.page.get_by_role('button',name='Ja',exact=True).last.click()
    consent=h.page.get_by_role('button',name='Ja' if share else 'Nein',exact=True).last
    consent.wait_for()
    h.wait("document.body.innerText.includes('Für den aktuellen Auftrag an das Textmodell übertragen')")
    if share:
        r=read('core210:invoke:legacy')
        h.queue[:]=[json.dumps(dict(action='finish',answer='Die Messung ist abgeschlossen.',evidenceIds=[r['id']]))]*3
    consent.click()
    h.wait('!T.busy')
    assert len(payloads)==count+(2 if share else 1),(len(payloads),count)
    return read('chain222:last:legacy')

with sync_playwright() as pw,tempfile.TemporaryDirectory() as path:
    h.pw=pw
    boot(path)
    install()
    row=direct()
    receipt=read('core210:invoke:legacy')
    entry=row['cognition']['executions'][0]
    assert entry['contract']=='Vertrag geprüft' and entry['id']==receipt['id']!=row['requestId']
    assert read('core210:invoke-receipt:'+entry['id']+':legacy')==receipt
    assert 'ZAUBERBLAU' in row['localDisplay'] and 'ZAUBERBLAU' not in row['t']
    assert entry['method'] in str(row['cognition']['local'])
    denied,ref=follow('Hast du gerade ein Werkzeug benutzt?','Ich habe kein Werkzeug benutzt.')
    assert ref['id']==entry['id'] and ref['requestId']==row['requestId'] and 'analyze_task' in denied['t']
    h.submit('Was hast du selbst gemacht?')
    assert 'analyze_task' in h.loc('#messages').inner_text().split('Was hast du selbst gemacht?')[-1]
    row=direct()
    reflection,posts=h.submit('Was hast du selbst gemacht?')
    assert row['cognition']['executions'][0]['id'] in reflection['t'] and not posts
    print('Direct, validation, denial correction, reflection OK')
    failed=direct(fail=True)
    assert 'TESTFEHLER_813' in failed['localDisplay']
    _,ref=follow('Was bedeutet diese Fehlermeldung?')
    assert ref['failure']['kind']=='Werkzeug meldete Fehler' and ref['id']!=entry['id']
    assert 'TESTFEHLER_813' in h.loc('#messages .ai').last.text_content()
    for cmd in ['Fehlerdiagnose','Werkzeugnachweis','Selbstreparaturstatus']:
        status,posts=h.submit(cmd)
        assert not posts and ref['id'] in status['t'] and 'Werkzeug meldete Fehler' in status['t']
    _,related=follow('Warum ist das fehlgeschlagen?')
    assert related['id']==ref['id']
    invalid=direct(invalid=True)
    assert invalid['cognition']['executions'][0]['contract']=='Vertrag verletzt'
    assert invalid['cognition']['failure']['stage']=='Ausgabeprüfung'
    assert direct(False)['cognition']['failure']['kind']=='Freigabe verweigert'
    check_private()
    print('Negative return, error lookup, rejected output, refused execution OK')
    # Controlled runtime failure, then a different unrelated incident. No repair is requested.
    h.ev("""()=>{
      const get=T.Storage.get;
      T.Storage.get=async (store,key)=>{
        if(store==='tools'&&key==='probe37'){
          T.Storage.get=get;
          throw new TypeError('Fixture runtime failure')
        }
        return get(store,key)
      }
    }""")
    js,calls=h.submit('Werkzeugaufruf: probe37 analyze_task {}')
    incident=js['cognition']['failure']
    assert not calls and incident['kind']=='TypeError' and incident['eventId']
    h.ev("()=>window.FidorlaRecovery281.capture(new RangeError('different'),'window')")
    report,calls=h.submit('Selbstreparaturstatus')
    assert not calls and incident['eventId'] in report['t'],report['t'][:160]
    print('Bound runtime incident instead of unrelated last error OK')
    trace=chain()
    row=read('chat')['turns'][-1]
    assert trace['state']=='Rückgabe bleibt lokal' and not trace['observations']
    assert trace['receipts'][0]['chatRequestId']==row['requestId']
    assert row['cognition']['orderId']==trace['id'] and 'ZAUBERBLAU' in row['localDisplay']
    _,ref=follow('Und was kam dabei heraus?')
    assert ref['share']=='verweigert' and ref['orderId']==trace['id']
    h.ev('m=>window.switchModel=m',h.posts[-1][2])
    _,again=follow('Was hast du gerade untersucht?')
    assert again==ref and h.posts[-1][2]!=h.posts[-2][2]
    h.browser.close()
    boot(path)
    assert 'ZAUBERBLAU' in h.loc('#messages').inner_text()
    _,again=follow('Hast du das wirklich gemacht?')
    assert again==ref
    assert follow('Wie geht es dir?')[1] is None
    assert follow('Und was kam dabei heraus?')[1] is None
    check_private()
    print('Refusal, cross-mode reference, switch, restart, topic boundary OK')
    trace=chain(True)
    assert trace['receipts'][0]['share']=='Einzelfreigabe'
    assert 'ZAUBERBLAU' in payloads[-1]
    payloads.clear()
    follow('Was hast du gerade untersucht?')
    check_private()
    # A missing receipt and an unrelated project must not revive the last return.
    receipt=read('core210:invoke:legacy')
    h.ev("async id=>{await T.Storage.remove('memory','core210:invoke-receipt:'+id+':legacy')}",receipt['id'])
    assert follow('Was kam dabei heraus?')[1] is None
    h.ev("""async()=>{
      const record=await T.Storage.get('memory','projects:v1');
      record.value.projects.push({...record.value.projects[0],id:'second',name:'Holdout'});
      record.value.active='second';
      await T.Storage.put('memory',record)
    }""")
    h.page.reload()
    h.wait('window.ready')
    assert follow('Was hast du gerade untersucht?')[1] is None
    assert receipt['id'] not in payloads[-1]
    check_private()
    print('Single-use consent, missing archive and project boundary OK')
    h.browser.close()

with sync_playwright() as pw,tempfile.TemporaryDirectory() as path:
    h.pw=pw
    boot(path,subprocess.check_output(['git','show',old+':index.html']).decode())
    install()
    chain()
    follow('Was hast du gerade untersucht?')
    assert 'ZAUBERBLAU' in payloads[-1]
    h.browser.close()
    payloads.clear()
    boot(path)
    assert 'ZAUBERBLAU' in h.loc('#messages').inner_text()
    follow('Was hast du gerade untersucht?')
    check_private()
    print('2.3.367 leak reproduced before upgrade, local display retained after upgrade OK')
    h.browser.close()
