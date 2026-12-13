"""Run from repository root with Python Playwright, Chromium and Node. No live credentials."""
from pathlib import Path
import tempfile
import json
import shutil
import re
import subprocess
from playwright.sync_api import sync_playwright

raw = Path("index.html").read_text()
for attrs, script in re.findall(r"<script([^>]*)>([\s\S]*?)</script>", raw, re.I):
    if 'application/json' not in attrs:
        subprocess.run(["node","--input-type=module","--check"],input=script,text=True,check=True)
subprocess.run(["node","--check","sw.js"],check=True)
html = raw
for a,b in [
    ('const keyFor=p=>{',"const keyFor=p=>{if(p==='groq')return 'fixture';"),
    ('return {editTarget,creativeSelectTool','window.testApp={Storage,Identity,Dialogue71,Memory233,Modal,Device,get turns(){return memory.turns}};return {editTarget,creativeSelectTool'),
    ('then(()=>Everyday.init())','then(()=>Everyday.init()).then(()=>window.ready=true)'),
    ('let sequence=(creativeRoute','if(window.switchModel)ready.reverse();let sequence=(creativeRoute'),
    ('if(opts.qualityAttempt&&!opts.fixedModel303)',"if(window.switchModel)sequence=sequence.filter(x=>x.m!==window.switchModel);if(opts.qualityAttempt&&!opts.fixedModel303)")]:
    assert html.count(a)==1,a
    html=html.replace(a,b)
url='http://localhost:3921/'
errors=[]
posts=[]
answers=[]
def intercept(route):
    req=route.request
    if req.url==url:
        return route.fulfill(content_type='text/html; charset=utf-8',body=html)
    if req.url.startswith('https://api.groq.com/'):
        cors={'Access-Control-Allow-Origin':'*'}
        if req.method=='GET':
            return route.fulfill(headers=cors,json={'data':[{'id':'llama-3.1-8b-instant'},{'id':'llama-3.3-70b-versatile'}]})
        if req.method=='POST':
            posts.append(req.post_data_json)
            return route.fulfill(headers=cors,json={'choices':[{'message':{'content':answers.pop(0) if answers else 'UNEXPECTED'},'finish_reason':'stop'}],'usage':{'total_tokens':17}})
    return route.abort()

def wait_for(*args,**kwargs):
    for _ in range(120):
        if ev(*args,**kwargs):return
        page.wait_for_timeout(70)
    raise AssertionError((args,errors))
def boot(pw,path):
    global browser,page,ev,loc
    browser=pw.chromium.launch_persistent_context(path,executable_path=shutil.which('chromium'),args=['--no-sandbox'],viewport={'width':390,'height':844})
    page=browser.pages[0]
    ev=page.evaluate
    loc=page.locator
    page.set_default_timeout(7000)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.route('**/*',intercept)
    page.goto(url)
    wait_for('window.ready')
def send(q,answer=None,approval=None):
    before=len(posts)
    n=ev('testApp.turns.length')
    if answer:answers.append(answer)
    loc('#prompt').fill(q)
    loc('#send').click()
    if approval is not None:
        page.get_by_role('button',name='Ja' if approval else 'Nein',exact=True).last.click()
    try:
        wait_for('n=>testApp.turns.length>n&&!document.querySelector("#send").disabled',arg=n)
    except Exception:
        print(q,loc('#messages').inner_text()[-440:],errors)
        raise
    got=ev('testApp.turns.at(-1)')
    assert len(posts)==before+int(bool(answer)) and not answers,(q,got)
    assert got['role']=='assistant'
    return got['t']
def packet():
    return json.loads(posts[-1]['messages'][-1]['content'])['context']
