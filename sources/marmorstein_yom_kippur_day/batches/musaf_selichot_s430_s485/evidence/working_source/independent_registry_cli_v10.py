import concurrent.futures,hashlib,json,sqlite3,subprocess,sys
from pathlib import Path
B=Path('/tmp/yk-day/musaf_s430_next')
F=B/'presentation_candidate'
R=Path('/home/efeins/.codex/worktrees/marmorstein-yom-kippur-day-processor/master')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  while buf:=s.read(4<<20): h.update(buf)
 return h.hexdigest()
if len(sys.argv)>1:
 from opensiddur.exporter.refdb import ReferenceDatabase, REFDB_VERSION
 from opensiddur.common.urn_registry import main
 def open_readonly(self,p):
  assert Path(p)==F/'reference.db'
  self.database_path=Path(p);self.errors=[]
  self.conn=sqlite3.connect(self.database_path.resolve().as_uri()+'?mode=ro',uri=True)
  self.conn.row_factory=sqlite3.Row
  self.conn.execute('pragma query_only=on')
  assert self._stored_version()==REFDB_VERSION
 ReferenceDatabase.__init__=open_readonly
 sys.exit(main(sys.argv[1:]))
he='prayerbook_for_the_day_of_atonement-heidenheim-1965-he'
en='prayerbook_for_the_day_of_atonement-marmorstein-1965-en'
p=['--project-directory',str(F/'project')]
s=['--settings-directory',str(F/'settings')]
registry=['--registry',str(R/'specs/urn_registry')]
commands={'registry':[str(Path(__file__).resolve()),*p,*registry,'--reference-db',str(F/'reference.db'),'--check'],'names':['-m','opensiddur.common.validate_names',*p,*s,*registry,'--check',he,en],'features':['-m','opensiddur.exporter.validate_features',*p,he,en],'books':['-m','opensiddur.exporter.books',*p,*s,'--check',he+'/documentary_hebrew',he+'/documentary_parallel']}
def run(item):
 name,args=item
 cmd=[str(R/'.venv/bin/python'),*args]
 log=B/f'independent_{name}_v10.log'
 with log.open('wb') as out:
  r=subprocess.run(cmd,cwd=R,stdout=out,stderr=subprocess.STDOUT)
 return name,dict(exit_code=r.returncode,command=cmd,log=log.name,sha256=sha(log),tail=log.read_text().splitlines()[-8:])
db=F/'reference.db'
before=sha(db)
with concurrent.futures.ThreadPoolExecutor(4) as th: result=dict(th.map(run,commands.items()))
after=sha(db)
record=dict(results=result,registry_cli='Public urn_registry.main, replacing only the database constructor with SQLite mode=ro and query_only after inspecting its unconditional schema/version stamp write. Current index version checked on open.',db_sha256_before=before,db_sha256_after=after)
(B/'independent_registry_cli_results_v10.json').write_text(json.dumps(record,indent=2)+'\n')
print([(k,v['exit_code']) for k,v in result.items()],flush=True)
assert before==after and all(v['exit_code']==0 for v in result.values())
