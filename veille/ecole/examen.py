# Examen : le VRAI moteur (directeur.passer), sur chaque annee, avec les 40 cryptos les plus echangees A CE MOMENT-LA
import sys,numpy as np,datetime as DT,re
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import directeur as d
from veille import cassure,ZONE
z=np.load("prix.npz");C,Q,noms,j0=z["C"],z["Q"],list(z["noms"]),int(z["j0"]);T,N=C.shape
base=[n.split("#")[0] for n in noms]
FIAT={"USDC","TUSD","BUSD","PAX","USDS","USDSB","USDP","DAI","FDUSD","UST","USTC","SUSD","EUR","GBP","AUD","TRY","BRL","AEUR","EURI","XUSD","USD1","USDE","BFUSD","USDQ","USDR","RLUSD","U","PAXG","XAUT","WBTC","WBETH","BETH","BNSOL","BTCB","BTCST","WSTETH"}
MEME={"DOGE","SHIB","PEPE","BONK","WIF","FLOKI","BOME","MEME","PEOPLE","NEIRO","TURBO","PNUT","ACT","DOGS","PENGU","TRUMP","1000SATS","1000CAT","1000CHEEMS","1MBABYDOGE","MUBARAK","BROCCOLI714","TST","GIGGLE","BANANAS31","SLERF","MYRO","NEIROETH","PUMP","HMSTR","CATI","WOJAK","MEW","POPCAT","MOODENG","FARTCOIN","GOAT","CHILLGUY"}-{"PUMP","HMSTR","CATI"}
btc=noms.index("BTC");FIAT|={"RWUSD","SPCXB"}
ACT=[b.endswith("B") and int(np.argmax(~np.isnan(C[:,i])))+j0>=20240 and b not in("SHIB",) for i,b in enumerate(base)]   # actions et fonds en jetons, listes depuis juin 2025
ok=np.array([b not in FIAT and not x for b,x in zip(base,ACT)]);meme=np.array([b in MEME for b in base])
cum=np.cumsum(np.vstack([np.zeros(N),Q]),0);vol=lambda t:(cum[t+1]-cum[max(0,t-29)])/30
J=lambda t:DT.datetime(1970,1,1,tzinfo=DT.timezone.utc)+DT.timedelta(days=j0+t)
idx=lambda a,m=1,j=1:(DT.date(a,m,j)-DT.date(1970,1,1)).days-j0
CL=[C[:,i].tolist() for i in range(N)];deb=[int(np.argmax(~np.isnan(C[:,i]))) for i in range(N)]
def marche(t,K=40):
    v=vol(t);v[~ok]=0;v[np.isnan(C[t])]=0;M=[]
    dispo=[i for i in np.argsort(-v) if v[i]>0 and t-deb[i]>=31]
    pris=[i for i in dispo if i!=btc][:K]
    for i in pris+[btc]:
        s=CL[i];x=s[t];w=s[t-7:t+1]
        if max(w)/min(w)<1.02 and i!=btc:continue
        f=lambda k:100*(x/s[t-k]-1)
        cs=cassure(s[max(deb[i],t-ZONE-1):t+1]) if not meme[i] else None
        M.append({"coin":noms[i],"nom":noms[i],"symbole":noms[i],"meme":bool(meme[i]),"jour":str(t),"usd":x,"h":f(1),"w":f(7),"m":f(30),"achetable":i!=btc,
                  "cassure":cs,"pos":(x-min(w))/((max(w)-min(w)) or 1),"ampl":100*(max(w)/min(w)-1)})
    return M
def jouer(a,b,emb=(),juger=True,MK=None):
    eq,pf=d.creer(CL[btc][a],J(a),emb);G={i:([],[]) for i in eq};dec=[]
    pos=lambda:{p["coin"] for x in eq.values() for p in x["positions"]}
    ix={n:i for i,n in enumerate(noms)}
    for t in range(a,b):
        M=(MK or {}).get(t) or marche(t)
        prix={c["coin"]:c["usd"] for c in M};prix["BTC"]=CL[btc][t];prix["bitcoin"]=CL[btc][t]
        for c in pos():
            if c not in prix:
                i=ix[c];x=CL[i][t];u=t
                while x!=x:u-=1;x=CL[i][u]        # jeton retire : dernier prix connu
                prix[c]=x
        av={i:x["termines"] for i,x in eq.items()};b30=100*(CL[btc][t]/CL[btc][t-30]-1);h=100*(CL[btc][t]/CL[btc][t-1]-1)
        dec+=d.passer(eq,pf,M,prix,b30,J(t),juger,h>-8)[1]
        for i,x in eq.items():
            k=x["termines"]-av[i]
            if k>0:G[i][0].extend(x["g20"][-k:]);G[i][1].extend(x["b20"][-k:])
    return eq,pf,G,dec
