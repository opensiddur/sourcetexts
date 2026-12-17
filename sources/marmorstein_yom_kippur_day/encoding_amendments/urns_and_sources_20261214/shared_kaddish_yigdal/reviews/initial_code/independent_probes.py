from pathlib import Path
from lxml import etree as E
from copy import deepcopy
from collections import Counter
import hashlib,json
from opensiddur.importer.scan.amendments import remap_text_references
from opensiddur.importer.heidenheim_1965.identities import REVIEWED_EXACT_IDENTITIES
from opensiddur.importer.marmorstein_rosh_hashanah_2.evening import titqabbal_document,FIRST_DAY
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.util.validation import validate
from opensiddur.importer.util.divine_names import check
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();c14n=lambda r:E.tostring(r,method='c14n');R=Path.cwd();C=Path('/home/efeins/.cache/opensiddur/urn-review-20261214');P=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project');old='urn:x-opensiddur:text:poem:yigdal_daniel';new='urn:x-opensiddur:text:poem:yigdal';expected={old+s:new+s for s in ('',*('/'+str(i)for i in range(1,14)))};assert REVIEWED_EXACT_IDENTITIES==expected
values=[o+s for o in expected for s in ('','@edition','@edition#point','#point')];unknown=[old+'/14',old+'/1/a',old+'/1/unknown',old+'_variant/1',old+'/01',old+'/13/1'];root=E.fromstring('<root><text>literal</text></root>');root.set('corresp',' '.join(values+unknown));root[0].text=' '.join(values);words=''.join(root.itertext());assert remap_text_references(root,expected,exact=True)==1;assert root.get('corresp').split()==[v.replace(old,new,1)for v in values]+unknown;assert ''.join(root.itertext())==words;assert remap_text_references(root,expected,exact=True)==0
r=E.Element('span',target=old+'/1/a');assert remap_text_references(r,{old:new})==1 and r.get('target')==new+'/1/a'
r=E.Element('span',target=old);before=E.tostring(r)
try:remap_text_references(r,{old:new,old+'/1':new+'//bad'},exact=True)
except ValueError:pass
else:raise AssertionError('invalid later rule accepted')
assert E.tostring(r)==before
original=P/FIRST_DAY/'morning_full_kaddish.xml';prior=h(original);actual=E.fromstring(normalized_xml(titqabbal_document(P)).encode());after=E.parse(str(C/'kaddish_gap_20261215/after.xml')).getroot();before=E.parse(str(C/'kaddish_gap_20261215/before.xml')).getroot();assert c14n(actual)==c14n(after);assert prior==h(original);assert validate(E.tostring(actual,encoding='unicode'))==(True,[]);assert not check(actual)
# Independently reverse exactly the two approved edits.
clone=deepcopy(after);J='{http://jewishliturgy.org/ns/jlptei/2}';T='{http://www.tei-c.org/ns/1.0}';marks=list(clone.iter(J+'divineName'));assert len(marks)==1 and ''.join(marks[0].itertext())=='אֲבוּהוֹן דִּי בִשְׁמַיָּא';marks[0].tag='_remove_name_';E.strip_tags(clone,'_remove_name_');clone.find('.//'+T+'body//'+T+'seg').set('source','urn:x-opensiddur:text:prayer:kaddish/titqabbal/text');assert c14n(clone)==c14n(before)
print(json.dumps({'status':'PASS','exact_mapping_rows':14,'mapped_qualified_fragment_forms':len(values),'unknown_variants_unchanged':unknown,'default_descendant_behavior_preserved':True,'invalid_late_rule_atomic':True,'kaddish_actual_producer_matches_candidate':True,'kaddish_schema_valid':True,'kaddish_Name_findings':0,'original_dependency_sha256':prior,'original_dependency_unchanged':True,'candidate_inverse_exact_two_edits':True},ensure_ascii=False,indent=2))
