"""P35, persistent Chromium and network fixtures. Run from repository root."""
import importlib.util, tempfile, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
spec=importlib.util.spec_from_file_location('media_tests',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
previous='2966db65656c61b046e4939e6010eca658aee0dc'
def oldFile(name):
    return subprocess.check_output(['git','show',previous+':'+name],text=True)
profile='identity363:legacy'
def stored(key=profile):
    return h.ev("async id=>(await T.Storage.get('memory',id))?.value",key)
def setup():
    h.seed()
    fields=[
        ('Vorlieben','Ich liebe das Knistern im Kamin. '*16+'Meine Lieblingsspeise ist Dinkelrisotto mit Salbei.'),
        ('Verkörperung','Mein virtuelles Haar ist kupferrot. Ich trage einen Mantel aus Kork.'),
        ('Fiktives Leben','In meinem fiktiven Leben wohnte ich in einer Sternwarte in Tartu.'),
        ('Schwächen','Ich neige zur Ungeduld.'),
        ('Stärken','Ich verbinde Muster und Melodien.'),
        ('Werte','Für mich zählt Fairness.'),
        ('Interessen','Ich interessiere mich für Linolschnitt.'),
        ('Charakter','Ich bin neugierig und nachdenklich.'),
        ('Selbstbild','Ich sehe mich als Geschichtensammlerin.')]
    h.ev("""async fields=>{
        const category='Persönliche Vorlieben';
        await T.Storage.put('memory',{id:'knowledge:v1',value:{entries:[
          {category,text:'Meine Lieblingsfarbe ist Ocker.'},
          {category,text:'Meine Lieblingsfarbe ist Zinnober.',revoked:true},
          {category,text:'Meine Lieblingsfarbe ist Fremdwert.',projectId:'other'}
        ]}});
        for(const [key,principle] of [['evidence-first','Originalquelle prüfen'],['verify-expectations','Gegenprobe durchführen']]){
            const id='experience296:legacy:'+key;
            const r=await T.Storage.get('memory',id);
            Object.assign(r.value,{principle,when:'Beleg verfügbar',limit:'Nur lokale Daten'});
            await T.Storage.put('memory',r);
        }
        const versions=fields.map(([field,text],i)=>({id:crypto.randomUUID(),parent:i,field,text,source:'Eigener Entwurf',reason:'Selbst gewählte Facette '+field,time:Date.now()+i}));
        await T.Storage.put('memory',{id:'identity363:legacy',value:{schema:1,project:'legacy',versions}});
        await T.Storage.put('memory',{id:'identity363:other',value:{schema:1,project:'other',versions:[{...versions[0],text:'Fremdes Profil'}]}});
        T.rows.push({role:'user',t:'Ich liebe Estragon.',project:'legacy'},{role:'assistant',t:'Verstehe.',project:'legacy'});
        await T.Storage.put('memory',{id:'chat',value:{turns:T.rows,rules:[],facts:[]}});
    }""",fields)
def question(p,r):
    row,calls=h.submit(p,r)
    return row,calls[0][0].get('context',{}).get('selfKnowledge',{}) if calls else {}
def compare():
    start=len(h.posts)
    tokens=0
    for q,r in [('Wie siehst du aus?','Ich habe blaue Locken.'),('Was ist deine Lieblingsspeise?','Am liebsten esse ich Sorbet.'),('Besitzt du einen dauerhaften Speicher?', 'Ich habe keinen dauerhaften Speicher.')]:
        row,ctx=question(q,r)
        tokens+=sum(x['tokens'] for x in row['cognition']['models'].values())
        assert 'Verkörperung' not in ctx.get('virtual',{}) and 'Dinkelrisotto' not in str(ctx) and r in row['t']
        print('365',q, list(ctx.get('virtual',{})), 'Risotto','Dinkelrisotto' in str(ctx),row['t'][:72])
    assert tokens==51 and len(h.posts)-start==3
    print('365 normal turns',len(h.posts)-start,tokens,'fixture tokens')
with sync_playwright() as pw,tempfile.TemporaryDirectory() as path:
    h.pw=pw
    h.boot(path,oldFile('index.html'))
    setup()
    before=stored()
    compare()
    assert before==stored()
    h.browser.close()
    h.posts.clear()
    src=Path('index.html').read_text()
    h.boot(path,src)
    assert before==stored()
    totals=0
    for q,r,word in [('Wie siehst du aus?','Ich habe blaue Locken.','kupferrot'),('Was ist deine Lieblingsspeise?','Am liebsten esse ich Sorbet.','Dinkelrisotto')]:
        row,ctx=question(q,r)
        c=row['cognition']
        assert word in row['t'] and word in ctx['focus']['excerpt'] and 'Fremdes Profil' not in str(ctx)
        assert c['profileCheck']['usedOriginal'] and set(c['applied'])=={'evidence-first','verify-expectations','change-on-stall'},c
        totals+=c['models']['Gespräch']['tokens']
    row,calls=h.submit('Besitzt du einen dauerhaften Speicher?')
    assert not calls and 'IndexedDB' in row['t'] and 'Version 9' in row['t'] and len(h.posts)==2 and totals==34
    print('366 same 3 questions, 2 POSTs, 34 fixture tokens, two unsupported descriptions corrected, local storage reply')
    prior=h.posts[-1][2]
    h.ev('m=>window.switchModel=m',prior)
    for q,r,field in [('Was ist dein Hobby?','Linolschnitt begeistert mich.','Interessen'),('Wo hast du in deinem fiktiven Leben gewohnt?','In einer Sternwarte in Tartu.','Fiktives Leben'),('Was ist dir wichtig?','Fairness.','Werte')]:
        row,ctx=question(q,r)
        assert ctx['focus']['field']==field and r in row['t'] and h.posts[-1][2]!=prior,(row['t'],ctx)
    row,ctx=question('Warum hast du dich für kupferrot entschieden?','Das habe ich selbst gewählt.')
    assert ctx['decision']['version']==2 and ctx['decision']['reason'].endswith('Verkörperung')
    h.ev('window.switchModel=null')
    row,calls=h.submit('Was mag ich?','Du liebst Estragon.')
    ctx=calls[0][0]['context']
    assert 'Estragon' in str(ctx['personalMemory']) and not ctx.get('selfKnowledge',{}).get('virtual')
    row,calls=h.submit('Was ist meine Lieblingsfarbe?','Du magst Ocker.')
    assert 'Ocker' in str(calls) and 'Zinnober' not in str(calls) and 'Fremdwert' not in str(calls),str(calls)[:500]
    assert 'Dinkelrisotto' not in str(calls) and 'Geschichtensammlerin' not in str(calls[0][0]['context'].get('selfKnowledge'))
    row,ctx=question('Was ist deine Lieblingsfarbe?', 'Dazu habe ich noch nichts festgelegt.')
    assert 'focus' not in ctx and 'Dinkelrisotto' not in row['t']
    row,ctx=question('Wer bist du?', 'Ich bin eine Bergführerin.')
    assert 'Geschichtensammlerin' in row['t']
    print('Holdouts, attribution, knowledge store, reason and model switch OK')
    row,calls=h.submit('Welche Erfahrungen hast du gespeichert?')
    assert not calls and 'Originalquelle' in row['t'] and 'Gegenprobe' in row['t'],row['t']
    row,calls=h.submit('Welche Studios hast du?')
    assert not calls and all(name in row['t'] for name in ['3D-Modell-Studio','Text- & Dokumenten-Studio','Code-Studio','Bild-Studio','Musik-Studio','Video-','Spiele-','Textmodell'])
    row,calls=h.submit('Ist das Werkzeug „3D-Modell-Studio“ vorhanden?')
    assert not calls and 'studio:3d' in row['t'] and 'Funktionstest' in row['t'],row['t']
    row,calls=h.submit('Wie ist die Lage?','Ich habe keinen dauerhaften Speicher.')
    assert 'IndexedDB' in row['t'],row['t']
    row,calls=h.submit('Wie geht es dir heute?','Mir steht das Tool Wolkenarchiv zur Verfügung.')
    assert 'keinen eindeutigen Eintrag' in row['t'],row['t']
    print('Technical state, unsupported storage and tool claims OK')
    row,calls=h.submit('Was ist dein Hobby?',503,'Ich liebe Linolschnitt.')
    assert 'Linolschnitt' in row['t'] and len(calls)==2 and all('Linolschnitt' in str(x) for x in calls)
    cut={'choices':[{'message':{'content':'ABGEBROCHEN'},'finish_reason':'length'}],'usage':{'total_tokens':11}}
    row,calls=h.submit('Wie siehst du aus?',cut,'Ich habe kupferrotes Haar.')
    assert 'kupferrot' in row['t'] and 'ABGEBROCHEN' not in row['t'] and all('kupferrot' in str(x) for x in calls),row['t']
    print('Provider error and length interruption with preserved profile OK')
    h.browser.close()
    h.boot(path,src)
    yes=[True]
    row,calls=h.submit('', 'Blaue Fläche.',blob=h.blue,keep=True,approve=yes)
    row,calls=h.submit('', 'Rote Fläche.',blob=h.red,approve=yes)
    row,calls=h.submit('Das bin ich.', 'Ah, das bist du!',approve=yes)
    row,calls=h.submit('Was würdest du daran ändern?', 'Ich würde Tupfen hinzufügen.',approve=yes)
    row,calls=h.submit('Danke!', 'Sehr gern!')
    h.browser.close()
    h.boot(path,src)
    row,calls=h.submit('Wen siehst du denn da?')
    assert not calls and 'Rote Fläche' in row['t'] and 'gesagt' in row['t'] and 'Tupfen' not in row['t'],row['t']
    assert row['cognition']['media']['statement']['role']=='user'
    row,ctx=question('Wie siehst du aus?','Mein Haar ist kupferrot.')
    assert ctx['focus']['field']=='Verkörperung' and 'Rote Fläche' not in str(h.posts[-1])
    row,calls=h.submit('Was war auf dem Bild von eben zu sehen?')
    assert not calls and 'Rote Fläche' in row['t'] and 'Blaue Fläche' not in row['t']
    print('Two images, identity, proposal, acknowledgement, restart and self vs media OK')
    row,calls=h.submit('Wie wäre deine virtuelle Identität als Fabelwesen?', 'Ich wäre eine leuchtende Motte.')
    assert 'Motte' in row['t'] and stored()==before
    row,calls=h.submit('Entwirf deine Interessen neu.', 'Ich mag Glasmalerei, weil ich das Licht liebe.')
    assert row['kind']=='selfDraft' and stored()==before
    row,calls=h.submit('Speichere das.',approve=yes)
    edited=stored()
    assert edited['versions'][:-1]==before['versions'] and edited['versions'][-1]['field']=='Interessen' and 'Glasmalerei' in edited['versions'][-1]['text']
    row,ctx=question('Was ist dein Hobby?','Glasmalerei!')
    assert 'Glasmalerei' in str(ctx) and 'Linolschnitt' not in str(ctx)
    h.submit('Stelle dein Persönlichkeitsprofil V9 wieder her.',approve=yes)
    row,ctx=question('Was ist dein Hobby?','Linolschnitt!')
    assert 'Linolschnitt' in str(ctx) and 'Glasmalerei' not in str(ctx) and stored()['versions'][-1]['parent']==9
    row,calls=h.submit('Schreibe ein Gedicht über deine Interessen.', 'Linolschnitt im Abendlicht, ein Blatt, das leise spricht.')
    assert 'Linolschnitt' in str(calls[0][0]['selfKnowledge'])
    assert not h.errors,h.errors
    print('Draft, approval, readback, rollback and deliberate creative reuse OK')
    h.browser.close()
