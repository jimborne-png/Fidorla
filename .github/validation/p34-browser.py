"""Run from the repository root with Python Playwright, Chromium and Node.
Real UI + persistent IndexedDB, generated PNG inputs, intercepted providers only.
"""
import base64, hashlib, json, shutil, struct, subprocess, tempfile, zlib
from pathlib import Path
from playwright.sync_api import sync_playwright

base='http://localhost:3934/'
posts=[]
queue=[]
errors=[]
old='f010eb7caef664b8158b9ceec709f8803a92b99b'
def png(col):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',16,16,8,2,0,0,0))+
            chunk(b'IDAT',zlib.compress((b'\0'+bytes(col)*16)*16))+chunk(b'IEND',b''))
blue=png((0,0,255))
red=png((255,0,0))
green=png((0,255,0))
def boot(path,src):
    global browser,page,ev,loc
    for a,b in [
        ("key:p=>keys?.[p]","key:p=>p==='groq'||window.audioTest&&p==='gemini'?'fixture':keys?.[p]"),
        ('return {editTarget,creativeSelectTool','window.T={Storage,bus:FidorlaAssetBus,Media202,Identity,Dialogue71,CognitiveEngine,get rows(){return memory.turns},get pending(){return mediaFile?.file.name},get busy(){return sending210||busy}};return {editTarget,creativeSelectTool'),
        ('if(opts.qualityAttempt&&!opts.fixedModel303)',"if(window.switchModel)sequence=sequence.filter(x=>x.m!==window.switchModel);if(opts.qualityAttempt&&!opts.fixedModel303)"),
        ('then(()=>Everyday.init())','then(()=>Everyday.init()).then(()=>window.ready=true)')]:
        assert src.count(a)==1,a
        src=src.replace(a,b)
    def route(r):
        req=r.request
        if req.url==base:return r.fulfill(content_type='text/html; charset=utf-8',body=src)
        if req.url.startswith('https://generativelanguage.googleapis.com/'):
            headers={'Access-Control-Allow-Origin':'*'}
            if req.method=='GET':
                return r.fulfill(headers=headers,json={'models':[{'name':'models/gemini-2.5-flash','supportedGenerationMethods':['generateContent']}]})
            parts=req.post_data_json['contents'][0]['parts']
            data=parts[1]['inlineData']
            posts.append((json.loads(parts[0]['text']),hashlib.sha256(base64.b64decode(data['data'])).hexdigest(),data['mimeType']))
            return r.fulfill(headers=headers,json={'candidates':[{'content':{'parts':[{'text':queue.pop(0)}]},'finishReason':'STOP'}],'usageMetadata':{'totalTokenCount':21}})
        if not req.url.startswith('https://api.groq.com/'):return r.abort()
        cors={'Access-Control-Allow-Origin':'*'}
        if req.method=='GET':
            return r.fulfill(headers=cors,json={'data':[{'id':'llama-3.1-8b-instant'},{'id':'llama-3.3-70b-versatile'},{'id':'meta-llama/llama-4-scout-17b-16e-instruct'}]})
        assert req.method=='POST'
        data=req.post_data_json
        x=data['messages'][-1]['content']
        image=isinstance(x,list)
        raw=x[0]['text'] if image else x
        packet=json.loads(raw)
        digest=hashlib.sha256(base64.b64decode(x[1]['image_url']['url'].split(',')[1])).hexdigest() if image else None
        posts.append((packet,digest,data['model']))
        answer=queue.pop(0) if queue else 'UNEXPECTED'
        if isinstance(answer,int):
            return r.fulfill(headers=cors,status=answer,json={'error':{'message':'fixture unavailable'}})
        if isinstance(answer,dict):
            return r.fulfill(headers=cors,json=answer)
        if not image and 'intent und answer' in data['messages'][0]['content']:answer=json.dumps(dict(intent='CHAT',answer=answer))
        return r.fulfill(headers=cors,json={'choices':[{'message':{'content':answer},'finish_reason':'stop'}],'usage':{'total_tokens':17}})
    browser=pw.chromium.launch_persistent_context(path,executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    page=browser.pages[0];ev=page.evaluate;loc=page.locator
    page.set_default_timeout(12000)
    page.route('**/*',route);page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(base); wait('window.ready')
def wait(expr):
    for _ in range(220):
        if ev(expr):return
        page.wait_for_timeout(65)
    raise AssertionError((expr,errors,loc('body').inner_text()[-440:]))
def submit(t,*replies,blob=None,keep=False,approve=()):
    if blob:
        loc('#attachment').set_input_files(dict(name='aufnahme.png',mimeType='image/png',buffer=blob))
        wait("T.pending==='aufnahme.png'")
        if keep:loc('#retainMedia').check()
    before=len(posts)
    n=ev('T.rows.length')
    queue[:]=replies
    loc('#prompt').fill(t)
    loc('#send').click()
    for ok in approve:
        try:page.get_by_role('button',name='Ja' if ok else 'Nein',exact=True).last.click(timeout=12000)
        except Exception:
            print('Approval missing',t,errors,ev('[T.pending,T.busy,window.FidorlaRecovery281.list().slice(-1)]'),ev('T.rows.at(-1)?.t'),loc('body').inner_text()[-440:])
            raise
    wait(f'T.rows.length>{n}&&!T.busy')
    row=ev('T.rows.at(-1)')
    assert not queue and row['role']=='assistant' and 'UNEXPECTED' not in row['t'],(t,row['t'][:200],queue)
    return row,posts[before:]
def observations():
    return ev("async()=>(await T.Storage.get('memory','media-observations:202:legacy'))?.value||[]")
def seed():
    ev("""async()=>{await T.Storage.put('assets',{id:'songStudio',data:{song:{title:'FREMDE MUSIK',bpm:142}}});
      for(const key of ['evidence-first','verify-expectations','preserve-and-measure','change-on-stall']){
       const id='experience296:legacy:'+key;
       await T.Storage.put('memory',{id,value:{id,key,project:'legacy',status:'abgeleitet, Transfer offen'}})
      }
    }""")
def historical():
    seed()
    row,a=submit('', 'Blaue Fläche.', 'Blaue Fläche.',blob=blue,approve=[True,True])
    row,b=submit('', 'Rote Fläche.', 'Blaue Fläche.',blob=red,approve=[True,True])
    print('364',len(posts),'POSTs, captions',a[0][0],b[0][0],'raw result',row['t'][:90])
    assert len(a)==len(b)==2 and a[0][1]!=b[0][1]
    assert a[0][0]==b[0][0] and 'Blaue Fläche' in str(b[1]) and 'FREMDE MUSIK' in str(b[1])
    assert 'Blaue Fläche' in row['t'] and 'mediaId' not in observations()[-1]
    row,c=submit('So?', 'Grüne Fläche.', 'Grüne Fläche.',blob=green,approve=[True,True])
    assert 'So?' in str(c[0][0]) and 'Rote Fläche' not in str(c[0])
    row,d=submit('Das bin übrigens ich auf dem Foto.', 'Wir planen jetzt ein Softwareprojekt.')
    print('364 disclosure',row['t'][:95],str(d)[:180])
    assert 'Softwareprojekt' in row['t']
    assert not errors,errors

def run():
    ref=subprocess.run(['git','show',old+':index.html'],text=True,capture_output=True)
    if ref.returncode==0:
        with tempfile.TemporaryDirectory() as path:
            boot(path,ref.stdout);historical();browser.close()
    with tempfile.TemporaryDirectory() as final:
        posts.clear()
        source=Path('index.html').read_text()
        boot(final,source)
        seed()
        yes=[True]
        row,a=submit('', 'Blaue Fläche.',blob=blue,keep=True,approve=yes)
        assert len(a)==1 and 'Blaue Fläche' in row['t'],row
        first=observations()[0]
        assert first['mediaId']==hashlib.sha256(blue).hexdigest() and first['payloadHash']==a[0][1]
        assert first['messageId']==ev('T.rows.at(-2).messageId') and row['requestId']==a[0][0]['requestId']
        assert row['cognition']['models']['Medienanalyse']['tokens']==17
        row,b=submit('', 'Rote Fläche.',blob=red,approve=yes)
        assert len(b)==1 and a[0][1]!=b[0][1] and 'Rote Fläche.' in row['t']
        print('365 two bare uploads',len(posts),'POSTs, two distinct verified files')
        row,c=submit('So?', 'Grüne Fläche.', 'Das Grün wirkt lebendig.',blob=green,keep=True,approve=yes*2)
        assert len(c)==2 and 'Grün' in row['t'],(row,c)
        assert all(w not in str(c) for w in ['FREMDE MUSIK','Rote Fläche','Blaue Fläche.'])
        third=observations()[-1]
        assert third['id']==c[1][0]['context']['mediaEvidence']['id'] and third['version']==3
        assert set(row['cognition']['applied'])=={'evidence-first','verify-expectations','preserve-and-measure'}
        print('365 minimal caption and local evidence checks OK')
        row,d=submit('Was würdest du daran ändern?', 'Ich würde silberne Streifen ergänzen.',approve=yes)
        assert 'Streifen' in row['t'] and row['cognition']['media']['hypothetical']
        row,e=submit('Das bin übrigens ich auf dem Foto.', 'Wir planen jetzt ein Softwareprojekt.','Ach, das bist du! Danke, dass du es mir sagst.',approve=yes)
        assert 'das bist du' in row['t'] and len(e)==2,(row,e)
        assert e[-1][0]['context']['statement']['role']=='user' and row['cognition']['recovered']
        assert 'change-on-stall' in row['cognition']['applied']
        row,probe=submit('Wie findest du das?', 'Jetzt sind silberne Streifen sichtbar.', 'Dein Bild wirkt ruhig.',approve=yes)
        assert len(probe)==2 and 'Streifen' not in row['t'] and 'Streifen' not in str(probe),(row,probe)
        row,f=submit('Was ist auf dem Foto tatsächlich zu sehen?')
        assert not f and 'Grüne Fläche' in row['t'] and 'Streifen' not in row['t']
        assert row['cognition']['media']['statement']['role']=='user'
        row,n=submit('Das bin doch nicht ich.')
        assert not n and row['cognition']['media']['identityWithdrawn']
        row,n=submit('Welche Farbe hat er?')
        assert not n and 'Grüne Fläche' in row['t'] and 'statement' not in row['cognition']['media']
        print('365 proposal, disclosure, verified recovery, withdrawal and factual reuse OK')
        row,g=submit('Auf dem ersten Bild ist mein Bruder.', 'Was für eine schöne Überraschung mit deinem Bruder!',approve=yes)
        assert g[0][0]['context']['statement']['role']=='third' and 'Grüne Fläche' not in str(g)
        row,h=submit('Das bist du als Avatar.', 'Das ist also meine virtuelle Darstellung!',approve=yes)
        assert h[0][0]['context']['statement']['role']=='virtual'
        row,i=submit('Analysiere das zweite Bild erneut.')
        assert not i and 'Originaldatei' in row['t'] and 'Rote Fläche' in row['t']
        print('365 scoped roles, no analysis without a file OK')
        browser.close()
        boot(final,source)
        row,j=submit('Analysiere das erste Foto erneut.', 'Blaue Fläche.',approve=yes)
        assert len(j)==1 and j[0][1]==a[0][1] and row['cognition']['media']['version']==1
        assert observations()[-1]['previousObservation']==first['id']
        print('365 restart + recheck of correct original OK')
        ev("m=>window.switchModel=m",h[0][2])
        row,k=submit('Was hältst du von diesem Bild?', 'Ich finde diese Variante spannend.',approve=yes)
        assert k[0][2]!=h[0][2] and k[0][0]['context']['mediaEvidence']['mediaId']==first['mediaId']
        print('365 model switch maintained selected media')
        # Actual edit in the existing canvas studio. Compare decoded pixel values before and after the edit.
        loc('#attachment').set_input_files(dict(name='probe.png',mimeType='image/png',buffer=blue))
        wait("T.pending==='probe.png'")
        button=lambda name:page.get_by_role('button',name=name,exact=True).last
        button('Ins Bildstudio').click()
        button('Canvas-Bildbearbeitung öffnen').click()
        wait("document.querySelector('.p4edit canvas')?.getContext('2d').getImageData(500,500,1,1).data[2]===255")
        slider=loc('.p4edit label').filter(has_text='Helligkeit').locator('input')
        slider.press('Home')
        wait("document.querySelector('.p4edit canvas').getContext('2d').getImageData(500,500,1,1).data[2]===0")
        button('Als neue Bildversion speichern').click()
        wait("T.bus.list().then(a=>a.some(x=>x.name==='Canvas-Bearbeitung'))")
        ev("()=>new Promise(resolve=>{const d=document.querySelector('#toolDialog');d.addEventListener('close',()=>resolve(true),{once:true});d.close()})")
        loc('#projectHeader').click()
        loc('#toolBody summary').filter(has_text='📂 Bilder').click()
        loc('#toolBody .work79-entry').filter(has_text='Canvas-Bearbeitung').click()
        button('Im Chat untersuchen').click()
        wait("T.pending==='Canvas-Bearbeitung'")
        row,l=submit('',json.dumps({'observations':'Schwarze Fläche.','uncertainty':'Keine eindeutige Form.'}),approve=yes)
        edited=observations()[-1]
        assert edited['version']==4 and edited['assetId'].startswith('project:media:') and l[0][1]!=a[0][1]
        assert ev("async()=>{const r=(await T.Media202.rows('legacy')).at(-1);return await T.Media202.hash(await T.Media202.original(r))===r.mediaId}")
        assert 'Schwarze Fläche' in row['t']
        print('365 real studio edit, library and byte verification OK')
        # A previous proposal may not enter the observation store, even on a noisy vision response.
        row,_=submit('', 'Violette Fläche. Ich würde einen weißen Rahmen ergänzen.',blob=png((125,0,180)),approve=yes)
        assert 'Rahmen' not in observations()[-1]['observation']
        row,_=submit('Ist der Rahmen wirklich auf dem Bild zu sehen?')
        assert 'Violette Fläche' in row['t'] and 'Rahmen' not in row['t']
        # A corrupted local copy must never be sent as if it were the original.
        ev("""async id=>{const key='media-original:365:legacy:'+id;await T.Storage.put('assets',{id:key,projectId:'legacy',data:new Blob(['other'])})}""",first['mediaId'])
        row,l=submit('Analysiere das erste Foto erneut.')
        assert not l and 'Originaldatei' in row['t']
        print('365 speculative details isolated, wrong bytes blocked OK')
        # Old project-scoped preferences compete with an unrelated person, a retraction and several irrelevant turns.
        ev("""async()=>{
          const pair=(q,a,extra={})=>[{role:'user',t:q,project:'legacy',...extra},{role:'assistant',t:a,project:'legacy',...extra}];
          T.rows.push(...pair('Ich mag besonders Koriander.','Das merke ich mir hier.'),
            ...pair('Ich mag Safran.','Gut.',{withdrawn:true}),
            ...pair('Ich mag Senf.','Gut.',{project:'other'}),
            ...pair('Meine Freundin mag Pfeffer.','Ich mag selbst Wacholder.'),
            ...pair('Das Wetter ist kalt.','Ja.'),...pair('Na?','Na.'),...pair('Morgen!','Guten Morgen!'));
        }""")
        row,m=submit('Was mag ich besonders?', 'Du magst Koriander.')
        assert len(m)==1 and 'Koriander' in str(m) and not any(w in str(m) for w in ['Safran','Senf','Pfeffer','Wacholder','Streifen']),str(m)[:750]
        assert m[0][0]['context']['personalMemory'][0]['role']=='user'
        print('365 historical personal preference without third-party, foreign or withdrawn facts OK')
        row,_=submit('Speichere deine Vorlieben: Nachtspaziergänge am Fluss.',approve=yes)
        row,m=submit('Was magst du am liebsten?', 'Ich mag Nachtspaziergänge am Fluss.')
        assert 'Nachtspaziergänge' in str(m[0][0]['context']['selfKnowledge'])
        row,_=submit('', 'Gelbe Fläche.',blob=png((255,255,0)),approve=yes)
        row,m=submit('Das bin ich.', 'Du hast mich überrascht!',approve=yes)
        assert 'Nachtspaziergänge' in str(m[0][0]['context']['history'])
        row,m=submit('Erzähl mir einen Witz.', 'Ein Witz!')
        assert 'Gelbe Fläche' not in str(m)
        print('365 virtual preference, disclosure in context and topic exit OK')
        row,n=submit('', 'Gelbe Fläche.',blob=png((0,250,250)),approve=yes)
        assert row['cognition']['stalled'] and 'Gelbe Fläche' not in row['t']
        before=len(observations())
        row,n=submit('',approve=[False])
        assert not n and len(observations())==before
        page.get_by_role('button',name='Anhang entfernen').click()
        print('365 duplicate observation blocked and refused transmission made zero calls')
        # A different MIME family takes the Gemini inlineData path.
        ev('()=>window.audioTest=true')
        import io,wave
        buf=io.BytesIO()
        with wave.open(buf,'wb') as out:
            out.setparams((1,2,8000,0,'NONE',''))
            out.writeframes(bytes(1600))
        data=buf.getvalue()
        loc('#attachment').set_input_files(dict(name='test.wav',mimeType='audio/wav',buffer=data))
        wait("T.pending==='test.wav'")
        row,n=submit('', 'Stille in der Aufnahme.',approve=yes)
        assert len(n)==1 and n[0][1]==hashlib.sha256(data).hexdigest() and n[0][2]=='audio/wav',(row,n)
        assert row['cognition']['models']['Medienanalyse']['tokens']==21
        row,n=submit('Was ist in der Aufnahme zu hören?')
        assert not n and 'Stille' in row['t'] and 'Fläche' not in row['t']
        print('365 actual WAV payload through separate Gemini transport and local reuse OK')
        row,_=submit('Mediengedächtnis löschen',approve=yes)
        assert not observations()
        assert ev("async()=>!(await T.Storage.all('assets')).some(x=>x.id.startsWith('media-original:365:legacy:'))")
        assert ev("async()=>(await T.bus.list()).some(x=>x.name==='Canvas-Bearbeitung')")
        assert not errors,errors
        print('P34 OK including local deletion with studio assets preserved')
        browser.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        run()
