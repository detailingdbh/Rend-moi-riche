"""Test en direct : que devient l'achat d'un memecoin qui explose, si on compte TOUS les memecoins pump.fun qui naissent, morts compris ?

Regles fixees le 31/12/2026, avant le premier resultat, les memes que explosions.py :
  explosion = x5 en une heure au plus avec 10 000 $ d'echanges en 15 minutes, dans les 6 premieres heures de vie, une seule par jeton ;
  achat 30 minutes apres (aussi 5 et 60), vente 24 h apres, 4 % de frais. Chiffre principal : achat a 30 minutes, x5.
`naissances.py noter MINUTES` : note chaque naissance (GeckoTerminal, une page toutes les 15 s).
`naissances.py trier`  : 6 a 24 h plus tard, garde ceux qui ont echange 5 000 $ ou plus depuis leur naissance ; les autres n'ont pas pu exploser.
`naissances.py prix`   : 31 h apres la naissance, lit les prix de 5 minutes, avant et apres le passage sur PumpSwap.
`naissances.py bilan`  : le resultat, avec le nombre total de naissances. Fichiers dans veille/travail/direct (ignore par git).
"""
import glob,json,os,re,sys,time,datetime as D,urllib.request,urllib.error
ICI=os.path.dirname(os.path.abspath(__file__));T=os.path.join(ICI,"..","travail","direct");GT="https://api.geckoterminal.com/api/v2/networks/solana/";DS="https://api.dexscreener.com/tokens/v1/solana/"
MINT=re.compile(r"[1-9A-HJ-NP-Za-km-z]{28,40}pump");POOL=re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}");H=3600
def lire(u,essais=6):
    for i in range(essais):
        h=D.datetime.now(D.timezone.utc)
        while h.hour%4==0 and 25<=h.minute<=35 and "gecko" in u:time.sleep(20);h=D.datetime.now(D.timezone.utc)   # laisser la place a la veille
        try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"etude","accept":"application/json"}),timeout=25))
        except urllib.error.HTTPError as e:
            if e.code not in(429,500,502,503,504):return None
            time.sleep(10*(i+1))
        except (OSError,ValueError):time.sleep(5)
def noter(minutes):
    os.makedirs(T,exist_ok=True);fin=time.time()+60*minutes;f=open(f"{T}/ne-{time.strftime('%m%d-%H%M',time.gmtime())}.tsv","a");vus=set();trous=n=0;tours=0
    while time.time()<fin:
        d0=time.time();nouveaux=[];recouvre=not vus
        for page in(1,2):
            for x in (lire(f"{GT}new_pools?page={page}",2) or {}).get("data") or []:
                a=x["attributes"];k=a["address"]
                if k in vus:recouvre=True;continue
                vus.add(k);m=x["relationships"]["base_token"]["data"]["id"][7:]
                if x["relationships"]["dex"]["data"]["id"]=="pump-fun" and MINT.fullmatch(m) and POOL.fullmatch(k):
                    nouveaux.append(f"{int(D.datetime.fromisoformat(a['pool_created_at'].replace('Z','+00:00')).timestamp())}\t{m}\t{k}\n")
            if recouvre:break
        trous+=not recouvre;n+=len(nouveaux);tours+=1;f.writelines(nouveaux);f.flush()
        if tours%40==0:print(time.strftime("%H:%M",time.gmtime()),n,"naissances,",trous,"trous sur",tours,flush=True)
        time.sleep(max(0,15-(time.time()-d0)))
    print("fini :",n,"naissances,",trous,"trous sur",tours,"lectures")
def naissances():
    N={}
    for f in sorted(glob.glob(T+"/ne-*.tsv")):
        for l in open(f):
            q=l.rstrip("\n").split("\t")
            if len(q)==3 and l.endswith("\n"):N.setdefault(q[1],(int(q[0]),q[2]))
    return N
def charge(n,vide):
    try:return json.load(open(f"{T}/{n}"))
    except FileNotFoundError:return vide
def range_(n,d):
    with open(f"{T}/{n}.tmp","w") as f:json.dump(d,f)
    os.replace(f"{T}/{n}.tmp",f"{T}/{n}")
def paires(L):
    R={}
    for p in lire(DS+",".join(L)) or []:R.setdefault(p["baseToken"]["address"],[]).append(p)
    return R
def trier():
    V=charge("tri.json",{});n=time.time();A=[m for m,(t,_) in naissances().items() if m not in V and 6*H<=n-t<=24*H]
    for i in range(0,len(A),30):
        R=paires(A[i:i+30])
        for m in A[i:i+30]:V[m]=round(sum((p.get("volume") or {}).get("h24") or 0 for p in R[m])) if m in R else -1
        time.sleep(.3)
    range_("tri.json",V);v=list(V.values());print(len(A),"tries maintenant ;",len(v),"au total,",sum(x>=5000 for x in v),"avec 5 000 $ ou plus,",sum(x<0 for x in v),"inconnus de DexScreener")
def bougies(pool,ne):
    d=lire(f"{GT}pools/{pool}/ohlcv/minute?aggregate=5&limit=1000&before_timestamp={ne+31*H}&currency=usd&token=base");time.sleep(7)
    return d["data"]["attributes"]["ohlcv_list"] if d else None
def prix():
    os.makedirs(T+"/p",exist_ok=True);N=naissances();V=charge("tri.json",{});n=time.time()
    A=[m for m,v in V.items() if v>=5000 and n-N[m][0]>=31.2*H and not os.path.exists(f"{T}/p/{m}.json")];print(len(A),"jetons a lire",flush=True)
    for i,m in enumerate(A):
        ne,pool=N[m];P=[pool];ps=sorted((p for p in paires([m]).get(m,[]) if p["dexId"]=="pumpswap"),key=lambda p:-((p.get("volume") or {}).get("h24") or 0)-((p.get("liquidity") or {}).get("usd") or 0))
        P+=[p["pairAddress"] for p in ps[:1] if POOL.fullmatch(p["pairAddress"]) and p["pairAddress"]!=pool];C={};ok=True
        for q in P:
            b=bougies(q,ne)
            if b is None:ok=False;continue
            for x in b:
                if x[0] not in C or x[5]>C[x[0]][5]:C[x[0]]=x
        if ok:range_(f"p/{m}.json",{"ne":ne,"pools":P,"c":[C[t] for t in sorted(C)]})
        if i%25==0:print(i,time.strftime("%H:%M",time.gmtime()),flush=True)
def bilan():
    from explosions import etude
    N=naissances();V=charge("tri.json",{});print(len(N),"naissances notees,",len(V),"triees,",sum(v>=5000 for v in V.values()),"avec 5 000 $ d'echanges ou plus")
    for f in(5,3):etude(T+"/p",f,31)
if __name__=="__main__":
    if sys.argv[1]=="noter":noter(float(sys.argv[2]))
    else:{"trier":trier,"prix":prix,"bilan":bilan}[sys.argv[1]]()
