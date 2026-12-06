"""Rebind immutable audit proofs only at exact, authorized source boundaries."""
from copy import deepcopy
from difflib import SequenceMatcher
import re,unicodedata

def rebound_proofs(proofs,basis,current):
 old={b['id']:b['text']for p in basis['pages']for b in p['blocks']}
 new={b['id']:b['text']for p in current['pages']for b in p['blocks']}
 receipts=[];result=deepcopy(proofs)
 for proof in result:
  for field in ['source','canonical_provider_urn']:
   if field in proof:
    for old_book,new_book in {'1_kings':'kings_1','2_samuel':'samuel_2'}.items():proof[field]=proof[field].replace(':bible:'+old_book+'/',':bible:'+new_book+'/')
  for lang in ['he','en']:
   for ref in proof.get(lang,[]):
    bid=ref['block'];a,z=ref['chars'];before=old[bid]
    if before==new[bid]:continue
    mapping={}
    for tag,i,j,k,l in SequenceMatcher(None,before,new[bid],autojunk=False).get_opcodes():
     if tag=='equal':mapping.update((v,k+v-i)for v in range(i,j+1))
     elif tag=='insert':mapping[i]=l
     else:mapping[i]=k;mapping[j]=l
    assert a in mapping and z in mapping,('Changed proof boundary',bid,a,z)
    bounds=[mapping[a],mapping[z]]
    text_before=before[a:z];text_after=new[bid][slice(*bounds)]
    def letters(s):return re.sub(r'[^א-תA-Za-z]','',unicodedata.normalize('NFD',s))
    if proof['eligible_full_exact_he_verse']:
     assert letters(text_before)==letters(text_after),('Changed eligible verse words require new review',proof['source'],bid)
    ref['chars']=bounds
    if bounds!=[a,z]or text_before!=text_after:
     receipts.append({'source':proof['source'],'language':lang,'block':bid,'basis_chars':[a,z],'current_chars':bounds,'basis_text':text_before,'current_text':text_after,'eligible_full_exact_he_verse':proof['eligible_full_exact_he_verse']})
 return result,receipts
