from pathlib import Path
import json,hashlib,sys
b=Path(__file__).parent;v=b/'review';kind=sys.argv[1]
d=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
core=json.loads((b/'encoding_freeze.json').read_text());assert all(d(Path(p))==h for p,h in core['files'].items())
files=[b/'encoding_freeze.json',b/'encoding_approval.json',b/'code_approval.json',b/'adjudication/source_approval.json']
if kind=='pdf':
 files += list((v/'pdf').rglob('*.png'))+list((v/'pdf').glob('*contact*.jpg'))+[v/'pdf_qa.json',v/'condition_print.json']
 for profile in ['documentary_hebrew','documentary_parallel']:files += [b/'exports'/profile/n for n in ['book.pdf','book.tex','print.xml']]
else:
 files += list(v.glob('*.png'))+[v/n for n in ['browser.json','browser_controls.json','backlink_return_checks.json','html_semantics.json']]
 for profile in ['documentary_hebrew','documentary_parallel']:files += [b/'exports'/profile/n for n in ['book.html','electronic.xml']]
report={'kind':kind,'scope':[26,57],'earlier_accepted':[1,25],'source_status':'approved_source_only; no unresolved readings','encoding_status':'approved_encoding_and_documentary_order_only','processor_merged_exporter':'17f63399756deac8259958d7db18ece674eab804 (PR365)','files':{str(p):d(p) for p in files}}
(v/f'frozen_{kind}.json').write_text(json.dumps(report,indent=2)+'\n');print(kind,len(files),'frozen')
