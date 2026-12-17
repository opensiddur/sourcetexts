"""Run ordered provisional authoring stages; stop immediately on any failure."""
from pathlib import Path
import subprocess,sys
B=Path(__file__).parent
for script in ['apply_human_source_readings.py','prepare_encoding_plan.py','apply_reviewed_structure.py','apply_verse_provider_audit.py','make_recipe.py','finish_draft_recipe.py','apply_intrinsic_conditions.py','apply_english_flow.py','apply_printed_corrections.py','apply_final_semantics.py','normalize_metadata_titles.py','stage_draft.py']:
 subprocess.run([sys.executable,str(B/script)],check=True)
