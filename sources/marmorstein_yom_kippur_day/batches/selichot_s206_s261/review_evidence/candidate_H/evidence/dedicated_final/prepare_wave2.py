from pathlib import Path
from PIL import Image
import json,hashlib
B=Path(__file__).parent
jobs=[
 ('khevarishonah218',218,(190,1530,520,1630),'Identify the exact printed punctuation immediately after כבראשונה, describing its visible dots/strokes.'),
 ('tevalle228',228,(870,742,1140,811),'Transcribe the complete central word תבלענו with every visible point; describe each vowel and consonant dot.'),
 ('veer228',228,(390,744,625,813),'Transcribe the complete word באר, including every printed vowel and consonant dot.'),
 ('meav228',228,(1030,806,1250,876),'Transcribe the complete word מעבדיך, including every printed letter, vowel and dot.'),
 ('oz228',228,(915,865,1120,936),'Transcribe the complete word אזנך including every visible point; do not normalize familiar wording.'),
 ('teq230',230,(380,508,560,578),'Transcribe the final letter and all its points in תקדמך; distinguish vowel from any consonant dot.'),
 ('teq232',232,(910,1380,1080,1445),'Transcribe the final letter and all its points in תקדמך; distinguish vowel from any consonant dot.'),
 ('naar232',232,(670,1315,875,1380),'Transcribe the complete central word נערך, including every vowel and dot.'),
 ('mefal232',232,(970,1560,1160,1640),'Transcribe the complete opening word מפלטי, including every vowel and consonant dot.'),
 ('leqov242',242,(190,475,420,553),'Transcribe the complete central word לקוו, including all upper and lower points and letters.'),
 ('cue230full',230,(685,625,915,693),'Transcribe the second word הישועה only, including every printed point. Distinguish Rashi letter strokes from vowel marks.'),
 ('cue232full',232,(680,1380,905,1445),'Transcribe the complete small cue before וכו, including all printed points. Distinguish Rashi letter strokes from vowels.'),
 ('cue236full',236,(435,800,675,885),'Transcribe the second word הישועה only, including every printed point. Distinguish Rashi letter strokes from vowel marks.'),
 ('chatum230',230,(600,701,685,758),'Transcribe all letters of the central caption word, describing any uncertain letter shape.'),
]
manifest=[]
for name,n,box,q in jobs:
 with Image.open(f'/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages/s{n}.jpg')as im:
  im.load();crop=im.crop(box);crop.resize((crop.width*4,crop.height*4)).save(B/(name+'.png'))
 manifest.append({'name':name,'scan':n,'box':box,'question':q,'sha256':hashlib.sha256((B/(name+'.png')).read_bytes()).hexdigest()})
(B/'wave2_jobs.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
