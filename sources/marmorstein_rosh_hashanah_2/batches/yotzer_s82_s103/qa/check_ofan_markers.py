"""Compile the source alternative for three Shabbat selections in a scratch copy."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
from lxml import etree,html
from opensiddur.exporter.html.html import build_book
import json,shutil,yaml
from opensiddur.exporter.linear import LinearData
from opensiddur.exporter.refdb import ReferenceDatabase
from opensiddur.exporter.settings import load_settings,read_settings
from opensiddur.exporter.external_compiler import ExternalCompilerProcessor
from opensiddur.exporter.compiler import close_up_whitespace,drop_empty_scopes,join_split_paragraphs
ROOT=Path('/tmp/day2-yotzer-review')
base=ROOT/'prospective_project'
P='{http://jewishliturgy.org/ns/processing}'
target='urn:x-opensiddur:text:poem:khevodo_ihel'
checks=[]
with TemporaryDirectory(prefix='day2-ofan-') as temporary:
 root=Path(temporary)
 projects=root/'project'
 shutil.copytree(base,projects)
 shutil.copytree(ROOT/'draft_condition',projects,dirs_exist_ok=True)
 forms=('Heed the sound of the blast','heed the memory of the Shofar blast')
 with ReferenceDatabase(root/'refs.sqlite') as db:
  for path in sorted(projects.iterdir()):db.sync_project(path.name,projects)
  for profile,shabbat in product(['expanded','documentary_parallel'],[False,True,None]):
   settings=ROOT/'settings' / ('machzor_expanded-opensiddur-he/second_day_morning.yaml' if profile=='expanded' else 'prayerbook_for_the_new_year_second_day-heidenheim-1965-he/documentary_parallel.yaml')
   c=yaml.safe_load(settings.read_text())
   c.setdefault('declarations',{}).setdefault('opensiddur:holiday-aggregate',{})['shabbat']=shabbat
   f=root/'condition.yaml'
   f.write_text(yaml.safe_dump(c,sort_keys=False,allow_unicode=True))
   ld=LinearData();load_settings(f,linear_data=ld,project_directory=projects)
   book=read_settings(f,project_directory=projects,resolve_fonts=False).book
   tree=ExternalCompilerProcessor(book.project,book.file_name,linear_data=ld,reference_database=db).process()[0]
   drop_empty_scopes(tree);close_up_whitespace(tree);join_split_paragraphs(tree)
   found=[n for n in tree.iter(P+'transclude') if n.get('target','').split('@')[0]==target]
   assert len(found)==1,len(found)
   p=' '.join(' '.join(found[0].itertext()).split())
   counts=tuple(p.count(x) for x in forms)
   expected=(int(shabbat is not True),int(shabbat is not False))
   assert counts==expected,(shabbat,counts,expected)
   marked=found[0].xpath('.//*[local-name()="conditional" and @type="marked" and contains(@xml:id,"khevodo_ihel_segment")]')
   if shabbat is None:
    assert len(marked)==1,(profile,shabbat,len(marked))
    opener=marked[0]
    assert 'heed the memory of the Shofar blast' in (opener.tail or ''),(profile,etree.tostring(opener,encoding='unicode'))
    closers=found[0].xpath('.//*[local-name()="endConditional" and @target=$id]',id='#'+opener.get('{http://www.w3.org/XML/1998/namespace}id'))
    assert len(closers)==1
    assert (closers[0].tail or "").startswith(" O King."),(profile,repr(closers[0].tail))
   else:
    assert not marked,(profile,shabbat,marked)
   if shabbat is None:
    (ROOT/f'draft_ofan_{profile}_undecided_subtree.xml').write_bytes(etree.tostring(found[0],pretty_print=True,encoding='utf-8'))
    tree.set(P+'destination','electronic')
    frozen=ROOT/f'draft_ofan_{profile}_undecided_electronic.xml'
    frozen.write_bytes(etree.tostring(tree,encoding='utf-8'))
    rendered=build_book(frozen,f,projects)
    doc=html.fromstring(rendered)
    html_path=ROOT/f'draft_ofan_{profile}_markers.html'
    html_path.write_text(rendered)
    marked_html=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," cm-marked ")]')
    exact=[]
    for m in marked_html:
     if 'cm-open' not in m.get('class','').split():continue
     for close in marked_html:
      if ('cm-close' in close.get('class','').split() and
          set(m.get('class','').split()) & set(close.get('class','').split()) - {'cm','cm-inline','cm-marked','cm-norubric'}):
       start=etree.tostring(m,encoding='unicode',method='html',with_tail=False)
       end=etree.tostring(close,encoding='unicode',method='html',with_tail=False)
       a,b=rendered.index(start),rendered.index(end)
       segment=rendered[a:b]
       if 'heed the memory of the Shofar blast' in segment:
        assert 'Heed the sound of the blast' not in segment
        assert (close.tail or '').startswith(' O King.'),(profile,repr(close.tail))
        rendered_phrase=html.fragment_fromstring(segment,create_parent='div').text_content()
        assert rendered_phrase.endswith('this day'),(profile,repr(rendered_phrase))
        exact.append({'opener':start,'closer':end,'sample':segment+end+(close.tail or '')[:50],'spacing_passed':True})
    assert len(exact)==1,(profile,exact,html_path)
    (ROOT/f'draft_ofan_{profile}_html_marker_evidence.json').write_text(json.dumps(exact[0],ensure_ascii=False,indent=2))
   checks.append({'profile':profile,'marked_scope_count':len(marked),'shabbat':shabbat,'english_weekday_phrase':counts[0],'english_shabbat_phrase':counts[1],'expected':list(expected),'has_parenthesis_on_shabbat_wording':'(heed the memory' in p})
report={'status':'passed_prospective_ofan_translation_conditions','checks':checks,'scope':'Prospective effective settings only. Day-two recitation and missing Hebrew variant still require independent review. Actual calendar dates are not changed.'}
(ROOT/'draft_ofan_markers_check.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
