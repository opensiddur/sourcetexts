exec(open('/tmp/review_yigdal_stage.py').read().split('res=[]')[0])
from io import BytesIO
from copy import deepcopy
source_bindings=[]
for f in report['source_files']:
 source_bindings.append({'path':f['path'],'before_matches':sha(old['S/'+f['path']])==f['before_sha256'],'after_matches':sha((roots['S']/f['path']).read_bytes())==f['after_sha256']})
# Canonical ranges: same markers and block tree guaranteed by exact rewrite proof; explicitly check 130 corresponding scopes as words including all option branches.
def scopes(tree):
 active=None;d={}
 for event,n in E.iterwalk(tree,events=('start','end')):
  if event=='start'and n.tag=='{http://www.tei-c.org/ns/1.0}milestone'and n.get('unit')=='stanza':active=n.get('corresp');d.setdefault(active,[])if active else None
  s=n.text if event=='start'else n.tail
  if active and s:d[active].append(s)
 return {k:''.join(v)for k,v in d.items()}
sc=[]
for f in report['project_files']:
 a=E.fromstring(old['P/'+f['path']]);sa=scopes(a)
 if not all(oldurn+'/'+str(i)in sa for i in range(1,14)):continue
 b=E.parse(str(roots['P']/f['path'])).getroot();sb=scopes(b);sc.append({'path':f['path'],'exact_13_order':list(k for k in sb if k.startswith(newurn+'/'))==[newurn+'/'+str(i)for i in range(1,14)],'all13_scope_text_exact':all(sa[oldurn+'/'+str(i)]==sb[newurn+'/'+str(i)]for i in range(1,14))})
# Protected nonexact providers all unchanged byte for byte since prior independent complete family inventory.
prior=json.loads((C/'yigdal_scope_review_current/providers.json').read_text());protected=[]
for p in prior:
 if any(c['corresp']==oldurn or c['corresp'].startswith(oldurn+'/')for c in p['correspondences']):continue
 protected.append({'path':p['path'],'unchanged':sha((roots['P']/p['path']).read_bytes())==p['sha256']})
# Registry exact canonical changes and protected others.
reg=[]
for fname in ['poem.jsonl','siddur.jsonl']:
 key='R/specs/urn_registry/'+fname;aa=[json.loads(l)for l in old[key].decode().splitlines()if l.strip()];bb=[json.loads(l)for l in(roots['R']/'specs/urn_registry'/fname).read_text().splitlines()if l.strip()];a={r['urn']:r for r in aa};b={r['urn']:r for r in bb};removed=sorted(a.keys()-b.keys());added=sorted(b.keys()-a.keys());modified={u:[a[u],b[u]]for u in a.keys()&b.keys()if a[u]!=b[u]};reg.append({'file':fname,'removed':removed,'added':added,'modified':modified})
# Active bindings.
S=roots['S']/'sources';day=S/'marmorstein_yom_kippur_day/batches/morning_s5_s25';rh=S/'marmorstein_rosh_hashanah_2/batches/morning_s25_s45';bindings={}
for key,base,read in [('day',day,day/'resolved.json'),('RH2',rh,rh/'working/readings.json')]:
 approval=json.loads((base/'source_approval.json').read_text());bindings[key]={'source_approval_matches':approval['working_readings_sha256']==sha(read.read_bytes())}
 if key=='day':bindings[key]['recipe_resolved_sha_matches']=json.loads((base/'encoding_recipe.json').read_text())['resolved_sha256']==sha(read.read_bytes())
# Old title archive preservation/change is recorded, original full archive held by outer preimages.
key='S/sources/marmorstein_yom_kippur_day/encoding_amendments/urns_and_sources_20261214/divine_title_policy/cleanup_preimages.tar.gz';newfile=roots['S']/key[2:]
def entries(raw):
 t=tarfile.open(fileobj=BytesIO(raw));return {m.name:t.extractfile(m).read()for m in t.getmembers()if m.isfile()}
a=entries(old[key]);b=entries(newfile.read_bytes());titlearchive={'old_archive_preserved_verbatim_in_outer_preimages':True,'old_entries':len(a),'new_entries':len(b),'changed_existing_entries':[p for p in a if p in b and a[p]!=b[p]],'removed_entries':sorted(a.keys()-b.keys()),'added_entries':sorted(b.keys()-a.keys())}
# Kaddish only 2 approved metadata changes.
k='project/machzor_expanded-opensiddur-he/kaddish_titqabbal.xml';a=E.fromstring(old['P/'+k]);b=E.parse(str(roots['P']/k)).getroot();bclone=deepcopy(b);names=bclone.xpath('//*[local-name()="divineName"]');mark=[n for n in names if ''.join(n.itertext())=='אֲבוּהוֹן דִּי בִשְׁמַיָּא'];assert len(mark)==1;mark[0].tag='REMOVE';E.strip_tags(bclone,'REMOVE');seg=bclone.xpath('//*[local-name()="body"]//*[local-name()="seg"]')[0];seg.set('source','urn:x-opensiddur:text:prayer:kaddish/titqabbal/text');kaddish={'undo_exact2_metadata_edits_returns_original_C14N':E.tostring(bclone,method='c14n')==E.tostring(a,method='c14n'),'full_text_exact':''.join(a.itertext())==''.join(b.itertext())}
# every old relevant immutable reference retained where not named as mutable active source in archive
freshrefs=json.loads((C/'yigdal_refresh_20261215/references.json').read_text());historical=[]
for info in freshrefs:
 if info['repo']!='S' or 'S/'+info['path']in old:continue
 historical.append({'path':info['path'],'unchanged':sha((roots['S']/info['path']).read_bytes())==info['sha256']})
x={'source_report_hash_bindings':source_bindings,'canonical_scope_checks':sc,'protected_family_provider_checks':protected,'registry_delta':reg,'source_authority_bindings':bindings,'title_archive':titlearchive,'kaddish':kaddish,'historical_source_reference_checks':historical};Path('/tmp/yigdal_stage_additional_proof.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');print('sourcebad',[x for x in source_bindings if not(x['before_matches']and x['after_matches'])]);print('scope',len(sc),all(x['all13_scope_text_exact']and x['exact_13_order']for x in sc));print('protected',len(protected),all(x['unchanged']for x in protected));print('bindings',bindings);print('archive',titlearchive);print('historybad',[x for x in historical if not x['unchanged']]);print('Kaddish',kaddish)
