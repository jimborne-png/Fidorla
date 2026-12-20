"""Chat -> Forge -> iframe -> IndexedDB. Intercepted provider, real host execution."""
import importlib.util
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
src=Path('index.html').read_text().replace('MainMenu80.mount();','window.core=Core210;window.dev=Development74;MainMenu80.mount();')
case='Entwickle ein eigenständiges Werkzeug namens Musikalische Sanduhr. Mit Start, Pause und Musik.'
calc='Erstelle einen interaktiven Taschenrechner namens Präzisionsrechner.'
holdout='Entwickle eine interaktive App namens Farbklang mit Musik wie im Musikstudio. Verdopple per Knopf den Eingabewert. Das Werkzeug dauerhaft speichern und öffnen.'
review=json.dumps(dict(allowed=True,issues=[],warnings=[]))
contract=dict(version='1',methods=dict(double=dict(description='Ganze Zahl verdoppeln',input=dict(type='object',properties=dict(n=dict(type='integer')),required=['n'],additionalProperties=False),output=dict(type='integer'),tests=[dict(input=dict(n=7),expected=14),dict(input=dict(n=-2),expected=-4)])))
fixture="""<!doctype html><html><head><title>Farbklang</title><meta name="fidorla-invoke" content="double"></head>
<body><input type="number" id="num"><button id="go">Verdoppeln</button><output id="out"></output>
<script>
const double=n=>n*2;
document.getElementById('go').onclick=()=>document.getElementById('out').textContent=double(Number(document.getElementById('num').value));
window.addEventListener('message',e=>{
 const m=e.data;
 if(e.source!==parent||m?.channel!=='fidorla-invoke'||m.method!=='double')return;
 parent.postMessage({channel:'fidorla-invoke-result',request:m.request,ok:true,result:double(m.input.n)},'*')
})
</script><script type="application/json" id="fidorla-contract">"""+json.dumps(contract)+'</script></body></html>'

def exercise():
    frame=h.page.frame_locator('.toolWindowBody iframe').last
    frame.locator('#num').fill('31')
    frame.locator('#go').click()
    expect(frame.locator('#out')).to_have_text('62')

def dispatch(path):
    # Stop at Forge entry. The example requests must not create real tools.
    marker="async function build(t,signal,target=null,history=[],roadmap=null,mode='legacy',gate293=null,revision294=null,showResult=true){"
    assert src.count(marker)==1
    h.boot(path,src.replace(marker,marker+"return 'FORGE '+mode;"))
    try:
        cases=[calc,case,holdout,
          'Nutze deine Werkzeugentwicklung und baue mir ein interaktives Werkzeug mit Tasten.',
          'Auftrag: Erstelle einen interaktiven Rechner für Bildgrößen.',
          'Erstelle eine eigenständige App mit Song und Startknopf.',
          'Könntest du mir eine interaktive Anwendung mit Reglern entwickeln?',
          'Erstelle eine musikalische Sanduhr. Sie soll als eigenständiges Werkzeug mit Tasten laufen.',
          'Erstelle ein interaktives Werkzeug für die Rhythmusanalyse. Kein GitHub-Patch.',
          'Programmiere eine Web-App mit einer Animation und drei Schaltflächen.']
        for t in cases:
            row,posts=h.submit(t)
            assert 'FORGE interactive' in row['t'] and not posts,(t,row['t'])
        excluded=['Erstelle einen Song über eine interaktive App.',
          'Entwickle das Musikstudio weiter.','GitHub-Patch: Ergänze ein HTML-Werkzeug.',
          'Erstelle nur einen Plan für eine interaktive App.',
          'Analysiere die vorhandenen Werkzeuge.',
          'Erstelle eine HTML-App noch nicht. Bitte nur beschreiben.',
          'Baue keine interaktive Anwendung.',
          'Erstelle eine HTML-App. Nicht ausführen.',
          'Erstelle eine Geschichte über einen Taschenrechner.',
          'Erstelle eine wiederverwendbare Fähigkeit zum Zählen.',
          'Entwickle den Quellcode deiner Hauptanwendung weiter.',
          'Erstelle eine Java-App mit Tasten.']
        for t in excluded:
            assert h.ev("t=>core.interactiveBuild(t,[],'legacy')",t) is None,t
        assert h.ev("""()=>{
          const pair=[{role:'user',t:'Entwurf des Farbmischers'}, {role:'assistant',t:'```html\\n<html>Entwurf</html>\\n```'}];
          const go=rows=>core.interactiveBuild('Setze diesen HTML-Entwurf als interaktives Werkzeug um.',rows,'legacy');
          return go(pair)?.history.length===2&&!go([...pair,{role:'user',t:'Themenwechsel'}])&&
            !go([pair[0],{...pair[1],project:'elsewhere'}])&&!go([pair[0],{...pair[1],localDisplay:'lokal'}])&&
            !go([pair[0],{...pair[1],withdrawn:true}])&&dev.needsStorage('Messwerte dauerhaft speichern')&&dev.needsStorage('Messwerte im Werkzeug dauerhaft speichern')&&
            !dev.needsStorage('Das Werkzeug dauerhaft speichern');
        }""")
        print('Forge entry',len(cases),'exclusions',len(excluded),'and draft scope OK')
    finally:
        h.browser.close()

