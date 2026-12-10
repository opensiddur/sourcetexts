"""Provisional renderer; source-specific transformations are explicit and guarded."""
from copy import deepcopy
from lxml import etree
from opensiddur.importer.marmorstein_yom_kippur_day.repetition import source_witness as base_source
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import service_document as base_service, source_instruction
from opensiddur.importer.marmorstein_rosh_hashanah_1.build import feature_structures,words
from opensiddur.importer.scan.authoring import _insert_at
import hashlib,unicodedata
from opensiddur.importer.scan.authoring import element
from opensiddur.importer.util.internet_archive import page_image_url
from opensiddur.importer.marmorstein_yom_kippur_day import IDENTIFIER
T='{http://www.tei-c.org/ns/1.0}'
J='{http://jewishliturgy.org/ns/jlptei/2}'
NS={'tei':T[1:-1],'j':J[1:-1]}
SERVICE_URN='urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/close_and_torah'
SERVICE_STEM='shacharit_close_torah_service'
PREVIOUS_SERVICE='urn:x-opensiddur:text:siddur:yom_kippur/daytime/shacharit/selichot_opening'

def structured_fragment(parent,text,events,lang,prefix):
    """Render nested source quotations and conditional words without losing either."""
    items=[]
    for index,e in enumerate(events):
        printed=e['text'] if e['kind']=='quote' else e['printed']
        if not printed:raise ValueError('Empty structured source span')
        if e.get('text_chars') is not None:
            start,end=e['text_chars']
            if not(0<=start<end<=len(text))or text[start:end]!=printed:raise ValueError('Structured source coordinates differ from literal')
        elif (start:=text.find(printed))>=0 and text.find(printed,start+1)<0:end=start+len(printed)
        else:raise ValueError('Repeated structured source span requires coordinates: '+printed)
        items.append((start,end,index,e))
    def render(destination,a,z,active):
        children=[]
        for v in sorted(active,key=lambda v:(v[0],-v[1])):
            if children and v[0]<children[-1][1]:
                if v[1]>children[-1][1]:raise ValueError('Crossing source interpretations')
                continue
            children.append(v)
        pos=a
        for lo,hi,index,e in children:
            words(destination,text[pos:lo],lang)
            nested=[v for v in active if lo<=v[0] and v[1]<=hi and v[2]!=index]
            if e['kind']=='acrostic':
                mark=element(destination,'seg',type='acrostic');render(mark,lo,hi,nested)
            elif e['kind']=='quote':
                target=e['source_reference'];q=element(destination,'seg',type='quotation',source=target)
                element(q,'milestone',unit='chapter',corresp=e['chapter_corresp'],source=target.rsplit('/',1)[0])
                element(q,'milestone',unit='verse',corresp=e['source_reference_corresp'])
                if e.get('source_page'):element(q,'pb',**e['source_page'])
                render(q,lo,hi,nested)
                element(q,'milestone',unit='verse');element(q,'milestone',unit='chapter')
            else:
                identity=prefix+'_'+str(index);c=element(destination,'j:conditional',type='marked');c.set('{http://www.w3.org/XML/1998/namespace}id',identity)
                conditions=[{'type':'opensiddur:holiday-aggregate','features':{'shabbat':True}}] if e['kind']=='shabbat' else [{'type':'opensiddur:variant','features':{e['condition']:True}}]
                feature_structures(element(c,'j:all'),conditions)
                render(destination,lo+1,hi-1,nested)
                element(destination,'j:endConditional',target='#'+identity)
            pos=hi
        words(destination,text[pos:z],lang)
    render(parent,0,len(text),items)


