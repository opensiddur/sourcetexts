from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
import json
root=Path('/tmp/yk-day/pesuqei_s26_s57')
rects={26:(195,98,1116,2017),28:(193,97,1094,1955),30:(193,97,1031,1855),32:(192,96,1034,1860),34:(194,98,1034,1879),36:(195,98,1021,1864),38:(195,97,1122,2025),40:(192,99,1034,1852)}
def get(n):
 x,y,w,h=rects[n];im=Image.open(f'/tmp/yk-day/cache/marmorstein_yom_kippur_day/pages/s{n}.jpg');a=np.asarray(im.convert('L'))[y:y+h,x:x+w]<130
 rows=a.sum(axis=1)
 from scipy.signal import find_peaks
 peaks,_=find_peaks(ndi.gaussian_filter1d(rows.astype(float),4),distance=33,prominence=22)
 out=[]
 for j,p in enumerate(peaks):
  if j and p-peaks[j-1]<45 and rows[p]<rows[peaks[j-1]]*.3:continue
  ends=p+np.argmin(ndi.gaussian_filter1d(rows.astype(float),1)[p:min(p+64,peaks[j+1] if j<len(peaks)-1 else len(rows))])
  out.append((int(p),int(ends)))
 return im,a,out
if __name__=='__main__':
 for n in rects:
  im,a,p=get(n); print(n,p)
