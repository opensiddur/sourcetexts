"""Verify scratch outputs against the current importer without writing projects."""
from pathlib import Path
import hashlib,json
from lxml import etree
from opensiddur.importer.marmorstein_yom_kippur_day.continuation import source_witness,service_document,append_sequence,validate_documentary_recipe
from opensiddur.importer.marmorstein_yom_kippur_day import PROJECTS
from opensiddur.importer.marmorstein_yom_kippur_eve.build import normalize_document_names
from opensiddur.importer.scan.authoring import apply_corrections,normalized_xml
b=Path(__file__).parent;r=json.loads((b/'encoding_recipe.provisional.json').read_text());sources={(l,u['stem']):source_witness(u,l) for u in r['units'] for l in u['languages']};docs=[(b/'staged/project'/PROJECTS[l]/(stem+'.xml'),tree) for (l,stem),tree in sources.items()]
apply_corrections({str(path.relative_to(b/'staged/project')):root for path,root in docs},r['corrections']);validate_documentary_recipe(r,sources)
for l,name in PROJECTS.items():
 docs.append((b/'staged/project'/name/'nishmat_service.xml',service_document(r,l)))
 baseline=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-projects/master/project')/name/'morning_prayers_service.xml'
 docs.append((b/'staged/project'/name/'morning_prayers_service.xml',append_sequence(etree.parse(str(baseline)).getroot(),l)))
hashes={}
for path,root in normalize_document_names(docs):
 expected=normalized_xml(root).encode();assert expected==path.read_bytes(),path;hashes[str(path)]=hashlib.sha256(expected).hexdigest()
helpers=['opensiddur/importer/marmorstein_yom_kippur_day/continuation.py','opensiddur/importer/marmorstein_yom_kippur_day/morning.py','opensiddur/importer/marmorstein_yom_kippur_day/pesuqei.py','opensiddur/importer/marmorstein_rosh_hashanah_1/build.py','opensiddur/importer/marmorstein_yom_kippur_eve/build.py','specs/naming/spellings.yaml']
report={'status':'byte_identical_reproduction','documents':len(hashes),'recipe_sha256':hashlib.sha256((b/'encoding_recipe.provisional.json').read_bytes()).hexdigest(),'generated_hashes':hashes,'documented_transforms':['literal_witness/unit_document assign bounded Bible chapter contexts under daytime morning_occurrences/<stem>/quotation_N when reference_unit=verse. Recipe chapter hints are inputs, not literal output attribute contracts.','normalize_document_names applies versioned naming spellings to filenames and URN attributes.','The continuation wrapper repeats a verified final conditional page event after its closer without moving the printed inside-scope page break.'],'source_helpers':{f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in helpers}}
(b/'generator_transformations.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('All',len(hashes),'changed XML documents reproduce byte for byte.')
