from pathlib import Path
from copy import deepcopy
import json,re
B=Path(__file__).parent;p=B/'recipe_draft.json';r=json.loads((B/'recipe_pre_source_details.json').read_text(encoding='utf-8'));source=json.loads((B/'source_pages_resolved.json').read_text(encoding='utf-8'));block={x['id']:dict(x,scan=pg['scan'],printed_page=pg['printed_page'])for pg in source['pages']for x in pg['blocks']};u={x['stem']:x for x in r['units']};ROOT='urn:x-opensiddur:text:siddur:yom_kippur/daytime'
# Frankfurt's note is performance guidance for the alternate, not an annotation
# that vanishes when the ordinary ending is omitted.
for lang,notes in u['repetition_vetechezeinah_closing'].get('citations',{}).items():
 for note in list(notes):
  if'Frankfurt'in note['text']or'פֿפֿד' in note['text']:
   notes.remove(note);item=next(i for i in r['order']if i['key']=='repetition_vetearav_closing');part=item['ranges'][0]['parts'][0]
   part.setdefault('instructions',[]).insert(0,{'text':re.sub(r'^\*\)?\s*','',note['text']),'type':'instruction','language':note.get('language',lang),'witnesses':[lang],'facs':'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n'+str(int(note['scan'][1:])-1)+'.jpg','source_note_markers':{'note':'*)','source_anchor':'*'},'source_documentary_location':note['scan']})
# One printed citation describes two ranges, so retain two bounded links.
for note in u['torah_isaiah_57_14_21']['citations']['en']:
 if'Jes. 57'in note['text']:
  note.pop('reference',None);note['reference_parts']=[{'text':'Jes. 57, v. 14—21','target':'urn:x-opensiddur:text:bible:isaiah/57/14-/57/21'},{'text':'; '},{'text':'58 v. 1—14.','target':'urn:x-opensiddur:text:bible:isaiah/58/1-/58/14'}]
# Same-printing projections are reusable sources and are NOT another service call.
def projection(stem,verse,refs):
 context=ROOT+'/close_torah_occurrences/'+stem
 unit={'stem':stem,'urn':context,'publication_context':context,'map_root':False,'title':{'he':verse.rsplit(':',1)[-1],'en':verse.rsplit(':',1)[-1]},'languages':{},'source_projection_only':True,'projection_source':verse,'poetry':{},'reference_groups':{},'citations':{},'source_notes':{}}
 for lang,spans in refs.items():
  fragments=[]
  for spec in spans:
   b=block[spec['block']];a,z=spec['chars'];text=b['text'][a:z].strip()
   for d in json.loads((B/'english_line_wrap_decisions.json').read_text(encoding='utf-8'))['decisions']:
    if d['block']==b['id']and d['printed']in text:text=text.replace(d['printed'],d['flow_text'],1)
   fragments.append({'scan':'s'+str(b['scan']),'printed_page':str(b['printed_page']),'page_start':True,'text':text,'source_span':spec})
  unit['languages'][lang]=[{'paragraph':1,'corresp':context+'/text','reference_unit':'prayer-part','source':verse,'source_type':'quotation','source_reference':verse,'chapter_corresp':context+'/text/quotation/chapter','source_reference_corresp':context+'/text/quotation/verse','fragments':fragments}]
 r['units'].append(unit)
pr=u['priestly_blessing_responses']
for verse,a,z in [(24,0,6),(25,6,16),(26,16,30)]:
 refs={lang:[deepcopy(f['source_span'])for seg in pr['languages'][lang][a:z:2]for f in seg['fragments']]for lang in ['he','en']}
 projection('priestly_numbers_6_'+str(verse)+'_printing_286','urn:x-opensiddur:text:bible:numbers/6/'+str(verse),refs)
q=[x for x in json.loads((B/'scripture_plan_304_323.json').read_text(encoding='utf-8'))['quotation_overlays']if x['reference']=='Psalm 148:13']
projection('torah_return_psalm_148_13_printing_322','urn:x-opensiddur:text:bible:psalms/148/13',{lang:[{'block':x[lang]['block'],'chars':[x[lang]['start'],x[lang]['end']]}for x in q]for lang in ['he','en']})
# Preserve explicit speaker semantics independently of printed labels.
role_review=json.loads((B/'review_candidate_B/encoding_review_282_303.json').read_text(encoding='utf-8'))
for finding in role_review['issues']:
 for row in finding.get('rows',[]):
  for item in r['order']:
   if item['key']!=row['stem']:continue
   target=u[row['stem']]['languages'][row['language']][row['row']-1]['corresp']
   for span in item['ranges']:
    for part in span['parts']:
     if part['target']==target:part['role']='urn:x-opensiddur:instruction:role/'+row['required_performance_role']
r['semantic_speaker_source_review']='review_candidate_B/encoding_review_282_303.json'
# Conditions govern the service occurrence, not each extraction of literal words.
for key in ['confession_al_chet_continuous','ahallelkha_beqol_ram']:
 for segments in u[key]['languages'].values():
  for segment in segments:
   segment.pop('conditions',None);segment.pop('condition_end_corresp',None)
u['ahallelkha_beqol_ram']['root_claim_languages']=[]
r['canonical_wrappers'].append({'stem':'ahallelkha_beqol_ram_complete','urn':u['ahallelkha_beqol_ram']['urn'],'source_keys':['ahallelkha_beqol_ram'],'title':u['ahallelkha_beqol_ram']['title']})
# A printed condition caption belongs to the same scope as all governed words.
for item in r['order']:
 if item.get('conditions'):item['merge_condition_continuations']=True
 for span in item['ranges']:
  for part in span['parts']:
   for key in ['instructions','instructions_after']:
    notes=part.get(key,[])
    for note in list(notes):
     if not note.get('semantic_heading')and note.get('type')=='instruction'and note.get('conditions')==item.get('conditions')and note.get('conditions'):
      note.pop('conditions')
      # Only a condition descriptor may disappear when the condition is true.
      # Actions, role cues, reprises and headings stay at their printed boundary.
      text=note['text']
      descriptor=(text.startswith(('אין פֿפֿד','(In Frankfurt','On the Sabbath','On Sabbath','On weekdays')) or text=='אַם שַׁבָּת:')
      if descriptor:
       notes.remove(note);item.setdefault('condition_labels',[]).append(deepcopy(note))
r['heading_continuations']=[{'head_key':'torah_isaiah_57_14_21','continuation_keys':['torah_isaiah_58']}]
r['pending']=['independent final generated encoding and identity acceptance','actual PDF and HTML acceptance']
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Source headings, Frankfurt direction, bounded citations and four nonperforming verse projections authored.')
