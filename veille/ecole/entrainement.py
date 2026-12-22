# Entrainement : chaque hausse x chaque facon de vendre x chaque filtre d'achat. Appris 2018-2022, examen 2023-2026.
from examen import *
import numba as nb,itertools,time
X=np.load("cas.npy");B=C[:,btc].copy();ma=np.array([np.nanmean(B[max(0,t-19):t+1]) for t in range(T)]);sous=B<ma
ST=[10,15,20,30];TR=[0,10,15,20,30];TP=[0,10,20,30,50];HD=[7,14,30,60];BX=[0,1]
E=np.array(list(itertools.product(ST,TR,TP,HD,BX)),float);print("facons de vendre",len(E))
@nb.njit(parallel=True)
def simule(C,B,sous,ts,js,E):
    n=len(ts);R=np.empty((n,len(E)));RB=np.empty((n,len(E)));T=C.shape[0]
    for a in nb.prange(n):
        t,j=ts[a],js[a];p=C[t,j]
        for e in range(len(E)):
            st,tr,tp,hd,bx=E[e];haut=p;u=t;x=p
            while u<T-1 and u-t<hd:
                y=C[u+1,j]
                if np.isnan(y):break
                u+=1;x=y;haut=max(haut,x)
                if x<=p*(1-st/100):break
                if tr>0 and haut>p and x<=haut*(1-tr/100):break
                if tp>0 and x>=p*(1+tp/100):break
                if bx and sous[u]:break
            R[a,e]=100*(x/p*.988-1);RB[a,e]=100*(B[u]/B[t]*.988-1)
    return R,RB
cr=X[:,13]==0;X=X[cr&(X[:,0]<T-61)]
t0=time.time();R,RB=simule(C,B,sous,X[:,0].astype(np.int64),X[:,1].astype(np.int64),E)
tr=X[:,0]<idx(2023);te=~tr
F=list(itertools.product([-99,-10,0,10],[60,100,1e9],[15,25,40.1],[0,30,50]))
W=np.minimum(R,100);an=np.array([(DT.date(1970,1,1)+DT.timedelta(int(j0+t))).year for t in X[:,0]])
L=[];nt=0
for f in F:
    q=(X[:,8]>=f[0])&(X[:,6]<=f[1])&(X[:,5]<=f[2])&(X[:,15]>=f[3]);nt+=q.sum()*len(E)
    a,b=q&tr,q&te
    if a.sum()<150 or b.sum()<100:continue
    A,Bb=W[a].mean(0),W[b].mean(0);ys=np.array([W[q&(an==y)].mean(0) if (q&(an==y)).sum()>=10 else np.full(len(E),np.nan) for y in range(2018,2027)])
    for e in range(len(E)):L.append((A[e],Bb[e],(W[b][:,e]-RB[b][:,e]).mean(),(ys[:,e]>0).sum(),(~np.isnan(ys[:,e])).sum(),a.sum(),b.sum(),f,tuple(E[e]),np.round(ys[:,e],1)))
print(f"{len(L)} regles, {nt/1e6:.0f} millions d'operations simulees en {time.time()-t0:.0f} s")
A=np.array([l[0] for l in L]);Bb=np.array([l[1] for l in L]);print(f"lien entre note d'entrainement et note d'examen : {np.corrcoef(A,Bb)[0,1]:+.2f}")
print("gagnantes a l'entrainement %.0f %% ; a l'examen %.0f %% ; aux deux %.0f %%"%(100*(A>0).mean(),100*(Bb>0).mean(),100*((A>0)&(Bb>0)).mean()))
o=np.argsort(-A);print("les 100 meilleures a l'entrainement : moy train %+.1f, examen %+.1f, positives a l'examen %.0f %%"%(A[o[:100]].mean(),Bb[o[:100]].mean(),100*(Bb[o[:100]]>0).mean()))
for k in list(o[:4]):print(" train",[round(float(v),1) for v in L[k][:3]],L[k][3:7],"filtre",L[k][7],"vente",L[k][8],L[k][9])
base=[l for l in L if l[7]==(-99,1e9,40.1,0)]
print("== effet de chaque facon de vendre (tous les achats), moyenne train / examen")
for nom,i,vals in(("stop",0,ST),("suiveur",1,TR),("objectif",2,TP),("jours",3,HD),("sort si Bitcoin sous sa moyenne 20 j",4,BX)):
    print(f"  {nom}: "+"  ".join(f"{v}: {np.mean([l[0] for l in base if l[8][i]==v]):+.1f}/{np.mean([l[1] for l in base if l[8][i]==v]):+.1f}" for v in vals))
print("== effet de chaque filtre d'achat, train / examen")
for nom,i,vals in(("Bitcoin 30 j >=",0,[-99,-10,0,10]),("hausse 30 j <=",1,[60,100,1e9]),("hausse 7 j <=",2,[15,25,40.1]),("part de cryptos en forme >=",3,[0,30,50])):
    print(f"  {nom} "+"  ".join(f"{v:g}: {np.mean([l[0] for l in L if l[7][i]==v]):+.1f}/{np.mean([l[1] for l in L if l[7][i]==v]):+.1f}" for v in vals))
r=sorted(L,key=lambda l:-min(l[0],l[1]))[:4];print("== les plus stables (attention : l'examen a servi a les choisir)")
for l in r:print(" ",[round(float(v),1) for v in l[:3]],l[3:7],"filtre",l[7],"vente",l[8],l[9])
