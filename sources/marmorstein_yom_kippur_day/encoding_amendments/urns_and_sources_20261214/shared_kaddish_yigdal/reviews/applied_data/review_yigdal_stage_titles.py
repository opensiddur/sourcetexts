exec(open('/tmp/review_yigdal_stage_addendum.py').read().split('source_bindings=[]')[0])
from opensiddur.importer.util.divine_names import unwrap_rejected_titles
from opensiddur.importer.scan.authoring import normalized_xml
from opensiddur.importer.util import divine_name_context_data,divine_name_title_context_data
from io import BytesIO
base=roots['S']/'sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/divine_title_policy';cfg=json.loads((base/'cleanup.json').read_text());raw=(base/'cleanup_preimages.tar.gz').read_bytes();t=tarfile.open(fileobj=BytesIO(raw));proof=[]
for r in cfg['documents']:
 a=E.fromstring(t.extractfile(r['path']).read());before=dig(a);n=unwrap_rejected_titles(a,project=Path(r['path']).parent.name);current=E.parse(str(roots['P']/'project'/r['path'])).getroot();s=E.fromstring(normalized_xml(a).encode());proof.append({'path':r['path'],'before_exact':before==r['before_c14n_sha256'],'removed_exact':n==r['removed_wrappers'],'after_exact':dig(a)==r['after_c14n_sha256'],'actualP_exact':dig(current)==r['after_c14n_sha256'],'serialized_exact':dig(s)==r['after_c14n_sha256'],'removed':n})
def entries(raw):
 a=tarfile.open(fileobj=BytesIO(raw));return{m.name:a.extractfile(m).read()for m in a.getmembers()if m.isfile()}
key='S/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/divine_title_policy/cleanup_preimages.tar.gz';before=entries(old[key]);after=entries(raw);checked=[]
for path in ['prayerbook_for_the_day_of_atonement-marmorstein-1965-en/yigdal.xml','prayerbook_for_the_day_of_atonement-heidenheim-1965-he/yigdal.xml']:
 a=E.fromstring(before[path]if path in before else old['P/project/'+path]);count=0
 for node in a.iter():
  for k,v in list(node.attrib.items()):
   nv=re.sub(r'\S+',lambda m:token(m[0]),v)
   if v!=nv:count+=1;node.set(k,nv)
 checked.append({'path':path,'only13canonicalURIchanges_to_authenticated_preimage':count==13 and E.tostring(a,method='c14n')==E.tostring(E.fromstring(after[path]),method='c14n')})
x={'current_archive_hash_matches':sha(raw)==cfg['preimages_sha256'],'positive_catalog_hash_matches':sha(Path(divine_name_context_data.__file__).read_bytes())==cfg['positive_catalog_sha256'],'negative_catalog_hash_matches':sha(Path(divine_name_title_context_data.__file__).read_bytes())==cfg['rejected_catalog_sha256'],'documents':proof,'documents_count':len(proof),'wrappers':sum(r['removed']for r in proof),'all_current_guard_and_serializer_checks':all(all(v for k,v in r.items()if isinstance(v,bool))for r in proof),'derived_archive_rebinding':checked};Path('/tmp/yigdal_stage_title_rebinding_proof.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in x.items()if k!='documents'})
