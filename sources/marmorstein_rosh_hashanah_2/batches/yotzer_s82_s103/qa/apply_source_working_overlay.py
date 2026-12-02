"""Prepare source corrections independent of historical primary and blind files."""
from pathlib import Path
import json,hashlib
r=Path('/tmp/day2-yotzer-review')
def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
primary={p['scan']:p for f in r.glob('primary-*.json') for p in load(f)['pages']}
changes=[]
def bind(scan,block,before,after,img,reason):
 content=primary[scan]['blocks'][block]
 if content['text'].count(before)!=1:raise ValueError((scan,block,before))
 content['text']=content['text'].replace(before,after,1)
 img=r/img
 changes.append(dict(scan=scan,block=block,before=before,after=after,image=str(img),sha256=sha(img),reason=reason))
bind(82,0,'לָעַד מַלְכֵּנוּ הָאֵל הַמֶּלֶךְ','לָעַד מַלְכֵּֽנוּ הָאֵל הַמֶּֽלֶךְ','s82-yishtabbach-1.png','Separate metegs next to tsere and segol; enlarged original scan.')
bind(82,0,'בַּשָּׁמַיִם','בַּשָּׁמַֽיִם','s82-yishtabbach-1.png','Vertical meteg to the left of the mem vowel.')
bind(82,2,'כֹּחַ אֲדֹנָי','כֹּֽחַ אֲדֹנָי','s82-num14-review.png','Dedicated source reader observed a straight vertical meteg on kaf; not a cantillation sign.')
bind(84,0,'כְּכַלּוֹתְךָ','בְּכַלּוֹתְךָ','s84-kekhalotkha.png','Initial bet with its dagesh is visible, followed by kaf.')
bind(86,3,'לְרָגְזוֹ','לְרֹגֶז','s86-lerogzo.png','Segol under gimel and no vav after zayin.')
bind(88,5,'נָחוֹץ','נַחֵץ','s88-nachotz.png','Nun patah, het tsere, no vav.')
bind(88,4,'לַֽ\u034fִם','לָֽ\u034fִם','s88-jerusalem.png','Dedicated reader confirmed no yod and qamatz under lamed.')
bind(102,6,'לַֽ\u034fִם','לַֽיִם','s102-jerusalem.png','Dedicated reader verified patah and meteg on lamed then printed yod with hiriq.')
out=r/'working_source_deltas.json'
save(out,dict(status='partial_draft_overlay_not_source_approval',decisions=changes,pages=[primary[n] for n in sorted(primary)]))
