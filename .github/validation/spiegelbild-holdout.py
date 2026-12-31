"""Fresh fixtures after freezing the dialogue changes. Run from repository root."""
import importlib.util,tempfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('sb',Path('.github/validation/spiegelbild395.py'))
lab=importlib.util.module_from_spec(spec);spec.loader.exec_module(lab)
h=lab.h
cases=[
 (['Neues Thema. Die Salzwiesen liegen im Nebel.','Ich bin die Deichläuferin mit der grünen Schürze.',
   'Der Kormoran hat den Ring.','Ich warte hinter den Reusen.',
   'Erst beim dritten Horn gehen wir los.','Ich halte die Laterne hoch.'],
  ['Salzwiesen','Deichläuferin','Kormoran','Reusen','dritten Horn','Laterne'],
  'Knüpfe an C4 und C8 an.'),
 (['Neues Thema. Das Atelier ist im Wasserturm.','Als Glasbläserin drehe ich die Spindel.',
   'Die Kugel wird bernsteinfarben.','Ich streue den Sand aus.',
   'Die Kundin kommt erst nach Sonnenaufgang.','Ich löse den Faden.'],
  ['Wasserturm','Glasbläserin','Kugel','Sand','Sonnenaufgang','Faden'],
  'Knüpfe an die gerade gelesene Stelle an.'),
 (['Neues Thema. Auf dem Dach des Lichtspielhauses wartet Ivo.','Ich bin die Platzanweiserin im gelben Frack.',
   'Der Schlüssel ist unter dem Sitzpolster.','Ich hole den Schlüssel hervor.',
   'Wir öffnen die Tür erst nach dem Abspann.','Ich lege die Eintrittskarte auf die Stufen.'],
  ['Lichtspielhaus','Platzanweiserin','Sitzpolster','hervor','Abspann','Eintrittskarte'],
  'Bitte erzähl ab C8 weiter.')]
def run(idx,path):
 story,keys,q=cases[idx]
 h.boot(path,lab.app)
 try:
  h.ev("""async story=>{
   const texts=['Wir waren am alten Pier.','Hier ist noch der falsche Ring aus dem Atelier.',...story,
    'Neues Thema. Wir üben Ringwerfen.','Ich sortiere die Eisenringe.'];
   const rows=texts.map((text,i)=>({text,role:i%2?'assistant':'user'}));
   T.rows.splice(0,T.rows.length,...rows);
   await T.Storage.put('memory',{id:'chat',value:{turns:rows}});
  }""",story)
  lab.submit('Routerprotokoll',offline=True)
  exclude=['Pier','falsche Ring','Eisenringe','Ringwerfen','Routerprotokoll ·']
  if idx==1:
   r=lab.submit('C3 bis C8',offline=True)
   receipt=r['cognition']['executions'][0]
   assert receipt['page']['ids']==list(range(3,9))
   print('chat_read',receipt['id'],receipt['state'],receipt['page']['ids'],flush=True)
  r=lab.submit(q,keys,exclude)
  print('Link',r['cognition'].get('dialogueSource'),flush=True)
  lab.submit('Ich öffne den Rucksack.',keys,exclude)
  lab.submit('Verbindungsstatus',offline=True)
  lab.submit('Was hörst du?',keys+['Rucksack'],exclude)
  lab.submit('Wir halten eine Weile inne.',keys+['Rucksack'],exclude)
  lab.submit('Und dann?',keys+['Rucksack','Weile'],exclude)
 finally:h.browser.close()
with h.sync_playwright() as h.pw:
 import sys
 for i in (list(map(int,sys.argv[1:])) or range(len(cases))):
  with tempfile.TemporaryDirectory() as profile:run(i,profile)
 assert not h.errors,h.errors
