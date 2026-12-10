import json,hashlib
from pathlib import Path
from lxml import etree as E
b=Path('/tmp/yk-day/pesuqei_s26_s57');T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';X='{http://www.w3.org/XML/1998/namespace}';ns={'t':T[1:-1],'j':J[1:-1]};r=json.load(open(b/'encoding_recipe.pending.json'));p=b/'staged/project';audit={'service_calls':{},'old_amendments':[],'compiled_boundaries':{}}
for lang in ['he','en']:
 s=next(p.glob('*-'+lang+'/pesuqei_service.xml'));root=E.parse(str(s));calls=root.xpath('//j:transclude',namespaces=ns);audit['service_calls'][lang]=[n.get('target') for n in calls]
 old=next(Path('/tmp/yk-day/staged/project').glob('*-'+lang+'/morning_prayers_service.xml'));new=next(p.glob('*-'+lang+'/morning_prayers_service.xml'));oldr=E.parse(str(old)).getroot();newr=E.parse(str(new)).getroot();added=newr.xpath('//j:transclude[contains(@target,"/shacharit/pesuqei_dezimrah@")]',namespaces=ns);assert len(added)==1;par=added[0].getparent();head=par.find(T+'head');loc=par.get(X+'id');added[0].getparent().remove(added[0]);same=E.tostring(oldr)==E.tostring(newr);audit['old_amendments'].append({'lang':lang,'old_sha':hashlib.sha256(old.read_bytes()).hexdigest(),'new_sha':hashlib.sha256(new.read_bytes()).hexdigest(),'parent_id':loc,'heading':''.join(head.itertext()) if head is not None else None,'only_appended_one_service_call':same})
for file in (b/'exports').glob('*/*.xml'):
 if file.name not in ['print.xml','electronic.xml']:continue
 root=E.parse(str(file));rows=[]
 for v in ['25','26']:
  for n in root.xpath('//*[@corresp="urn:x-opensiddur:text:bible:psalms/136/'+v+'"]'):
   ancestors=list(n.iterancestors());item=next((x for x in ancestors if E.QName(x).localname=='parallelItem'),None);row=next((x for x in ancestors if E.QName(x).localname=='parallel'),None);rows.append({'verse':v,'ancestors':[E.QName(x).localname for x in ancestors[:5]],'lang':item.get(X+'lang') if item is not None else 'he','row_text':[''.join(x.itertext()) for x in row] if row is not None else None})
 audit['compiled_boundaries'][str(file)]={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'ps136':rows}
 for stem in ['psalm_91_repeat','psalm_150_repeat','ki_va_sus']:
  included=root.xpath('//*[@*[local-name()="file_name"]="'+stem+'.xml"]');wrong=[n for n in included if n.get(X+'lang')=='en'];assert not wrong,(file,stem)
(b/'encoding_structure_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n');print(json.dumps(audit['old_amendments'],ensure_ascii=False));print({str(k):v['ps136'] for k,v in audit['compiled_boundaries'].items()})
