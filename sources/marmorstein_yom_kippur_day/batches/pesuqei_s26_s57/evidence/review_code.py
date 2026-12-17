from pathlib import Path
import subprocess
b=Path(__file__).parent;p=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
files=[p/'opensiddur/importer/marmorstein_yom_kippur_day'/n for n in ['pesuqei.py','build.py','morning.py']]+[p/'opensiddur/tests/importer/test_marmorstein_yom_kippur_day.py',p/'specs/SCAN_DIGITIZATION_INSTRUCTIONS.md']
prompt='''Independently review new daytime Pesuqei importer code and tests. Source26–57 stillunderadjudication; this is CODEONLY review, notsourceorXMLapproval. Existingmorning5–25accepted. Inspect exactfiles below withRead. Review newpesuqei.py and build.pychain for sourcehash+approvalguard, preserving canonical vseditioncontexts, milestonechapterandverse scopes, sourcecreditsownvolume, noinventedEnglish, documentedrangeparagraph/poetrywrappers, localstandinginstruction. Sourceonlyclonemetadataisretargeted, textmustnotnormalize. Check tests syntheticandmeaningful. build.py+morning.py prioracceptedcode suppliescontext. ReturnJSON approved/request_changes, blockerswithconcreteevidence, filesinspected, actualmodel/effort, limitations. Noedits. Currentcode has notbeencommitted; approveexacthashbindingexternally.\n'''+ '\n'.join(map(str,files))
(b/'code_review_prompt.txt').write_text(prompt)
with (b/'code_review.raw.json').open('w') as out,(b/'code_review.err').open('w') as err:
 result=subprocess.run(['claude','-p','--model','claude-opus-5-5','--effort','medium','--output-format','json','--tools','Read','--allowedTools','Read','--add-dir',str(p)],input=prompt,text=True,cwd=b,stdout=out,stderr=err)
print(result.returncode)
