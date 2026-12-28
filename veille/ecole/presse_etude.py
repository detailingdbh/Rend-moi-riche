# Internet aide-t-il ? Articles de presse et de blogs (GDELT) contre hausse des 7 et 30 jours suivants, puis 4 filtres pour Champion et Meute. Entrainement 2018-2022, examen 2023-2026.
from outils import *
import json,glob
from concours import sim,listes
S=np.zeros((T,N),np.float32);TOT=np.zeros(T);CRY=np.zeros(T);REL=np.zeros(T);ix={n:i for i,n in enumerate(noms)};suivi=set()
import presse
for f in glob.glob("presse/20*.json"):
    for j,rel,n,c,d in [json.load(open(f))]:
        t=(DT.date(int(j[:4]),int(j[4:6]),int(j[6:]))-DT.date(1970,1,1)).days-j0
        if not 0<=t<T:continue
        TOT[t],CRY[t],REL[t]=n,c,rel
        for k,v in d.items():
            for q in(k,k+"#2"):
                if q in ix:S[t,ix[q]]=v
cv=np.zeros(N,bool)
for k in presse.NOMS:
    for q in(k,k+"#2"):
        if q in ix:cv[ix[q]]=True
som=lambda X,n:np.vstack([np.zeros((n-1,)+X.shape[1:]),np.cumsum(np.vstack([np.zeros((1,)+X.shape[1:]),X]),0)[n:]-np.cumsum(np.vstack([np.zeros((1,)+X.shape[1:]),X]),0)[:-n]]) if X.ndim==2 else np.convolve(X,np.ones(n))[:len(X)]
s7,s28=som(S,7),som(S,35);c7,c28=som(CRY,7),som(CRY,35);r7=som(REL,7)
bon=(r7>=3)&(c7>30)
part=s7/np.maximum(c7,1)[:,None];av=(s28-s7)/np.maximum(c28-c7,1)[:,None];BZ=np.log((part*1e3+1)/(av*1e3+1));BZ[:ts0+35]=np.nan
if __name__=="__main__":
    print("jours avec presse :",int(bon.sum()),"; articles lus",int(TOT.sum()),"; sur la crypto",int(CRY.sum()))
    for nomu,U0 in(("CRYPTOS",UC),("MEMECOINS",UM)):
        U=U0&cv[None,:]&bon[:,None];U[:ts0+35]=False
        for h in(7,30):
            A=apres(h);X=np.minimum(A,300)
            Mj=np.nanmean(np.where(U,X,np.nan),1,keepdims=True);E=X-Mj    # ecart a la moyenne du jour : la meteo generale est retiree
            print(f"== {nomu}, {h} jours apres")
            def l(n,q):
                o=f"{n:46s}"
                for p in(an<2023,an>=2023):
                    z=q&U&p[:,None]&~np.isnan(A);k=z.sum();o+=f"| {k:6d} cas {100*(A[z]>0).mean() if k else 0:3.0f} % gagn. moy {X[z].mean() if k else 0:+5.1f} mediane {np.median(A[z]) if k else 0:+5.1f} ecart {E[z].mean() if k else 0:+5.1f} "
                print(o)
            l("toutes",np.ones_like(U));l("personne n'en parle (0 article en 7 j)",s7==0);l("on en parle un peu (1 a 4)",(s7>0)&(s7<5));l("on en parle beaucoup (20 et +)",s7>=20)
            l("ca s'emballe : 3 fois plus que d'habitude",(BZ>np.log(3))&(s7>=5));l("ca se calme : 3 fois moins",(BZ<-np.log(3))&(s28-s7>=10))
            l("s'emballe ET prix en hausse (7 j)",(BZ>np.log(3))&(s7>=5)&np.nan_to_num(np.vstack([np.zeros((7,N),bool),C[7:]>1.05*C[:-7]])).astype(bool))
            l("s'emballe ET Bitcoin >= +10 %",(BZ>np.log(3))&(s7>=5)&(np.nan_to_num(b30)>=10)[:,None])
    rng=np.random.default_rng(7);R=400;G=rng.random((R,N))<.6;G[:,btc]=True;ph=rng.integers(0,28,R);sain=np.ones((T,N),bool);bb=np.nan_to_num(b30,nan=-99.)>=10
    m21=np.vstack([np.full((21,N),-9.),np.nan_to_num(C[21:]/C[:-21]-1,nan=-9.)]);h7=np.vstack([np.zeros((7,N),bool),np.nan_to_num(C[7:]/C[:-7])>1.05]);bz=np.nan_to_num(BZ);ok_=bon[:,None]
    F={"sans la presse":np.zeros((T,N),bool),"evite si ca s'emballe":ok_&(bz>np.log(3))&(s7>=5),"evite si ca s'emballe et prix en hausse":ok_&(bz>np.log(3))&(s7>=5)&h7,"evite si on en parle beaucoup":ok_&(s7>=20),"evite ce dont personne ne parle":ok_&cv[None,:]&(s7==0)}
    for n,U in(("Champion",UC),("Meute",UM)):
        L=listes(U)
        for k,f in F.items():
            M=np.where(f,-9.,m21);o=[]
            for a,b in((max(ts0,idx(2018)),idx(2023)),(idx(2023),T)):
                v=100*sim(L,M,sain,dern,bb,8,False,a,b,G,ph,.006,7)[0];o.append(f"{np.median(v):6.0f} ({np.percentile(v,10):.0f} a {np.percentile(v,90):.0f})")
            print(f"{n:9s}{k:42s} 2018-22 : {o[0]:24s} 2023-26 : {o[1]}")