def source_witness(unit,lang):
    u=deepcopy(unit);canonical={};substitutions={}
    for si,seg in enumerate(u['languages'][lang]):
        if seg.get('source_reference'):
            seg['chapter_corresp']=seg['corresp']+'/quotation/chapter'
            seg['source_reference_corresp']=seg['corresp']+'/quotation/verse'
            if seg.get('canonical_verse'):canonical[seg['source_reference_corresp']]=seg['canonical_verse']
        for fi,f in enumerate(seg['fragments']):
            events=[dict(q,kind='quote')for q in f.pop('quotations',[])]+f.pop('intrinsic_spans',[])+f.pop('acrostic_spans',[])
            for event in events:
                if event['kind']=='quote':
                    event['source_page']={'ed':'1965','facs':page_image_url(IDENTIFIER,int(f['scan'][1:])-1,size='')}
                    if f.get('printed_page')is not None:event['source_page']['n']=f['printed_page']
            if not events:continue
            if any(f.get(k)for k in ['alternatives','qere_ketiv','abbreviations','optional_spans']):raise ValueError('Overlapping unsupported fragment interpretations')
            token='SOURCEPLACEHOLDER'+hashlib.sha256((unit['stem']+lang+str(si)+'/'+str(fi)).encode()).hexdigest()
            substitutions[token]=(f['text'],events,unit['stem']+'_'+lang+'_'+str(si)+'_'+str(fi));f['text']=token
    root=base_source(u,lang)
    for token,(text,events,prefix)in substitutions.items():
        matches=[v for v in root.xpath('//tei:text//text()',namespaces=NS)if token in str(v)]
        if len(matches)!=1:raise ValueError('Expected one structured placeholder')
        match=matches[0];owner=match.getparent();field='tail'if match.is_tail else'text';offset=str(match).index(token)
        span=etree.Element(T+'seg');structured_fragment(span,text,events,lang,prefix)
        _insert_at(owner,field,offset,offset+len(token),span)
    divisions=root.xpath('//tei:text/tei:body/tei:div/tei:div[@facs]',namespaces=NS)
    if len(divisions)!=1:raise ValueError('Expected one literal source division')
    division=divisions[0]
    if lang in unit.get('root_claim_languages',[]):division.set('corresp',unit['urn'])
    if identity:=unit.get('complete_chapter_claims',{}).get(lang):division.set('corresp',identity)
    for marker in root.iter(T+'milestone'):
        if identity:=canonical.get(marker.get('corresp')):marker.set('corresp',identity)
    # A source alternative crossing paragraphs/poetry lines must encompass their
    # containers, so a false selection cannot swallow its own closing marker.
    for index,seg in enumerate(unit['languages'][lang]):
        if not seg.get('condition_end_corresp'):continue
        identity=unit['stem']+'_segment_'+str(index)
        starts=root.xpath('//j:conditional[@xml:id=$identity]',namespaces=NS,identity=identity)
        ends=root.xpath('//j:endConditional[@target=$target]',namespaces=NS,target='#'+identity)
        if len(starts)!=1 or len(ends)!=1:raise ValueError('Source alternative requires exact scope pair')
        start,end=starts[0],ends[0]
        left,right=start.getparent(),end.getparent()
        if left is right:continue
        if left.getparent()is not right.getparent()or left.tag not in[T+'p',T+'l']or right.tag!=left.tag:raise ValueError('Source alternative crosses unsupported hierarchy')
        for marker in[start,end]:
            if(marker.tail or'').strip():raise ValueError('Source scope marker carries lexical tail')
        left.addprevious(start);right.addnext(end)
    # Bind before/after notes inside the exact lexical part so transclusion keeps
    # their anchor, even when a source caption precedes that part physically.
    notes=root.findall(T+'standOff/'+T+'note')
    citations=unit.get('citations',{}).get(lang,[])
    if len(notes)!=len(citations):raise ValueError('Source notes and recipes differ')
    for index,(note,spec)in enumerate(zip(notes,citations)):
        if spec.get('reference_parts'):
            paragraph=note.find(T+'p');paragraph.clear()
            for part in spec['reference_parts']:
                if part.get('target'):element(paragraph,'ref',part['text'],target=part['target'])
                else:words(paragraph,part['text'],lang)
        if spec.get('anchor_after')or not spec.get('source_placement'):continue
        target=spec['target'];markers=root.xpath('//tei:text//tei:milestone[@unit="prayer-part" and @corresp=$target]',namespaces=NS,target=target)
        if len(markers)!=1:raise ValueError('Source note requires one bounded lexical part')
        identity=unit['stem']+'_source_note_'+str(index);anchor=etree.Element(T+'anchor');anchor.set('{http://www.w3.org/XML/1998/namespace}id',identity)
        if signs:=spec.get('source_markers'):
            if signs.get('marker_before'):anchor.set('n',signs['marker_before']['printed'])
            if signs.get('note_marker'):note.set('n',signs['note_marker']['printed'])
        if spec.get('source_exact_word'):
            needle=unicodedata.normalize('NFKD',spec['source_exact_word'])
            written=[n for n in root.xpath('//tei:text//j:written',namespaces=NS)if unicodedata.normalize('NFKD',''.join(n.itertext()))==needle]
            if len(written)==1:
                choice=written[0].getparent();anchor.tail,choice.tail=choice.tail,None;choice.addnext(anchor)
            else:
                matches=[]
                for value in root.xpath('//tei:text//text()',namespaces=NS):
                    text=str(value)
                    if needle in text:
                        if text.count(needle)!=1:raise ValueError('Marginal note word is ambiguous')
                        matches.append((value.getparent(),'tail'if value.is_tail else'text',text.index(needle)+len(needle)))
                if len(matches)!=1:raise ValueError('Marginal note needs one exact written word')
                node,field,end=matches[0];_insert_at(node,field,end,end,anchor)
            note.set('target','#'+identity);continue
        marker=markers[0]
        if spec['source_placement']in['after','inline-variant-after-lemma']:
            nodes=list(root.find(T+'text').iter());start=nodes.index(marker)
            boundary=next((n for n in nodes[start+1:]if n.tag==T+'milestone'and n.get('unit')=='prayer-part'),None)
            if boundary is None:raise ValueError('Source note needs explicit part end')
            boundary.addprevious(anchor)
        else:
            following=marker.getnext()
            if following is not None and following.tag==T+'pb':following.addnext(anchor)
            else:marker.addnext(anchor)
        note.set('target','#'+identity)
    return root

