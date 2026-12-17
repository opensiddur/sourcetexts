"""Meaningful synthetic nested-range regression for proposed bounded phrase remedy."""
import json,tempfile,hashlib,re
from pathlib import Path
from lxml import etree as E
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.urn import UrnResolver
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.cache import XMLCache
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
Q=Path(__file__).parent;T='{http://www.tei-c.org/ns/1.0}';J='{http://jewishliturgy.org/ns/jlptei/2}';ns={'t':T[1:-1]};project='synthetic-he';root='urn:x-opensiddur:text:siddur:synthetic/occurrence';phrase='urn:x-opensiddur:text:metsudah:aseh_immanu_kemah/1';bible='urn:x-opensiddur:text:bible:leviticus/26/44';results=[]
with tempfile.TemporaryDirectory(prefix='bounded-phrase-regression-') as temp:
 p=Path(temp);f=p/project/'source.xml';f.parent.mkdir();doc=E.fromstring(f'''<tei:TEI xmlns:tei="{T[1:-1]}" xmlns:j="{J[1:-1]}" xml:lang="he"><tei:text><tei:body><tei:div corresp="{root}"><tei:p><tei:milestone unit="stanza" corresp="{root}/stanza_1"/><tei:milestone unit="prayer-part" corresp="{root}/1/part_1"/><tei:seg corresp="{phrase}"><tei:pb facs="https://example.org/scan1" n="1"/>פתיחה</tei:seg> <tei:seg source="{bible}" type="quotation"><tei:pb facs="https://example.org/scan2" n="2"/><tei:milestone unit="chapter" corresp="{root}/quotation/chapter"/><tei:milestone unit="verse" corresp="{root}/quotation/verse"/>פסוק<tei:milestone unit="verse"/><tei:milestone unit="chapter"/></tei:seg><tei:milestone unit="prayer-part"/><tei:milestone unit="stanza"/><tei:milestone unit="stanza" corresp="{root}/stanza_2"/><tei:milestone unit="prayer-part" corresp="{root}/2/part_1"/>אחר<tei:milestone unit="prayer-part"/><tei:milestone unit="stanza"/></tei:p></tei:div></tei:body></tei:text></tei:TEI>''');f.write_bytes(E.tostring(doc))
 with ReferenceDatabase(p/'private.sqlite') as db:
  db.index_file(f,project,f.name);resolver=UrnResolver(db)
  for target,want in [(root+'/stanza_1','פתיחה פסוק'),(root+'/1/part_1','פתיחה פסוק'),(phrase,'פתיחה'),(root+'/quotation/chapter','פסוק'),(root+'/quotation/verse','פסוק')]:
   mappings=resolver.resolve(target+'@'+project);assert len(mappings)==1;(m,)=mappings
   out=E.Element('out');out.extend(ExternalCompilerProcessor(project,m.file_name,m.element_path,m.end_element_path or m.element_path,include_tail_after_end=m.end_includes_tail,linear_data=LinearData(xml_cache=XMLCache(p),project_priority=[project],annotation_projects=[]),reference_database=db).process());actual=re.sub(r'\s+',' ',''.join(out.itertext())).strip();facs=[]
   for n in out.iter(T+'pb'):
    if not facs or facs[-1]!=n.get('facs'):facs.append(n.get('facs'))
   assert actual==want,(target,actual,want);assert 'אחר' not in actual
   if target in [root+'/stanza_1',root+'/1/part_1']:assert facs==['https://example.org/scan1','https://example.org/scan2'],facs
   results.append({'identity':target,'expected':want,'actual':actual,'facs':facs,'pass':True})
report={'status':'proposed_bounded_seg_remedy_passes_synthetic_nested_range_regression','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'results':results,'limits':'Does not alter or repair frozen Candidate C; current actual C defect remains. Production-generated remedy must be verified separately.'};(Q/'bounded_phrase_regression_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(report['status'])
