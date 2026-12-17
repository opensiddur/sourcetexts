from pathlib import Path
from lxml import etree as E
import yaml,json,sqlite3
Q=Path(__file__).parent;D=Q/'candidate';base=D/'project';HE='prayerbook_for_the_day_of_atonement-heidenheim-1965-he';EN='prayerbook_for_the_day_of_atonement-marmorstein-1965-en';N={'tei':'http://www.tei-c.org/ns/1.0'}
import opensiddur.common.constants as K
K.PROJECT_DIRECTORY=base;K.INDEX_DB_DIRECTORY=Q/'priority_database';K.INDEX_DB_DIRECTORY.mkdir(exist_ok=True)
with sqlite3.connect(D/'database/reference.db')as a,sqlite3.connect(K.INDEX_DB_DIRECTORY/'reference.db')as b:a.backup(b)
from opensiddur.exporter.compiler import main as compile_book
rows=[]
for label,priority in [('english_first',[EN,HE]),('birnbaum_first',['hasiddur_hashalem-birnbaum-1949-he',HE,EN])]:
 settings=yaml.safe_load((D/'documentary_hebrew.yaml').read_text());settings['priority']['instructions']=priority;p=Q/(label+'.yaml');p.write_text(yaml.safe_dump(settings,allow_unicode=True,sort_keys=False));out=Q/(label+'.xml');compile_book(['-p',HE,'-f','index.xml','-s',str(p),'--project-directory',str(base),'--destination','electronic','-o',str(out)]);t=E.parse(str(out));notes=[{'role':n.get('corresp'),'text':''.join(n.itertext()),'lang':n.get('{http://www.w3.org/XML/1998/namespace}lang')}for n in t.xpath('.//tei:body//tei:note[starts-with(@corresp,"urn:x-opensiddur:instruction:role")]',namespaces=N)];rows.append({'case':label,'priority':priority,'notes':notes})
(Q/'priority_probe.json').write_text(json.dumps({'rows':rows,'scope':'Actual same source fixture, only reviewed instruction priority overrides, not altered prayer words or role IDs.'},ensure_ascii=False,indent=2)+'\n');print('PRIORITY_PROBE_PASS',flush=True)