def build(path):
    h.boot(path,src)
    try:
        row,requests=h.submit(holdout,fixture,review,approve=[True])
        assert len(requests)==2 and requests[0][0]['request']==holdout and requests[1][0]['code']==fixture
        assert not requests[0][0]['conversation'] and not requests[0][0]['previous']
        assert '2/2' in row['t'] and 'Erneutes Rücklesen: OK' in row['t'],row['t']
        tool,=h.ev("()=>T.Storage.all('tools')")
        v=tool['versions'][0]
        assert v['code']==fixture and tool['category']=='Werkzeuge & Apps'
        assert v['standard223']['state']=='Vertrag und Sollwerttests bestanden'
        assert [x['ok'] for x in v['standard223']['tests']]==[True,True]
        exercise()
        print('2 simulated POSTs, isolated contract and UI holdout OK')
    finally:
        h.browser.close()
    h.boot(path,src)
    try:
        assert h.ev("async id=>(await T.Storage.get('memory','forge:active')).value===id",tool['id'])
        h.loc('#menu').click()
        h.loc('#nav80').get_by_role('button',name='Farbklang',exact=True).first.click()
        h.page.get_by_role('button',name='Vollbild oder zurück').last.click()
        exercise()
        print('IndexedDB restart, reopen and interaction OK')
    finally:
        h.browser.close()

def wrong_result(path):
    h.boot(path,src)
    try:
        # Keep declared results fixed, corrupt the implementation only.
        broken=fixture.replace('n*2','n*3')
        row,_=h.submit(holdout,broken,review,approve=[True,False])
        assert 'nicht freigegeben' in row['t'] and not h.ev("()=>T.Storage.all('tools')")
        assert h.ev("""async()=> (await T.Storage.all('memory')).some(r=>r.id.startsWith('quality227:draft:')&&r.value.state==='Vertragsprüfung offen')""")
        print('Wrong implementation rejected despite positive review')
    finally:
        h.browser.close()

def decline(path):
    h.boot(path,src)
    try:
        row,_=h.submit(holdout,fixture,review,approve=[False,False])
        assert 'nicht freigegeben' in row['t'] and not h.ev("()=>T.Storage.all('tools')")
        assert not h.loc('.toolWindowBody iframe').count()
        print('Refused qualification and draft save, no published tool OK')
    finally:
        h.browser.close()

with sync_playwright() as pw:
    h.pw=pw
    for test in (dispatch,build,decline,wrong_result):
        with tempfile.TemporaryDirectory() as path:
            test(path)
    assert not h.errors,h.errors