with tempfile.TemporaryDirectory() as path,sync_playwright() as pw:
    boot(pw,path)
    draft='Ich mag den Klang von Regen, weil ich damit viele Rhythmen verbinden kann.'
    assert draft in send('Entwirf deine eigene virtuelle Persönlichkeit.',draft)
    assert 'V1 gespeichert' in send('Speichere dein Persönlichkeitsprofil dauerhaft.',approval=True)
    assert 'unverändert' in send('Speichere deine Vorlieben: Dünen',approval=False)
    assert 'V2 gespeichert' in send('Speichere deine Vorlieben: Morgendämmerung',approval=True)
    assert 'Morgendämmerung' in send('Zeig dein Persönlichkeitsprofil.')
    assert 'V3 gespeichert' in send('Stelle dein Persönlichkeitsprofil V1 wieder her.',approval=True)
    assert 'Morgendämmerung' not in send('Zeige dein Persönlichkeitsprofil.')
    assert 'V4 gespeichert' in send('Ergänze dein Selbstbild: Tiefblau',approval=True)
    print('Entwurf, Ablehnung, Versionierung, Ergänzung, Rücklesen und Wiederherstellung OK')
    assert ev("testApp.Identity.route('Speichere meine Persönlichkeit.',null)")!='Profiländerung'
    assert ev("testApp.Identity.route('Beschreibe die Persönlichkeit der Figur Ada.',null)")==''
    assert 'keine' in send('Wer bin ich?','Ich habe keine bestätigten Angaben zu deinem Namen.')
    assert 'Tiefblau' not in str(packet())
    send('Ich mag Lakritz.','Dann vielleicht Salmiak?')
    assert 'Gesprächskontext' in send('Das war nur ein Scherz!')
    send('Wie geht es dir?', 'Heute ganz ruhig.')
    assert 'Lakritz' not in str(packet()) and 'Salmiak' not in str(packet())
    assert ev("testApp.Identity.route('Speichere mein Persönlichkeitsprofil.',null)")!='Profiländerung'
    assert ev("testApp.Identity.route('Bitte speichere dein Profil nicht.',null)")!='Profiländerung'
    assert 'Vorgaben' not in send('Ich mag grünen Tee.','Verstehe.')
    ev('''async()=>{const S=testApp.Storage,entry={text:"Ich mag grünen Tee."};
      for(const [id,value] of [['knowledge:v1',{entries:[{...entry,id:'test',category:'Persönliche Vorlieben'}]}],
       ['development74:ledger',{rules:[entry],events:[]}],['core210:experiences',[{...entry,projectId:'legacy'}]]])
        await S.put('memory',{id,value});
    }''')
    assert 'deaktiviert' in send('Korrektur: Ich mag schwarzen Tee.',approval=True)
    assert ev('''async()=>{const rows=await testApp.Storage.all('memory');
      return !JSON.stringify(testApp.Memory233.collect(rows,'legacy')).includes('grünen Tee') &&
        rows.find(x=>x.id==='development74:ledger').value.rules[0].revoked;
    }''')
    send('Wirklich?', 'Ja.')
    assert 'grünen Tee' not in str(packet()) and 'schwarzen Tee' in str(packet())
    assert '2' in send('Zähle die Wörter: Blauer Himmel')
    ev("""async()=>testApp.Storage.put('memory',{id:'core210:experiences',value:[{text:'Lieber helle Rhythmen',id:'exp1',projectId:'legacy'}]})""")
    send('Welche Erfahrungen haben dich in deiner Entwicklung geprägt?', 'Ich habe zuletzt zwei Wörter gezählt.')
    data=packet()['selfKnowledge']
    assert 'gezählt' in str(data['observations']) and 'Rhythmen' in str(data['experience']),data
    assert 'Morgendämmerung' not in str(data['revisions'])
    assert 'V4' in send('Zeige dein Selbstbild.')
    assert 'Textmodell' in send('Was kannst du alles?')
    print('Rollen, Scherz, belegte Reflexion und Fähigkeiten OK')
    first_model=posts[-1]['model']
    assert not errors,errors
    ev("async()=>{const r=await testApp.Storage.get('memory','chat');r.value.turns=[];await testApp.Storage.put('memory',r)}")
    # Seed legacy records before restart. No appearance preset exists yet.
    ev('''async()=>{const S=testApp.Storage;
       await S.put('memory',{id:'device:settings',value:{alpha:.55,font:'Normal'}});
       const c=document.createElement('canvas');c.width=63;c.height=91;
       const data=await new Promise(r=>c.toBlob(r));
       await S.put('assets',{id:'background',data});
       await S.put('assets',{id:'portrait',data});
       await S.put('memory',{id:'media-observations:202:legacy',value:[{project:'legacy',id:'obs1',observation:'Dunkle Augen'}]});
       await S.put('assets',{id:'project:media:test',projectId:'legacy',kind:'document',name:'Skizze',data:{text:'Ein virtueller Mantel'}})
    }''')
    browser.close()
    boot(pw,path)
    wait_for("document.querySelector('#stage').classList.contains('hasBackdrop')")
    assert ev("getComputedStyle(document.documentElement).getPropertyValue('--alpha')")=='0.55'
    ev('m=>window.switchModel=m',first_model)
    send('Wer bist du?', 'Ich bin Fidorla, eine virtuelle Assistentin.')
    assert first_model!=posts[-1]['model']
    assert 'Tiefblau' in str(packet()['selfKnowledge']) and 'Morgendämmerung' not in str(packet())
    assert 'versions' not in str(packet())
    print('Neuer Chromium-Prozess, leeres Gespräch, Modellwechsel OK',first_model,posts[-1]['model'])
    loc('#menu').click()
    loc('#profileOpen').click()
    assert 'Tiefblau' in loc('#selfProfile pre').inner_text()
    options=loc('#selfProfile select').nth(1).inner_text()
    assert 'Dunkle Augen' in options and 'Ein virtueller Mantel' in options,options
    loc('#selfProfile button').first.click()
    print('P31 OK',len(posts),'simulierte POSTs',len(posts)*17,'synthetische Tokens')
    assert not errors,errors
    # Existing fields and image migrate by reference. Real blob chosen through the file control below.
    picture=next(Path('.').glob('file_*.png'))
    def appearance():
        loc('#menu').click()
        loc('#appearanceOpen').click()
        wait_for('document.querySelector("#appearance")?.open')
    def settle():
        # The app renders on requestAnimationFrame after resize, image decode and dialog close.
        ev('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true)))))')
        page.wait_for_timeout(210)
    def dialog_button(label):
        loc('#appearance').get_by_role('button',name=label,exact=True).click()
        if label in ('Speichern','Abbrechen'):
            loc('#appearance').wait_for(state='detached',timeout=8000)
        settle()
    def adjust(name,v):
        slider=loc('#look-'+name)
        slider.focus()
        slider.press('Home')
        low=int(slider.get_attribute('min'))
        step=max(1,(int(slider.get_attribute('max'))-low)//10)
        while v-int(slider.input_value())>step+1:
            slider.press('PageUp')
        for _ in range(v-int(slider.input_value())):
            slider.press('ArrowRight')
        assert slider.input_value()==str(v)
    def css(selector,prop):
        return loc(selector).evaluate('(el,p)=>getComputedStyle(el).getPropertyValue(p)',prop)
    def stage():
        return (css('#stage','background-size'),css('#stage','background-position'))
    def resize(w,h):
        page.set_viewport_size(dict(width=w,height=h))
        wait_for("h=>document.documentElement.style.getPropertyValue('--vh-safe')===h+'px'",arg=h)
        settle()
        for sel in ['header','#chatViewControls','#composer','#messages']:
            box=loc(sel).bounding_box()
            assert box and min(box['x'],box['y'])>=-1 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(sel,box)
    def group(title):
        loc('#appearance summary').filter(has_text=title).click()
    appearance()
    loc('#lookPhoto').set_input_files(picture)
    wait_for("document.querySelector('#stage').classList.contains('hasBackdrop')")
    # 1254x1254 image on 390x844. Wait for decode + the requested animation frame.
    for fit,side,offset in [('cover',844,'-227px 0px'),('contain',390,'0px 227px'),('native',1254,'-432px -205px')]:
        loc('#lookFit').select_option(fit)
        wait_for('s=>getComputedStyle(document.querySelector("#stage")).backgroundSize===s',arg=f'{side}px {side}px')
        assert stage()[1]==offset,(fit,stage())
    loc('#look-zoom').focus()
    loc('#look-zoom').press('PageUp')
    adjust('x',15)
    adjust('y',30)
    assert loc('#lookFit').input_value()=='free'
    group('Deckkraft')
    adjust('blur',3)
    adjust('head',60)
    adjust('input',74)
    adjust('alpha',65)
    adjust('other',68)
    group('Chatgröße')
    adjust('height',42)
    adjust('width',88)
    adjust('left',5)
    adjust('top',70)
    dialog_button('Vorschau')
    dialog_button('Zurück zu den Reglern')
    dialog_button('Speichern')
    assert not loc('#appearance').count()
    portrait=stage()
    assert css('header','backdrop-filter')=='blur(3px)'
    assert css('html','--alpha')=='0.65'
    assert abs(loc('#dock').bounding_box()['width']-390*.88)<1
    print('Dateiauswahl, Bildmodi, freier Ausschnitt, Transparenz, Blur und Chatposition OK',portrait)
    for control in ['#chatMin','#chatMax','#chatMax','#chatViewControls button:last-child','#chatRestore']:
        loc(control).click();settle()
        if 'last-child' in control:
            assert not loc('#dock').is_visible() and loc('#chatRestore').is_visible()
        assert stage()==portrait
    resize(844,390)
    appearance()
    assert loc('#lookPreset').input_value()=='landscape'
    loc('#lookFit').select_option('cover')
    dialog_button('Speichern')
    landscape=stage()
    resize(1280,790)
    appearance()
    assert loc('#lookPreset').input_value()=='desktop'
    loc('#lookFit').select_option('contain')
    dialog_button('Speichern')
    desktop=stage()
    assert desktop!=landscape
    resize(320,580)
    resize(390,844)
    assert stage()==portrait
    appearance()
    dialog_button('Format zurücksetzen')
    assert stage()!=portrait
    dialog_button('Abbrechen')
    assert stage()==portrait
    print('Mobile, Querformat, Desktop, Porträt, Abbruch OK')
    assert 'unverändert' in send('Stelle die Kopfzeile auf 50 % Deckkraft.',approval=False)
    assert css('html','--head-opacity')=='0.6'
    assert 'zurückgelesen' in send('Stelle die Kopfzeile auf 50 % Deckkraft.',approval=True)
    settle()
    assert css('html','--head-opacity')=='0.5'
    assert 'außerhalb' in send('Stelle die Weichzeichnung auf 99 px.')
    resize(680,330)
    # A long approval must be readable all the way through and both buttons reachable.
    q='Speichere deine Interessen: '+('Abendlicht und Wolken. '*85)
    assert 'unverändert' in send(q,approval=False)
    assert not errors,errors
    browser.close()
    boot(pw,path)
    wait_for("document.querySelector('#stage').classList.contains('hasBackdrop') && getComputedStyle(document.querySelector('#stage')).backgroundSize!=='auto'")
    settle()
    assert stage()==portrait,(stage(),portrait)
    assert css('html','--head-opacity')=='0.5' and css('html','--alpha')=='0.65'
    assert css('header','backdrop-filter')=='blur(3px)'
    resize(844,390)
    assert stage()==landscape
    resize(1280,790)
    assert stage()==desktop
    assert ev('''async()=>{const S=testApp.Storage;let a=await S.get('assets','background:previous'),b=await S.get('assets','portrait');
        return a.data instanceof Blob && a.data.size===b.data.size && (await createImageBitmap(a.data)).width===63}''')
    # Model-suggested device settings use the very same host consent boundary.
    ev('''()=>{window.deviceResult=null;testApp.Device.plan({intent:'DEVICE_SETTING',device:{key:'appearance.blur',value:7}},new AbortController().signal,'Ändere die Weichzeichnung').then(x=>window.deviceResult=x)}''')
    page.get_by_role('button',name='Bestätigen',exact=True).last.click()
    wait_for('window.deviceResult?.includes("zurückgelesen")')
    wait_for("getComputedStyle(document.querySelector('header')).backdropFilter==='blur(7px)'")
    # Emulate only the visual viewport reduction caused by a keyboard.
    ev('''()=>{Object.defineProperty(visualViewport,'height',{value:245,configurable:true});
        visualViewport.dispatchEvent(new Event('resize'));window.accepted=null;
        testApp.Modal.confirm('Langer Text '.repeat(450)).then(x=>window.accepted=x)}''')
    wait_for("document.body.classList.contains('vv-small')")
    assert loc('dialog[open]').last.bounding_box()['height']<=245
    page.get_by_role('button',name='Bestätigen',exact=True).last.click()
    wait_for('window.accepted===true')
    print('Host-Freigabe, ungültiger Wert, langer Text und Neustart OK')
    assert not errors,errors
    browser.close()
