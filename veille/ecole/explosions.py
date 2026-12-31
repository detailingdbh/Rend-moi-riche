# Acheter un memecoin Solana APRES le debut de son explosion : que reste-t-il ? Prix toutes les 5 minutes, 82 premieres heures de vie.
# `python3 explosions.py DOSSIER` ; un fichier JSON par jeton : {"ne": creation (s), "c": [[heure, ouverture, haut, bas, fin, volume $], ...]}.
# Explosion : prix multiplie par 5 (ou 3) en une heure au plus, avec 10 000 $ d'echanges en 15 minutes. Seul le passe est regarde ; une seule par jeton.
import glob,json,sys
import numpy as np
FRAIS=.96;JOUR=288
def serie(c):
    t0=c[0][0];n=(c[-1][0]-t0)//300+1;p=np.full(n,np.nan);v=np.zeros(n)
    for x in c:i=(x[0]-t0)//300;p[i]=x[4];v[i]=x[5]
    for i in range(1,n):
        if np.isnan(p[i]):p[i]=p[i-1]
    return p,v,c[0][1]
def depart(p,v,o,fois):
    for t in range(len(p)):
        b=np.min(p[max(0,t-12):t+1]);b=min(b,o) if t<=12 else b
        if b>0 and p[t]/b>=fois and v[max(0,t-2):t+1].sum()>=1e4:return t
def etude(dossier,fois=5,fenetre=82):
    F=sorted(glob.glob(dossier+"/*.json"));R={1:[],6:[],12:[]};lus=vus=exp=0
    for f in F:
        d=json.load(open(f));c=[x for x in d["c"] or [] if x[4] and x[4]>0];lus+=1
        if len(c)<3:continue
        vus+=1;p,v,o=serie(c);t=depart(p,v,o,fois)
        if t is None or c[0][0]+(t+12+JOUR)*300>d["ne"]+fenetre*3600:continue
        exp+=1;p=np.concatenate([p,np.full(JOUR+13,p[-1])])   # plus aucun echange : dernier prix connu
        for k in R:
            e=p[t+k];s=p[t+k+1:t+k+1+JOUR]/e;q=np.flatnonzero((s>=2)|(s<=.5))
            R[k].append((s[11],s[-1],s[q[0]] if len(q) else s[-1],s.max(),bool(v[t+k-1:t+k+1].sum()>0) if t+k+1<=len(v) else False,d.get("sym","")))
    print(f"{lus} jetons lus, {vus} avec des prix, {exp} explosions x{fois}")
    for k,L in R.items():
        if not L:continue
        a=np.array([x[:4] for x in L],float);w=lambda i:100*a[:,i]*FRAIS
        print(f"-- achat {5*k} minutes apres : 100 EUR deviennent (mediane | moyenne | moyenne sans les 5 meilleurs | part en gain)")
        for i,n in enumerate(("vendu 1 h apres","vendu 24 h apres","vendu a x2 ou a -50 %")):print(f"   {n:24s} {np.median(w(i)):6.0f} | {w(i).mean():6.0f} | {np.sort(w(i))[:-5].mean():6.0f} | {100*(w(i)>100).mean():3.0f} %")
        g=np.random.default_rng(1).choice(w(1),(20000,10)).mean(1);print(f"   10 achats de 10 EUR vendus 24 h apres : {np.median(g):.0f} EUR au milieu, {100*(g>100).mean():.0f} % finissent en gain ; x42 ou plus au meilleur moment : {(a[:,3]>=42).sum()} sur {len(a)}")
        print(f"   au mieux en 24 h : x2 pour {100*(a[:,3]>=2).mean():.0f} %, x5 pour {100*(a[:,3]>=5).mean():.0f} %, x10 pour {100*(a[:,3]>=10).mean():.0f} % ; ont perdu 90 % en 24 h : {100*(a[:,1]<=.1).mean():.0f} % ; sans aucun echange a l'achat : {sum(not x[4] for x in L)}")
    return R
if __name__=="__main__":
    for f in(5,3):etude(sys.argv[1],f)
