# zips quotidiens -> matrices cloture / volume en $ ; une serie coupee (jeton retire puis remplace) devient deux jetons distincts
import zipfile,os,collections,numpy as np
Z="binance/zips/";S=collections.defaultdict(dict);bad=0
for f in sorted(os.listdir(Z)):
    try:
        with zipfile.ZipFile(Z+f) as z:t=z.read(z.namelist()[0]).decode()
    except Exception:bad+=1;continue
    s=f.split("-1d-")[0][:-4]
    for l in t.splitlines():
        c=l.split(",")
        if len(c)<8 or not c[0].isdigit():continue
        o=int(c[0]);j=o//(86400000000 if o>10**14 else 86400000);S[s][j]=(float(c[4]),float(c[7]))
j0=min(min(v) for v in S.values());j1=max(max(v) for v in S.values());noms=[];cols=[]
for s,v in sorted(S.items()):
    js=sorted(v);coupes=[0]+[i for i in range(1,len(js)) if js[i]-js[i-1]>3]+[len(js)]
    for k,(a,b) in enumerate(zip(coupes,coupes[1:])):
        if b-a<40:continue
        noms.append(s if k==0 else f"{s}#{k+1}");cols.append({j:v[j] for j in js[a:b]})
T=j1-j0+1;C=np.full((T,len(noms)),np.nan);Q=np.zeros((T,len(noms)))
for i,v in enumerate(cols):
    d=None
    for j in range(min(v),max(v)+1):
        if j in v:d=v[j][0];Q[j-j0,i]=v[j][1]
        C[j-j0,i]=d
np.savez_compressed("prix.npz",C=C,Q=Q,noms=np.array(noms),j0=j0)
fin=[n for i,n in enumerate(noms) if np.isnan(C[-1,i])]
import datetime as D
print("illisibles",bad,"jours",T,D.date(1970,1,1)+D.timedelta(j0),"->",D.date(1970,1,1)+D.timedelta(j1),"jetons",len(noms),"disparus depuis",len(fin),fin[:12])
