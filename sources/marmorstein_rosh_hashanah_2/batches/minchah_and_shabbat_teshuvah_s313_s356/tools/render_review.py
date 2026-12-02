from pathlib import Path
import sys
from opensiddur.exporter.html.html import build_book
from opensiddur.exporter.pdf.pdf import export_to_pdf
r=Path(__file__).parent
stamp, mode, *profiles=sys.argv[1:]
for profile in profiles:
 c=r/stamp/profile
 settings=r/'staging'/'settings'
 project=r/'staging'/'project'
 b=(settings/'machzor_expanded-opensiddur-he'/('shabbat_shuvah.yaml' if profile=='expanded_shuvah' else 'second_day_afternoon.yaml')) if profile.startswith('expanded') else settings/'prayerbook_for_the_new_year_second_day-heidenheim-1965-he'/(profile+'.yaml')
 if mode=='html':
  f=c/'book.html';f.write_text(build_book(c/'electronic.xml',b,project),encoding='utf-8')
 else:
  assert export_to_pdf(c/'print.xml',c/'book.pdf',settings_file=b,tex_output=c/'book.tex',build_dir=c/'build',project_directory=project),profile
 print(c/'book.'+mode if False else str(c/('book.'+mode)),flush=True)
