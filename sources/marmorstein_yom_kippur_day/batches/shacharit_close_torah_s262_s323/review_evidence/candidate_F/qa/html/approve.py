from pathlib import Path
from PIL import Image
from lxml import etree as E
import json,hashlib
O=Path(__file__).resolve().parent;F=O.parents[1];B=F.parent;j=lambda f:json.loads(f.read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
r=lambda t:j(O/(t+'.json'))
shot=[]
for p in sorted(O.glob('*.jpg'))+sorted((O/'pages').glob('*.jpg')):
 im=Image.open(p);im.load();shot.append(dict(path=str(p.relative_to(F)),width=im.width,height=im.height,sha256=sha(p)))
(O/'screenshot_manifest.json').write_text(json.dumps(shot,indent=2)+'\n')
compiled=r('compiled_rows');assert not compiled['mispaired'] and len(compiled['membership'])==483
canon={}
for l in ('he','en'):
 ex=[t.split('/close_torah_occurrences/')[1].split('@')[0] for t in E.parse(str(next((F/'staged/project').glob('*1965-'+l+'/shacharit_close_torah_service.xml')))).xpath('//*[local-name()="transclude"]/@target')]
 actual=[k for row in compiled['rows'] for k in row['cols'].get(l,[])];assert ex==actual;canon[l]=len(ex)
pairs=r('paired-dom');assert len(pairs)==2
for k,v in pairs.items():
 for row in v['rows']:
  assert row.get('he') and bool(row['en'])==((row['stem'] in ['priestly_blessing_responses','duchaning_addir_bamarom','repetition_sim_shalom_closing'])or row['stem']=='torah_psalm_29' and row['i']!=7),(k,row)
 assert len(set(row['rowIndex'] for row in v['rows']))==39
pfx=r('prefix');assert all(v['unchanged_prefix'] for prof in pfx.values() for v in prof.values())
notes=r('all-notes');assert len(notes)==4 and sum(len(v) for v in notes.values())==422 and all(x['opened'] and x['inViewport'] for v in notes.values() for x in v)
nav=r('settled-contents');assert len(nav)==4 and all(x['top']>=x['toolbar']-1 and x['bottom']<=1000 for v in nav.values() for x in v)
marg=r('browser-margins');assert len(marg)==4 and all(not x['bad'] for v in marg.values() for x in v)
routes=r('browser-routes');testcount=0
for v in routes.values():
 for x in v['routes']:
  assert not x['failed'] and x['tested']>0
  testcount+=x['tested']
  if x['variant'] in ['true','false']:assert x['works']['repetition_oseh_hashalom_early'] != x['works']['repetition_oseh_hashalom_late']
default_counts={}
for name in ['browser','browser-phone']:
 d=r(name);assert len(d)==2
 for prof,v in d.items():
  assert v['noScript']['wasLive'] is None and not v['noScript']['bookScriptRan'] and not v['noScript']['bad'] and not v['liveDefault']['bad'] and all(not u['bad'] for u in v['flips']) and len(v['flips'])==3
  default_counts[prof]=v['noScript']['count']
order=j(F/'final_metz_order_review.json')['routes']
for v in r('metz-order').values():
 for a in v:
  if a['val'] is not None: assert a['order']==order[str(a['val'])]['order']
  else:assert len(a['order'])==13 and a['order'].count('confession_umeahavatkha')==1
for k,v in r('browser-inspection').items():
 a=v['inventory'];assert a['documentWidth']<=a['window'] and not a['wrongDirection'] and not a['brokenNoteTargets'] and not a['brokenHrefs']
pageviews=r('page-images');assert sum(len(v) for v in pageviews.values())==186 and all(i.get('f') and 0<i['y']<1000 for v in pageviews.values() for i in v)
inputs=[F/'manifest.json',F/'source_pages_resolved.json',F/'recipe_draft.json',*[F/'exports_release'/p/n for p in ('documentary_hebrew','documentary_parallel') for n in ('book.html','electronic.xml')]]
evidence=['compiled_rows','paired-dom','prefix','all-notes','clicked-notes','settled-contents','browser-margins','browser-routes','browser','browser-phone','metz-order','browser-inspection','page-images','screenshot_manifest']
report={'status':'approved_html','approved_html':True,'findings':[],'reviewer':{'actual_model':'GPT-6.2 Astra','effort':'medium'},'scope':'Candidate F frozen Hebrew and bilingual electronic books, scans 262–323, plus earlier prayer-prefix preservation, whole-book notes/Contents and scan controls. Two actual Chromium viewport sizes 1280×1000 and 390×1000. PDF proof is separate.','inputs':{str(p.relative_to(F)):sha(p) for p in inputs},'evidence':{str((O/(n+'.json')).relative_to(F)):sha(O/(n+'.json')) for n in evidence},'verification':{'source_service_calls_in_exact_order':canon,'distinct_part_ids':483,'bilingual_ids_with_matching_parallel_row':478,'genuine_primary_only_parts':['duchaning_dream_prayer/1','duchaning_yehi_ratzon/1','duchaning_congregation_amen/1','duchaning_priests_departure/1','torah_psalm_29/7'],'paired_rendered_spots_per_viewport':39,'shrinking_viewport':'Verified mobile stacking and desktop columns. No horizontal overflow, right-to-left primary Hebrew intact, Addir and Sim Shalom resume correct pairs.','contents_landings':sum(len(v) for v in nav.values()),'opened_note_controls':422,'settled_condition_scope_checks':testcount,'conditional_profiles_per_layout':7,'metz':'Both routes match approved source order, common closing once. Unknown displays both alternatives with common closing once.','seal':'Every determined route displays exactly one Oseh, early or late.','conditions':'Checked Frankfurt penalties and avodah, Gadlu entrances, Torah prelude, Metz, Shabbat and small inserts, short/long seal, and conditional Avinu Malkenu.','scan_controls':'All known/unknown page sequences were counted by witness, including primary Aramaic. Zero repeated visible URLs without an intervening page change in all 12 three-state/witness/viewport profiles. Against a complete visibility oracle, zero missing or extra links with scripting disabled, scripting enabled default, and in-place yes/no/unset Frankfurt transitions on each layout.','default_visible_scan_controls':default_counts,'preserved_prefix':pfx,'confirmed_source_page_boundary_screenshots':186,'all_screenshots_and_contact_sheets':len(shot),'layout_visual_review':'All four source-page contact sheets reviewed; targeted actual screenshots include priestly response 7, Addir and Psalm 29:7.'}}
p=O/'html_review.json';p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(sha(p),len(shot),testcount)
