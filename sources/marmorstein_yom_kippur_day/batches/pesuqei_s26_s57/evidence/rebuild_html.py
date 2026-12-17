from pathlib import Path
from opensiddur.exporter.html.html import build_book
r=Path('/tmp/yk-day/pesuqei_s26_s57');he='prayerbook_for_the_day_of_atonement-heidenheim-1965-he'
for prof in ('documentary_hebrew','documentary_parallel'):
 o=r/'exports'/prof
 (o/'book.html').write_text(build_book(o/'electronic.xml',r/'staged/settings'/he/(prof+'.yaml'),r/'staged/project'),encoding='utf-8')
