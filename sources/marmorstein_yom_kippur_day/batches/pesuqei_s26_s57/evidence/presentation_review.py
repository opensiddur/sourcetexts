from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,sys
b=Path(__file__).parent;v=b/'review';p=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
contacts=sorted(str(x) for x in (v/'pdf').glob('*contact*.jpg'))
full=[str(v/'pdf'/prof/f'page-{n:02}.png') for prof,ns in [('documentary_hebrew',[14,16,17,18,19,20,21]),('documentary_parallel',[22,26,29,34,39,44,45,46,47,48])] for n in ns]
phones=[str(v/f'{prof}-{width}-s{n}.png') for prof in ['documentary_hebrew','documentary_parallel'] for width in [390,1280] for n in ([26,34,40,46,52,54,56] if prof=='documentary_hebrew' else [27,35,41,47,53,55,57])]
controls=[str(x) for x in v.glob('*contents*.png')]+[str(x) for x in v.glob('*attribution-note.png')]
base=f'''Independently review the frozen FINAL PRESENTATION of public Heidenheim–Marmorstein YomKippur DAYTIME documentary volume accepted-earlier1–25 plus newbatch26–57, next58Nishmat. This is presentation only, not a fresh transcription/source approval. Twohumanclassifications46areprintingblemishes anddoNOTintroducetext. Source approvals/encoding reports storedinbatch; no expanded route published becauseShacharit incomplete. Actual files andhashes in {v}/frozen_exports.json. Read relevant guideline {p}/specs/SCAN_DIGITIZATION_INSTRUCTIONS.md. Neverapprovechangedartifactwitholderreceipt. Return JSON approved/request_changes, concreteblockers, actualmodel/effort, exactfiles/imagesviewed, actualvisualcoverage vsrootmechanicalcoverage, inputartifactsSHAfrommanifest(doNOTclaimcomputedifReadcannotcompute), limitations. Noedits. Readexactpathslisted; Readtoolcannotlistdirectory. Require faithful readable bilingualdirection/alignment, captionsrubricsnotcut, notesordered/attached, scanprovenancemargins, sourcecredit/licence, hierarchy/contents. PartialEnglishPs136:25andEx15:19 MUSTstayunfilled; HebrewPs91:16andPs150:6 repeats have noextraEnglish. Sourcepoetryexpectedreadable. SourcePsalms92/93printedunconditionally,doNOTinventShabbatfilter. EarlierofferingconditionShabbat/genderremaincorrect.\n'''
pdf=base+f'''Your scope BOTH PDFs and all-page rendered overview plus representativefullpages. Read {v}/pdf_qa.json and {v}/condition_print.json. Root mechanicallycheckedallPDFscanlinkrectangles/physicalcoverage+internaldestinations. Reviewallcontactsheetsoverviewforclipping/blankpages/alignment/notes/columnordering and selectedfullpagesbelow. YoumayalsoRead actual PDFs inranges1–12etc; PDFfiles {b}/exports/documentary_hebrew/book.pdf and {b}/exports/documentary_parallel/book.pdf. Do NOTmistakegeneratedpage labels forphysicalscans; anchorsunique. Reportwhatyouactuallyinspected.\n'''+ '\n'.join(contacts+full)
html=base+f'''Your scope BOTH HTMLfiles and actualChrome screenshots at390/1280. Read {v}/browser.json, {v}/browser_controls.json and {v}/backlink_return_checks.json. Root tested everyuniquesourcepagelinkandreturnclickbox, nohorizontaloverflow, contentsnavigation, notepopup, page-referenceanchors, Shabbat true/false/undecidedandgendercontrols. Actual HTML {b}/exports/documentary_hebrew/book.html and {b}/exports/documentary_parallel/book.html. Inspect representativecurrentrenderedscreenshotsbelowandHTMLrelevantsections; ownvisualsamplingmustbedistinguishedfromrootfullmechanicalcoverage. Lookforwrongdirection/clippedbody/rubrics/notes/gutters/navigationalnumberswrongtargets. No implementationwarningsinproduct.\n'''+ '\n'.join(phones+controls)
def run(item):
 name,prompt=item;(v/f'{name}_review_prompt.txt').write_text(prompt)
 with (v/f'{name}_review.raw.json').open('w') as out,(v/f'{name}_review.err').open('w') as err:
  r=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(b),'--add-dir',str(p)],input=prompt,text=True,cwd=b,stdout=out,stderr=err)
 return name,r.returncode
pdf=pdf.replace('frozen_exports.json','frozen_pdf.json')
html=html.replace('frozen_exports.json','frozen_html.json')
items=[('pdf',pdf),('html',html)]
if len(sys.argv)>1:items=[x for x in items if x[0]==sys.argv[1]]
with ThreadPoolExecutor(max_workers=len(items)) as pool:
 for answer in pool.map(run,items):print(answer,flush=True)
