# Le defi : 100 EUR en 2018 avec le vrai moteur du directeur, d'une traite jusqu'a fin 2026, puis annee par annee et sur tous les departs de 3 mois.
# Et le record de toutes les cryptos en 3 mois. `python3 defi.py [tirages] [perte]` ; perte = seuil de renvoi (-50 par defaut).
import sys,random,numpy as np
from multiprocessing import Pool
RR=int(sys.argv[1]) if len(sys.argv)>1 else 16;PM=int(sys.argv[2]) if len(sys.argv)>2 else -50;sys.argv=["x"]
import examen as e
e.d.PERTE_MAX=PM;A,B=max(e.idx(2018),100),e.T;EQ=("champion","meute","brandt")
def bloc(t0):return {t:e.marche(t,60) for t in range(t0,min(t0+90,B))}
def tirage(r):
    random.seed(3000+r);g={x for x in e.noms if random.random()<.6}|{"BTC"};MK={t:e.tirer(M0[t],g,f"{t}-{r}") for t in range(A,B)};s=A+r%7
    pf=e.jouer(s,B,EQ,True,MK)[1];an=[e.jouer(max(A,e.idx(y))+r%7,min(e.idx(y+1),B),EQ,True,MK)[1]["valeur"] for y in range(2018,2027)];o=[]
    for a in range(A+r%16*3,B-91,45):
        q,p,_,_=e.jouer(a,a+91,EQ,True,MK);o.append((a,p["valeur"],*(q[i]["valeur"]*3 for i in EQ)))
    return pf["valeur"],pf["valeur_btc"],an,o
if __name__=="__main__":
    C=e.C;x=np.arange(C.shape[0]);bon=0;v=[]
    for i in np.flatnonzero(e.ok):   # sans les dollars numeriques ni les jetons a levier
        for a in range(e.deb[i]+1,len(x)-1):
            if a<A or np.isnan(C[a,i]):continue
            f=C[a+1:a+91,i];f=f[~np.isnan(f)]
            if len(f):v.append((f.max()/C[a,i],str(e.noms[i]),str(e.J(a))[:10]))
    v.sort(reverse=True);m=np.array([z[0] for z in v]);rec={}
    for z in v:rec.setdefault(z[1],z)
    print(len(rec),"cryptos,",len(v),"departs. Meilleurs en 3 mois, en vendant au plus haut :",[(n,round(float(z[0])),z[2]) for n,z in list(rec.items())[:5]]);print({f"x{k}":f"1 sur {len(m)/max(1,(m>=k).sum()):.0f}" if (m>=k).any() else "jamais" for k in(2,10,50,100,2000)})
    M0={}
    with Pool(4) as p:
        for z in p.map(bloc,range(A,B,90),chunksize=1):M0.update(z)
    with Pool(4) as p:R=p.map(tirage,range(RR),chunksize=1)
    v=np.array([z[0] for z in R]);print(f"equipe, 9 ans d'une traite, renvoi a {PM} % : mediane {np.median(v):.0f} EUR (de {v.min():.0f} a {v.max():.0f}) ; Bitcoin garde {np.median([z[1] for z in R]):.0f}")
    print("par annee :",*(f"{2018+y}:{np.median([z[2][y] for z in R]):.0f}" for y in range(9)));o=np.array([y for z in R for y in z[3]]);r=o[:,0]>=e.idx(2023)
    for k,n in enumerate(("equipe",)+EQ,1):
        for q,z in(("9 ans",r|~r),("depuis 2023",r)):
            w=o[z,k];print(f"3 mois, {n:9s}{q:12s}: {len(w)} departs, {100*(w>100).mean():3.0f} % en gain, {100*(w<99).mean():3.0f} % en perte, mediane {np.median(w):.0f}, 9 sur 10 entre {np.percentile(w,5):.0f} et {np.percentile(w,95):.0f}, record {w.max():.0f} EUR")