def service_document(recipe,lang):
    r=deepcopy(recipe);placements=[];junctions=[];headings={};heading_items=set()
    for number,item in enumerate(r['order']):
        for instruction in item.get('junction_instructions',[]):
            if lang in instruction['witnesses']:junctions.append((number,instruction))
        for span in item.get('ranges',[]):
            for part in span.get('parts',[]):
                if roles:=part.pop('role_by_language',None):part['role']=roles[lang]
                for key,side in [('instructions','before'),('instructions_after','after')]:
                    for instruction in part.pop(key,[]):
                        if instruction.get('semantic_heading'):
                            heading_items.add(number)
                            if lang in instruction['witnesses']:headings.setdefault(number,[]).append(instruction)
                        elif lang in instruction['witnesses']:placements.append((number,part['target'],side,instruction))
    root=base_service(r,lang,service_urn=SERVICE_URN)
    callers={};counts={}
    section=root.find(T+'text/'+T+'body/'+T+'div')
    for number,item in enumerate(r['order']):
        group=item.get('group');key=group or ''
        parent=section.xpath('./tei:div[@corresp=$group]',namespaces=NS,group=group)[0]if group else section
        children=[n for n in parent if n.tag==T+'div'and not n.get('corresp')]
        index=counts.get(key,0);counts[key]=index+1;callers[number]=children[index]
    occurrences={}
    for number,caller in callers.items():
        key=r['order'][number]['key'];occurrences[key]=occurrences.get(key,0)+1
        caller.set('corresp',SERVICE_URN+'/service_occurrences/'+key+'/'+str(occurrences[key]))
    for number in heading_items:
        caller=callers[number];children=list(caller);identity=r['order'][number]['ranges'][0]['parts'][0]['target']+'/source_heading'
        element(caller,'milestone',unit='heading',corresp=identity)
        for instruction in headings.get(number,[]):
            head=element(caller,'head',instruction['text']);head.set('{http://www.w3.org/XML/1998/namespace}lang',instruction['language'])
            if instruction.get('facs'):head.set('facs',instruction['facs'])
        element(caller,'milestone',unit='heading')
        content=element(caller,'div',corresp=identity+'/content')
        for child in children:content.append(child)
    for spec in r.get('heading_continuations',[]):
        first=[i for i,item in enumerate(r['order'])if item['key']==spec['head_key']]
        if len(first)!=1:raise ValueError('Heading requires one first source occurrence')
        start=first[0];content=callers[start].find(T+'div')
        if content is None or not content.get('corresp','').endswith('/source_heading/content'):raise ValueError('Heading lacks bounded content')
        for offset,key in enumerate(spec['continuation_keys'],1):
            if r['order'][start+offset]['key']!=key:raise ValueError('Heading continuation must follow immediately')
            content.append(callers[start+offset])
    serial=0
    def instruction_nodes(instruction):
        nonlocal serial
        holder=etree.Element(T+'div');source_instruction(holder,instruction,lang)
        if instruction.get('source_note_markers'):
            holder[0].set('n',instruction['source_note_markers']['note'])
        if instruction.get('conditions'):
            identity='close_torah_rubric_'+str(serial);serial+=1
            opener=etree.Element(J+'conditional');opener.set('{http://www.w3.org/XML/1998/namespace}id',identity)
            feature_structures(element(opener,'j:all'),instruction['conditions']);holder.insert(0,opener);element(holder,'j:endConditional',target='#'+identity)
        return list(holder)
    def exact_call(target,number):
        calls=callers[number].xpath('.//j:transclude[starts-with(@target,$target)]',namespaces=NS,target=target+'@')
        if len(calls)!=1:raise ValueError('Instruction requires exact one source occurrence: '+target)
        node=calls[0]
        return node.getparent()if node.getparent().tag==T+'seg'and node.getparent().get('ana')else node
    after_nodes={}
    for number,target,side,instruction in placements:
        call=exact_call(target,number)
        insertion=after_nodes.get((number,target),call)if side=='after'else call
        for node in instruction_nodes(instruction):
            if side=='after':insertion.addnext(node);insertion=node;after_nodes[(number,target)]=node
            else:insertion.addprevious(node)
    for number,instruction in junctions:
        call=exact_call(instruction['source_target'],number);row=call.getparent()
        marker=root.xpath('//j:conditional[@xml:id=$identity]',namespaces=NS,identity='daytime_close_and_torah_'+str(number))
        after=instruction.get('source_placement')=='after'
        if marker:
            if len(marker)!=1:raise ValueError('Junction requires unique branch')
            if after:
                closers=root.xpath('//j:endConditional[@target=$target]',namespaces=NS,target='#daytime_close_and_torah_'+str(number))
                if len(closers)!=1:raise ValueError('Junction after branch requires exact closer')
                insertion=closers[0]
            else:insertion=marker[0]
        else:insertion=row
        for node in instruction_nodes(instruction):
            if after:insertion.addnext(node);insertion=node
            else:insertion.addprevious(node)
    for number,item in enumerate(r['order']):
        if item['key']not in['priestly_blessing_responses','duchaning_addir_bamarom']:continue
        for segment in list(callers[number].xpath('.//tei:seg[@ana]',namespaces=NS)):
            parent=segment.getparent()
            if parent.tag!=T+'p'or len(segment)!=1 or segment[0].tag!=J+'transclude':raise ValueError('Transparent performance role requires one source call')
            if(segment.text or'').strip():raise ValueError('Performance role has unexpected literal words')
            if parent.get('ana')and parent.get('ana')!=segment.get('ana'):raise ValueError('Conflicting performance roles')
            parent.set('ana',segment.get('ana'));index=parent.index(segment);call=segment[0];segment.remove(call)
            call.tail=(call.tail or'')+(segment.tail or'');parent.insert(index,call);parent.remove(segment)
    return root


