from fine_detect_lines import *
import re, unicodedata
from collections import Counter
ends={
26:"הוא ועושה הארץ משלם וקים שמו העולם עמו ועבדיו אלהינו ונשבחך מלכנו משבח אתה בתשבחות עלילתיו בשם בקשו ומשפטי יי דבר ושבועתו",
28:"עולם בהיותכם גוי ויוכח תרעו ספרו יי אלהי עז כבוד השתחוו תבל יי אז הודו ישענו להשתבח העולם אלהינו אלהינו יכפר חמתו תמיד עז",
30:"אלהים ברוך שפט עמך יעקב המלך נחלתך עזרנו בטחנו חסדך חסדך פיך אלהיו ליי עלי אל ולילה קולם אהל ארח נסתר יהוה לב טהורה",
32:"הנחמדים עבדך מנסתרות איתם לפניך וגאלי אבימלך וילך בפי וישמחו יחדו הצילני יחפרו הושיעו ויחלצם בו ליראיו טוב אלמדכם טוב מרמה ורדפהו שועתם זכרם",
34:"הצילם יושיע יהוה נשברה יאשמו בו אתה ארץ עד בעיניך שנה לערב שתה פנו בהם עמל וכיראתך חכמה בבקר כימות פעלך עלינו כוננהו ליהוה",
36:"מפח כנפיו מחץ צהרים רק יהוה ונגע בכל על חשק עמו אשביעהו בישועתי יהוה הללויה לו יהוה בשמים הארץ שהכה ומפתים גוים ולעוג נחלה",
38:"זכרך עצבי ידברו אין בטח ברכו ברכו הללויה",
40:""
}
# Raw words split at maqaf, preserving meteg at original host.
spec=json.loads((root/'primary.json').read_text());d={n:[] for n in ends}
for u in spec['units']:
 for s in u['languages']['he']:
  for f in s['fragments']:
   n=int(f['scan'][1:])
   if n in d:d[n]+=re.findall(r'[\u05b0-\u05bd\u05bf\u05c1-\u05c7\u05d0-\u05ea\u034f]+',f['text'])
bare=lambda w:''.join(c for c in w if 'א'<=c<='ת')
def tokens(n):
 t=d[n];words=[bare(w) for w in t];endlist=ends[n].split()
 if n==38:endlist+=['חסדו']*16
 if n==40:endlist=['חסדו']*10+'הודו חדש מעשהו הארץ כנס כל ויהי מחשבות ודר לו ממכון לבם חיל וברב'.split()
 lines=[];pos=0
 for end in endlist:
  try:k=words.index(end,pos)+1
  except ValueError:raise
  try:
   repeats={(30,10):1,(30,22):1,(36,9):1,(36,13):1,(36,14):1,(38,6):1,(38,7):1}
   for repeat in range(repeats.get((n,len(lines)+1),0)):k=words.index(end,k)+1
  except ValueError:print('bad',n,end,words[pos:]);break
  lines.append(t[pos:k]);pos=k
 if pos<len(t):print('remainder',n,words[pos:])
 return lines
def detected(n):
 im,a,rows=get(n);x,y,w,h=rects[n]
 if n==26:rows=[r for r in rows if r[0]!=405]
 data=[]
 for j,(p,e) in enumerate(rows[1:]):
  start=p-24;bottom=(rows[j+2][0]-22 if j+2<len(rows) else h)
  mask=a[start:bottom];lab,num=ndi.label(mask,np.ones((3,3)));components=ndi.find_objects(lab)
  valid=[]
  for sl in components:
   yy,xx=sl; hh,ww=yy.stop-yy.start,xx.stop-xx.start
   if 7<=hh<=19 and 1<=ww<=7 and hh/ww>=1.64 and yy.start+start>p+16 and mask[sl].sum()/(hh*ww)>.60:
    valid.append((xx.start,yy.start+start,ww,hh))
  data.append((p,valid))
 return data
if __name__=='__main__':
 for n in ends:
  ll=tokens(n);det=detected(n);print('\n',n,len(ll),len(det))
  for i,(line,(p,found)) in enumerate(zip(ll,det),1):
   want=sum(w.count('ֽ') for w in line)
   if want!=len(found):print(i,'expected',want,'detected',len(found),'words',' '.join(line),'x',[x for x,*_ in found])
