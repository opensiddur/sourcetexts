exec((__import__('pathlib').Path(__file__).parent/'inventory.py').read_text().split('providers=[]; refs=[]')[0])
providers=json.loads((C/'providers.json').read_text()); refs=json.loads((C/'references.json').read_text())
bound=re.compile(r'(?:urn:x-opensiddur:text:)?poem:yigdal_daniel(?=$|[/@#\s"<>])')
attrs=[];fieldhits=[];scope_detail=[]
def matches(s):return bool(bound.search(s))
def walk(x,path=''):
 if isinstance(x,dict):
  for k,v in x.items():
   if matches(k):yield {'json_pointer':path+'/'+str(k).replace('~','~0').replace('/','~1'),'kind':'key','value':k}
   yield from walk(v,path+'/'+str(k).replace('~','~0').replace('/','~1'))
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from walk(v,path+'/'+str(i))
 elif isinstance(x,str) and matches(x):yield {'json_pointer':path,'kind':'value','value':x if len(x)<2000 else x[:300],'full_value_sha256':sha(x.encode()),'embedded_xml':'<tei:' in x or '<TEI' in x}
for info in refs:
 p=roots[info['repo']]/info['path']
 if p.suffix=='.xml':
  try:tree=etree.fromstring(p.read_bytes())
  except:continue
  for n in tree.iter():
   for k,v in n.attrib.items():
    if matches(v):attrs.append({'repo':info['repo'],'path':info['path'],'file_sha256':info['sha256'],'xpath':n.getroottree().getpath(n),'attribute':k,'value':v,'provider_claim':k=='corresp','source_only':k=='source'})
 if p.suffix in ('.json','.jsonl'):
  try:data=json.loads(p.read_text())
  except json.JSONDecodeError:
   try:data=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
   except:continue
  hh=list(walk(data))
  if hh:fieldhits.append({'repo':info['repo'],'path':info['path'],'sha256':info['sha256'],'hits':hh})
for info in providers:
 if not any(c['corresp']==old or c['corresp'].startswith(old+'/') for c in info['correspondences']):continue
 tree=etree.parse(str(roots['P']/info['path']));body=tree.find('.//'+T+'body');nodes=list(body.iter());marks=[n for n in nodes if n.tag==T+'milestone' and n.get('unit')=='stanza']
 ranges=[]
 for n in marks:
  u=n.get('corresp','')
  if not u.startswith(old+'/'):continue
  i=marks.index(n);end=marks[i+1] if i+1<len(marks) else None
  a=nodes.index(n);b=nodes.index(end) if end is not None else len(nodes)
  within=nodes[a:b]
  alternatives=[]
  for v in within:
   if v.tag in (J+'option',T+'sic',T+'corr',T+'orig',T+'reg'):
    alternatives.append({'kind':etree.QName(v).localname,'attributes':dict(v.attrib),'text':' '.join(''.join(v.itertext()).split())})
  ranges.append({'urn':u,'start_xpath':tree.getpath(n),'end_xpath':tree.getpath(end) if end is not None else None,'end_corresp':end.get('corresp') if end is not None else None,'end_kind':'next_same_unit' if end is not None else 'document_end','alternatives':alternatives,'text':info['scopes'][u],'range_elements_sha256':sha(b''.join(etree.tostring(v,with_tail=False) for v in within))})
 scope_detail.append({'path':info['path'],'sha256':info['sha256'],'language':info['language'],'exact_order': [r['urn'] for r in ranges]==[old+'/'+str(i) for i in range(1,14)],'ranges':ranges})
for name,data in [('exact_attributes.json',attrs),('json_field_references.json',fieldhits),('exact_scope_details.json',scope_detail)]: (C/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('attrs',len(attrs),'corresp',sum(a['provider_claim'] for a in attrs),'source',sum(a['source_only'] for a in attrs),'jsonfiles',len(fieldhits),'scopes',sum(len(x['ranges']) for x in scope_detail))
for x in fieldhits:
 if x['repo']=='S' and '/independent/' not in x['path'] and '/evidence/' not in x['path'] and '/review' not in x['path'] and '/primary/' not in x['path'] and '/adjudication/' not in x['path']:
  print(x['path'],len(x['hits']))