def amend_documents(documents, recipe, project_directory):
    """Render exact witness-specific roles and separately reusable complete assemblies."""
    from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS

    result = []
    for path, root in documents:
        if path.name == SERVICE_STEM + '.xml':
            lang = next(lang for lang, project in PROJECTS.items() if path.parent.name == project)
            root = service_document(recipe, lang)
        result.append((path, root))
    units = {u['stem']: u for u in recipe['units']}
    paths = {p for p, _ in result}
    for assembly in recipe.get('canonical_wrappers', []):
        if set(assembly) != {'stem', 'urn', 'source_keys', 'title'}:
            raise ValueError('Canonical assembly requires exact reviewed members')
        members = assembly['source_keys']
        if not members or len(set(members)) != len(members):
            raise ValueError('Canonical assembly members must be distinct')
        order = []
        for member in members:
            matches = [i for i in recipe['order'] if i['key'] == member]
            if not matches:
                raise ValueError('Canonical assembly requires complete source occurrences')
            seen=set()
            for original in matches:
                targets=[p['target']for span in original['ranges']for p in span['parts']]
                if seen.intersection(targets):raise ValueError('Canonical assembly repeats a source range')
                seen.update(targets)
                item = deepcopy(original)
                for key in ['group', 'heading', 'heading_alignment_corresp', 'heading_resp', 'instructions', 'instructions_after', 'junction_instructions', 'condition_labels']:
                    item.pop(key, None)
                for span in item['ranges']:
                    for key in ['instructions', 'instructions_after', 'alignment_corresp']:
                        span.pop(key, None)
                    for part in span['parts']:
                        for key in ['instructions', 'instructions_after', 'role', 'role_by_language']:
                            part.pop(key, None)
                order.append(item)
        composition = {'title': assembly['title'], 'units': [units[k] for k in members], 'order': order}
        for lang, project in PROJECTS.items():
            path = project_directory / project / (assembly['stem'] + '.xml')
            if path in paths:
                raise ValueError('Canonical assembly would overwrite source')
            paths.add(path)
            result.append((path, base_service(composition, lang, service_urn=assembly['urn'])))
    return result


def main(argv=None):
    from opensiddur.importer.marmorstein_yom_kippur_day.continuation import main as build_continuation

    return build_continuation(
        argv,
        batch_name='batches/shacharit_close_torah_s262_s323',
        service_urn=SERVICE_URN,
        service_stem=SERVICE_STEM,
        after=PREVIOUS_SERVICE,
        source_renderer=source_witness,
        document_amender=amend_documents,
    )


if __name__ == '__main__':
    raise SystemExit(main())
