#!/usr/bin/python3
import hashlib,json,subprocess,re
from pathlib import Path
import xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];E=R/'evidence';D=R/'report'
assert (E/'COMPLETE').exists(),'Live scenarios incomplete'
for n in ['scenario1-continuous','scenario2-selfheal','scenario3-recreated','scenario4-degraded','scenario4-recovered']:
 assert (E/(n+'.png')).exists()
 s=(E/(n+'-ui.txt')).read_text();assert ('Degraded' in s if n=='scenario4-degraded' else 'Healthy' in s)
a=json.loads((E/'scenario3-uids.json').read_text());assert a['before']!=a['after']
assert 'ok - TP8 GitOps' in (E/'scenario1-health.txt').read_text()
bbox=subprocess.check_output(['pdftotext','-bbox',str(D/'Rapport_TP8_Kubernetes.pdf'),'-'])
root=ET.fromstring(bbox);pages=root.findall('.//{*}page');violations=[]
for i,page in enumerate(pages):
 for w in page.findall('.//{*}word'):
  if float(w.attrib['xMin'])<25 or float(w.attrib['xMax'])>float(page.attrib['width'])-20 or float(w.attrib['yMin'])<10 or float(w.attrib['yMax'])>float(page.attrib['height'])-10:violations.append(i+1)
log=(D/'Rapport_TP8_Kubernetes.log').read_text()
result={'pages':len(pages),'live_scenarios_complete':True,'screenshots_present':True,'latex_overflow':bool(re.search(r'Overfull \\[hv]box',log)),'boundary_violations':violations}
(D/'verification.json').write_text(json.dumps(result,indent=2));print(result)
assert not result['latex_overflow'] and not violations
(E/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(E.iterdir()) if p.is_file() and p.name!='SHA256SUMS'))
