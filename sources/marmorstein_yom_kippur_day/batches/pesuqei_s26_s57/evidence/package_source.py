from pathlib import Path
from hashlib import sha256
import json,shutil
b=Path(__file__).parent;s=Path('/tmp/yk-day/sources/marmorstein_yom_kippur_day');target=s/'batches/pesuqei_s26_s57'
skip={'staged','registry','exports','draft_xml','__pycache__'}
allowed={'.json','.jsonl','.err','.log','.txt','.md','.py','.mjs'}
for p in b.rglob('*'):
 if not p.is_file() or p.suffix not in allowed or any(x in skip for x in p.relative_to(b).parts):continue
 relative=p.relative_to(b);out=target/'evidence'/relative;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,out)
for n in range(26,58):
 for extension in ['json','err']:
  p=Path(f'/tmp/yk-day/blind_s{n}.{extension}');out=target/'blind'/p.name;out.parent.mkdir(exist_ok=True);shutil.copy2(p,out)
for name in ['resolved.json','source_approval.json','report.json','human-s46-raised-marks.json']:shutil.copy2(b/'adjudication'/name,target/name)
shutil.copy2(b/'encoding_recipe.json',target/'encoding_recipe.json')
image_paths={str(p.relative_to(b)):sha256(p.read_bytes()).hexdigest() for p in b.rglob('*') if p.is_file() and p.suffix.lower() in {'.png','.jpg','.jpeg'} and not any(x in {'staged','registry','exports'} for x in p.relative_to(b).parts)}
source_images={str(n):{'sha256':sha256(Path(f'/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages/s{n}.jpg').read_bytes()).hexdigest(),'facs':f'https://archive.org/download/mahzor-lyom-kipur-jenny-marmorstein-1965/page/n{n-1}.jpg'} for n in range(26,58)}
(target/'image_evidence.json').write_text(json.dumps({'policy':'Source images, rendered pages and screenshots remain outside Git. Durable output stores exact files under pesuqei_s26_s57/evidence/ and pages/.','derived_images_sha256':image_paths,'source_images':source_images},ensure_ascii=False,indent=2)+'\n')
(target/'scope.json').write_text(json.dumps({'first_scan':26,'last_scan':57,'physical_scans':32,'printed_folios':[15,30],'starting_text':'Barukh Sheamar','ending_text':'Song at the Sea and closing verses/Shema','next_scan':58,'next_text':'Nishmat','future_images_not_accepted':[58,59,60,61,62,63,64,65,66],'project_scope':'Documentary Hebrew and English; no complete or expanded daytime Shacharit claim.'},ensure_ascii=False,indent=2)+'\n')
print('Packaged current evidence; no acceptance granted by this script')
