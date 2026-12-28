# complete prix.npz : plus haut, plus bas, nombre d'echanges, part achetee par les presses (taker)
import zipfile,os,collections,numpy as np
from multiprocessing import Pool
Z="binance/zips/"
def lit(a):
    s,fs=a;o={}
    for f in fs:
        try:
            with zipfile.ZipFile(Z+f) as z:t=z.read(z.namelist()[0]).decode()
        except Exception:continue
        for l in t.splitlines():
            c=l.split(",")
            if len(c)<11 or not c[0].isdigit():continue
            k=int(c[0]);q=float(c[7]);o[k//(86400000000 if k>10**14 else 86400000)]=(float(c[2]),float(c[3]),float(c[8]),float(c[10])/q if q else .5,float(c[1]))
    return s,o
if __name__=="__main__":
    F=collections.defaultdict(list)
    for f in sorted(os.listdir(Z)):F[f.split("-1d-")[0][:-4]].append(f)
    with Pool(4) as p:S=dict(p.imap_unordered(lit,F.items(),chunksize=8))
    z=np.load("prix.npz");C=z["C"];noms=list(z["noms"]);j0=int(z["j0"]);X=[np.full(C.shape,np.nan,np.float64) for _ in range(5)]
    for i,n in enumerate(noms):
        o=S[n.split("#")[0]]
        for t in np.flatnonzero(~np.isnan(C[:,i])):
            v=o.get(j0+int(t))
            if v:
                for k in range(5):X[k][t,i]=v[k]
    np.savez_compressed("plus.npz",H=X[0],L=X[1],NB=X[2],TK=X[3],O=X[4]);print("ok",[int((~np.isnan(x)).sum()) for x in X],int((~np.isnan(C)).sum()))
