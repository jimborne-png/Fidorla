"""Run from repository root with Git history, Playwright and Chromium."""
import importlib.util, tempfile, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
spec=importlib.util.spec_from_file_location('browser',Path(__file__).with_name('p34-browser.py'))
h=importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
old='cc2ebd8c24f266b92809b0aec1da218a17093eba'
proof='Speichere dein Persönlichkeitsprofil: Gib die Versionsnummer aus und bestätige das Rücklesen aus IndexedDB.'
bio="""Selbstbild: Ich bin eine virtuelle Kartografin.
Verkörperung: Mein Haar ist zinnoberrot.
Charakter: Ich bin bedächtig.
Werte: Mir ist Gerechtigkeit wichtig.
Stärken: Ich kann geduldig zuhören.
Schwächen: Ungeduld beim Warten.
Interessen: Porzellankunst.
Abneigungen: Sirenenlärm.
Vorlieben: Am liebsten esse ich Safranreis.
Entwicklungsziele: Ich möchte Kalligraphie lernen.
Fiktives Leben: Ich lebte in einer Windmühle."""
long=bio.replace('Entwicklungsziele:',''.join(f'Ich zeichne Küste {i}. ' for i in range(40))+'Entwicklungsziele:')+'\n'+('Ich sammelte Landkarten. '*260)+'Schlussmarke Ålesund.'
def stored():
    return h.ev("async()=>(await T.Storage.get('memory','identity363:legacy'))?.value")
def form(text):
    h.ev('T.Identity.open()')
    ed=h.loc('#selfProfile textarea')
    ed.first.fill(text)
    ed.last.fill('Eigenes Profil')
    return ed.first.input_value()
def accept():
    h.loc('#selfProfile button').filter(has_text='Änderung prüfen').click()
    h.page.get_by_role('button',name='Bestätigen',exact=True).last.click()
    h.wait("document.querySelector('#selfProfile pre')?.textContent.includes('Kartografin')")
    h.loc('#selfProfile button').filter(has_text='Schließen').first.click()
