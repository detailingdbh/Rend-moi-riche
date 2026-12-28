# Memecoins tires au hasard parmi TOUS ceux connus de CoinGecko (pas seulement les gagnants), 365 jours de prix.
# Achat possible seulement si le jeton s'echange assez ce jour-la et sur 7 jours. Prix en erreur corriges dans lire().
# `python3 memecoins.py telecharger 420` (environ une heure, limite de l'API), puis `python3 memecoins.py`. Dossier memes/.
import json,time,random,urllib.request,os,sys,glob,datetime as D
import numpy as np
def g(u):
    for i in range(6):
        h=D.datetime.now(D.timezone.utc)
        while h.hour%4==0 and 25<=h.minute<=36:time.sleep(20);h=D.datetime.now(D.timezone.utc)   # laisser la place a la veille automatique
        time.sleep(8.5)
        try:return json.load(urllib.request.urlopen(urllib.request.Request("https://api.coingecko.com/api/v3/"+u,headers={"User-Agent":"etude"}),timeout=30))
        except Exception:time.sleep(20*(i+1))
def telecharger(n):
    os.makedirs("memes",exist_ok=True)
    if not os.path.exists("memes/liste.json"):
        L=[]
        for p in range(1,25):
            r=g(f"coins/markets?vs_currency=usd&category=meme-token&order=market_cap_desc&per_page=250&page={p}")
            if not r:break
            L+=[(c["id"],c["symbol"],c["market_cap"],c["total_volume"],p) for c in r]
            if len(r)<250:break
        json.dump(L,open("memes/liste.json","w"))
    L=json.load(open("memes/liste.json"));random.seed(5);random.shuffle(L);print(len(L),"memecoins connus",flush=True)
    for c in [("bitcoin",)]+L[:n]:
        f=f"memes/{c[0]}.json"
        if os.path.exists(f):continue
        r=g(f"coins/{c[0]}/market_chart?vs_currency=usd&days=365&interval=daily")
        if r:json.dump({"p":r["prices"],"v":r["total_volumes"]},open(f,"w"))
def lire():
    F=[f for f in sorted(glob.glob("memes/*.json")) if "liste" not in f and "bitcoin" not in f];b=json.load(open("memes/bitcoin.json"))["p"];j1=int(b[-1][0]//864e5);n=366
    P=np.full((n,len(F)+1),np.nan);V=np.zeros((n,len(F)+1))
    for i,f in enumerate(F+["memes/bitcoin.json"]):
        d=json.load(open(f))
        for k,X in(("p",P),("v",V)):
            for t,x in d[k]:
                q=n-1-(j1-int(t//864e5))
                if 0<=q<n and x is not None:X[q,i]=x
    B=P[:,-1];P=P[:,:-1];rep=ab=0
    for i in range(len(F)):   # erreur de la source : certains jours, le prix est donne en bitcoins au lieu de dollars ; on le reconvertit
        with np.errstate(all="ignore"):
            for t in np.flatnonzero(P[:,i]>0):
                z=P[max(0,t-15):t+16,i];z=z[z>0];m=z.max()/1000;r=np.median(z[z>=m]);u=P[max(0,t-15):t,i];w=P[t+1:t+16,i]
                if (u>0).sum()>2 and not (u>=m).any() or (w>0).sum()>2 and not (w>=m).any():continue   # vrai changement de niveau, pas une erreur
                if P[t,i]<r/1000 and 1/3<P[t,i]*B[t]/r<3:P[t,i]*=B[t];rep+=1
        for t in np.flatnonzero(P[:,i]>0):   # prix aberrant : 10 fois plus haut ou plus bas que la semaine d'avant ET celle d'apres
            u=P[max(0,t-7):t,i];w=P[t+1:t+8,i];u=u[u>0];w=w[w>0]
            if len(u)>2 and len(w)>2:
                x,y=P[t,i]/np.median(u),P[t,i]/np.median(w)
                if min(x,y)>10 or max(x,y)<.1:P[t,i]=np.nan;ab+=1
    print(rep,"prix reconvertis de bitcoins en dollars,",ab,"prix aberrants enleves, sur",int((P>0).sum()))
    return P,V[:,:-1],B,F
def etude():
    P,V,B,F=lire();n,N=P.shape;deb=np.array([np.argmax(~np.isnan(P[:,i])) if (~np.isnan(P[:,i])).any() else n for i in range(N)])
    for i in range(N):   # prix manquant : le jeton ne s'echange plus, on garde le dernier prix connu
        for t in range(deb[i]+1,n):
            if np.isnan(P[t,i]):P[t,i]=P[t-1,i]
    P[P<=0]=np.nan;v7=np.array([V[max(0,t-6):t+1].mean(0) for t in range(n)]);print(N,"memecoins ; suivis toute l'annee :",int((deb<=1).sum()))
    a=P[-1,deb<=1]/P[1,deb<=1];a=a[~np.isnan(a)];print(f"100 EUR gardes un an : mediane {100*np.median(a):.0f} EUR, {100*(a>1).mean():.0f} % en gain, {100*(a<.1).mean():.0f} % ont perdu 90 % ou plus, x10 : {(a>=10).sum()}, x100 : {(a>=100).sum()}, meilleur x{a.max():.0f}")
    b30=np.full(n,np.nan);b30[30:]=100*(B[30:]/B[:-30]-1);print("jours avec Bitcoin >= +10 % :",int((b30>=10).sum()),"sur",n-30)
    for mini in(20e3,100e3,500e3):
        for h in(7,30):
            R={"tous":[],"les 8 plus forts (Meute)":[],"les 8 plus faibles":[],"8 plus forts, Bitcoin >= +10 %":[]}
            for t in range(30,n-h):
                u=np.flatnonzero((np.minimum(v7[t],V[t])>=mini)&(t-deb>=30)&~np.isnan(P[t])&~np.isnan(P[t-21]))
                if len(u)<16:continue
                m=P[t,u]/P[t-21,u]-1;x=100*(P[t+h,u]/P[t,u]*.96-1);x=np.nan_to_num(x,nan=-100.);o=np.argsort(-m);f=o[:8][m[o[:8]]>0]
                R["tous"]+=[x.mean()];R["les 8 plus faibles"]+=[x[o[-8:]].mean()]
                if len(f):
                    R["les 8 plus forts (Meute)"]+=[x[f].mean()]
                    if b30[t]>=10:R["8 plus forts, Bitcoin >= +10 %"]+=[x[f].mean()]
            print(f"-- volume >= {mini:.0f} $ par jour, {h} jours apres, 4 % de frais")
            for k,x in R.items():
                if x:print(f"   {k:34s} {len(x):4d} jours : moyenne {np.mean(x):+6.1f} %, mediane {np.median(x):+6.1f} %, en gain {100*np.mean(np.array(x)>0):3.0f} %")
if __name__=="__main__":telecharger(int(sys.argv[2])) if len(sys.argv)>2 else etude()
