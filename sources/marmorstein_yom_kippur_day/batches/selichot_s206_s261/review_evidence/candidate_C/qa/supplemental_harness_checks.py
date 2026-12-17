"""Correct two mistaken initial-harness assumptions without changing frozen XML."""
from pathlib import Path
from lxml import etree as E
import json,re,hashlib
Q=Path(__file__).parent;S=Q.parent/'staged/project';ns={'t':'http://www.tei-c.org/ns/1.0','j':'http://jewishliturgy.org/ns/jlptei/2'};h=E.parse(str(next(S.glob('*1965-he/selichot_opening_service.xml'))));e=E.parse(str(next(S.glob('*1965-en/selichot_opening_service.xml'))));src=E.parse(str(next(S.glob('*1965-he/af_bemathah_din.xml'))));call=h.xpath('.//j:transclude[contains(@target,"/af_bemathah_din/1/part_1@")]',namespaces=ns)[0];row=call.getparent();lead=row.xpath('./t:note[@corresp="urn:x-opensiddur:instruction:role/reader"]',namespaces=ns);mid=src.xpath('.//t:note[@corresp="urn:x-opensiddur:instruction:role/congregation"]',namespaces=ns)
assert row.get('ana')=='urn:x-opensiddur:instruction:role/reader_then_congregation'
assert len(lead)==1 and 'ח׳' in ''.join(lead[0].itertext())
assert len(mid)==1 and 'ק׳' in ''.join(mid[0].itertext())
assert (mid[0].getnext().tail or '').strip().startswith('בְּנֵי')
assert not e.xpath('.//t:ref[contains(@target,"/reprises/el_melekh_cycle")]',namespaces=ns)
r=json.loads((Q/'range_conditional_qa_report.json').read_text());omitted={x['lang']:x['expected'] for x in r['errors'] if x['kind']=='service_part_words'};routes=[x for x in r['errors'] if x['kind']=='conditional_route_words'];assert len(routes)==162
assert all(re.sub(r'\s+',' ',x['expected'].replace(omitted[x['lang']],'',1)).strip()==x['actual'] for x in routes)
assert len([x for x in r['errors'] if x['kind']=='weekday_ElMelekh_cue_survives'])==27
assert all(x['lang']=='en' for x in r['errors'] if x['kind']=='weekday_ElMelekh_cue_survives')
report={'status':'supplemental_checks_passed_actual_Aseh_failure_remains','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'checks':['Af row sequential role, initial H and midpoint K exactly located','No fabricated English reprise cue; all27 weekday failures were EN-only harness mistakes','All162 true route word mismatches exactly equal omitted Aseh paragraph'],'limits':'Does not remove or alter original raw QA findings and does not approve Candidate C.'};(Q/'supplemental_harness_checks_report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'])