with sync_playwright() as pw,tempfile.TemporaryDirectory() as path:
    h.pw=pw
    h.boot(path,subprocess.check_output(['git','show',old+':index.html'],text=True))
    h.submit(proof,approve=[True])
    assert 'Versionsnummer' in stored()['versions'][0]['text']
    actual=form(long)
    print('366 input',len(long),'retained',len(actual))
    assert len(actual)==6000
    accept()
    original=stored()
    assert original['versions'][1]['text']==actual.strip()
    row,c=h.submit('Was sind deine Träume?', 'Ich träume von einer Mondreise.')
    print('366 packet',str(c[0][0])[:250])
    assert 'Kalligraphie' not in str(c)
    h.browser.close()
    h.posts.clear()
    src=Path('index.html').read_text().replace('MainMenu80.mount();','window.testRouter=Router;MainMenu80.mount();')
    h.boot(path,src)
    row,c=h.submit(proof)
    assert not c and original==stored() and 'nichts gespeichert' in row['t'],row['t']
    h.ev('T.Identity.open()')
    h.loc('#selfProfile button').filter(has_text='automatisch neu').click()
    h.page.get_by_role('button',name='Bestätigen',exact=True).last.click()
    h.wait("document.querySelector('#selfProfile strong')?.textContent.includes('V3')")
    h.loc('#selfProfile button').filter(has_text='Schließen').first.click()
    assert stored()['versions'][:2]==original['versions']
    print('Legacy V2 reindexed, history intact')
    assert form(long)==long
    accept()
    h.wait("document.querySelector('#selfProfile')===null")
    saved=stored()
    assert saved['versions'][3]['text']==long
    assert len(saved['versions'][3]['digest'])==64
    row,c=h.submit('Zeige dein Selbstbild.')
    assert 'Ålesund' in row['t'] and 'Versionsnummer' not in row['t']
    for k in ['Selbstbild','Verkörperung','Charakter','Interessen','Vorlieben','Abneigungen','Werte','Entwicklungsziele','Stärken','Schwächen','Fiktives Leben']:
        assert k+' ·' in row['t'],k
    print('11 facets, one approval, full readback, zero POSTs')
    row,c=h.submit('Was sind deine Träume?', 'Ich träume von Kalligraphie in einer Windmühle.')
    assert all(v in str(c) for v in ['Kalligraphie','Windmühle']) and 'Ålesund' not in str(c)
    model=c[0][2]
    h.ev('m=>window.switchModel=m',model)
    row,c=h.submit('Wie ist dein Charakter?', 'Ich bin bedächtig.')
    assert model!=c[0][2] and all(x in str(c) for x in ['bedächtig','Gerechtigkeit','zuhören','Ungeduld']),str(c)[:650]
    h.ev("T.rows.push({role:'user',project:'legacy',kind:'selfTalk',t:'Welche Farbe?'},{role:'assistant',project:'legacy',kind:'selfTalk',t:'Ich habe mintgrünes Haar.'})")
    row,c=h.submit('Wie siehst du aus?', 'Ich habe mintgrünes Haar.')
    assert 'zinnoberrot' in row['t'] and 'mintgrün' not in str(c) and len(c)==1,row['t']
    row,c=h.submit('Kontextdiagnose')
    assert 'V4' in row['t'] and 'Abweichung' in row['t'] and not c,row['t'][:420]
    row,c=h.submit('Was ist Neural282?')
    assert not c and 'Softmax' in row['t']
    print('Cross-facet context, model change, false description, Neural282 and diagnostics OK')
    h.browser.close()
    h.boot(path,src)
    row,c=h.submit('Was isst du am liebsten?','Safranreis!')
    assert 'Safranreis' in str(c) and 'Safranreis' in row['t']
    row,c=h.submit('Speichere dein Persönlichkeitsprofil:\n'+long.replace('Safranreis','Buchweizen'),approve=[True])
    assert not c and 'V5 gespeichert' in row['t'],row['t']
    h.submit('Stelle dein Selbstprofil V4 wieder her.',approve=[True])
    row,c=h.submit('Was isst du am liebsten?','Safranreis!')
    assert 'Buchweizen' not in str(c) and 'Safranreis' in str(c)
    row,c=h.submit('Entwirf deine Interessen neu.','Ich entscheide mich für Glaskunst, weil Licht mich fasziniert.')
    assert row['cognition']['profileProposal']
    h.submit('Speichere das.',approve=[True])
    row,c=h.submit('Was ist dein Hobby?','Glaskunst!')
    assert 'Glaskunst' in str(c) and 'Porzellankunst' not in str(c)
    print('Restart, chat import, restore and approved development OK')
    h.submit('Mein Plan ist ein Ausflug zum Nordkap.','Das Nordkap klingt spannend!')
    row,c=h.submit('Schreibe daraus ein Gedicht.', 'Nordkap im Wind, Sterne im Licht.')
    assert 'Nordkap' in str(c[0][0]['history']),str(c)[:350]
    print('Dialogue to creative history',len(c[0][0]['history']))
    h.submit('Kontextdiagnose')
    start=len(h.posts)
    h.loc('#prompt').fill('Prüfe 17 plus 12 rechnerisch und programmatisch durch tatsächliche Werkzeugausführung.')
    h.queue[:]=['{"answer":"29","expected":29}','{"intent":"UNSUPPORTED_ACTION"}','{"intent":"CHAT","answer":"Welche Methode?"}']
    h.loc('#send').click()
    h.wait('!T.busy')
    logs=h.ev("async()=>(await T.Storage.get('memory','core210:routerLog')).value")
    print('Plan',len(h.posts)-start,str(logs[-1].get('rejections')),h.loc('#messages').inner_text()[-190:])
    assert not h.queue and len(h.posts)-start==3 and h.posts[-2][2]!=h.posts[-1][2]
    assert 'Keine bestätigte Werkzeugrückgabe' in h.loc('#messages').inner_text()[-360:]
    assert 'PLAN_UNKNOWN_INTENT' in str(logs[-1].get('rejections'))
    row,c=h.submit('Wie geht es dir?', 'Sehr gut, danke!')
    assert len(c)==1 and 'Sehr gut' in row['t']
    assert not h.errors,h.errors
    status=h.ev('testRouter.connectionReport()')
    print(next(x for x in status.splitlines() if x.startswith('groq:'))[:170])
    assert '0 im aktuellen Katalog' not in next(x for x in status.splitlines() if x.startswith('groq:'))
    h.submit('', 'Goldene Fläche.',blob=h.green,approve=[True])
    row,c=h.submit('Schreibe daraus ein Gedicht.', 'Gold im Morgenschein.',approve=[True])
    assert len(c)==1 and 'Goldene Fläche' in str(c[0][0]['mediaEvidence']) and not c[0][1]
    row,c=h.submit('Was weißt du über dein Selbstbild?', 'Dein Profil wurde dauerhaft gespeichert.')
    assert 'dauerhaft gespeichert' not in row['t']
    assert not h.errors,h.errors
    print('P36 OK')
    h.browser.close()
    # Unlabelled prose, several applicable categories, exclusions, failed approval.
    with tempfile.TemporaryDirectory() as extra:
        h.boot(extra,src)
        prose=('Ich bin eine virtuelle Lotsin. Ich liebe Holzschnitte und interessiere mich für Optik. '
               'Ich lebte am Polarkreis. Mir ist Verlässlichkeit wichtig. Meine Schwester mag Cello. '
               'Wenn ich wählen könnte, hätte ich Flügel. Ich möchte Isländisch lernen.')
        row,c=h.submit('Speichere dein Selbstbild: '+prose,approve=[False])
        assert not stored() and not c
        row,c=h.submit('Speichere dein Selbstbild: '+prose,approve=[True])
        assert not c and stored()['versions'][0]['text']==prose
        row,c=h.submit('Zeige dein Selbstbild.')
        assert 'Cello' not in row['t'] and 'Flügel' not in row['t'] and row['t'].count('Holzschnitte')==2,row['t']
        assert all(k in row['t'] for k in ['Fiktives Leben','Interessen','Vorlieben','Werte','Entwicklungsziele'])
        row,c=h.submit('Was hast du in deinem Leben gelernt?', 'Am Polarkreis habe ich viel beobachtet.')
        assert len(c)==1 and 'Erfahrungsübertragung' not in row['t']
        assert not h.errors
        print('Unlabelled holdout, overlapping facets, third party, hypothetical and refusal OK')
        h.browser.close()
