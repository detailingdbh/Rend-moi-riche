# Concours d'embauche : garder les K cryptos les plus fortes sur n jours, seulement si Bitcoin est en forme. 1 800 candidats, 80 tirages, gains remis en jeu.
# Choix sur 2018-2022 seulement, examen 2023-2026. `python3 concours.py` : environ 3 minutes sur 4 coeurs. Resultats dans concours.npy (non garde dans git).
import itertools
from outils import *
n_=(7,14,21,30,60,90);k_=(1,2,3,5,8);m_=(0,5,10,15,20);p_=(1,3,7,14);UN={"cryptos":UC,"memes":UM,"tout":UC|UM};U=tuple(UN);NMAX=70
def listes(u):
    L=np.full((T,NMAX),-1,np.int32)
    for t in range(ts0,T):
        x=np.flatnonzero(u[t])[:NMAX];L[t,:len(x)]=x
    return L
@nb.njit(cache=True)
def un(L,M,S,D,met,K,sain,t0,t1,garde,ph,f,pas=7):
    v=1.
    cash=1.;pos=np.full(K,-1);q=np.zeros(K);haut=1.;dd=0.
    for t in range(t0,t1):
        if (t+ph)%pas==0:
            best=np.full(K,-1);bm=np.full(K,-9.)
            if met[t]:
                for j in range(L.shape[1]):
                    i=L[t,j]
                    if i<0:break
                    if not garde[i] or (sain and not S[t,i]):continue
                    m=M[t,i]
                    if m<=0:continue
                    k=K-1
                    if m<=bm[k]:continue
                    while k>0 and m>bm[k-1]:bm[k]=bm[k-1];best[k]=best[k-1];k-=1
                    bm[k]=m;best[k]=i
            for k in range(K):
                if pos[k]>=0:
                    g=False
                    for x in best:
                        if x==pos[k]:g=True
                    if not g:cash+=q[k]*D[t,pos[k]]*(1-f);pos[k]=-1;q[k]=0
            for x in best:
                if x<0:continue
                la=False
                for k in range(K):
                    if pos[k]==x:la=True
                if la:continue
                lib=0;p=-1
                for k in range(K):
                    if pos[k]<0:lib+=1;p=k
                if lib==0:break
                m=cash/lib;cash-=m;pos[p]=x;q[p]=m*(1-f)/D[t,x]
        v=cash
        for k in range(K):
            if pos[k]>=0:v+=q[k]*D[t,pos[k]]*(1-f)
        haut=max(haut,v);dd=max(dd,1-v/haut)
    return v,dd
@nb.njit(parallel=True,cache=True)
def sim(L,M,S,D,met,K,sain,t0,t1,garde,phase,f,pas=7):
    R=garde.shape[0];V=np.ones(R);DDm=np.zeros(R)
    for r in nb.prange(R):
        a,b=un(L,M,S,D,met,K,sain,t0,t1,garde[r],phase[r],f,pas);V[r]=a;DDm[r]=b
    return V,DDm
if __name__=="__main__":
    rng=np.random.default_rng(7);R=80;G=rng.random((R,N))<.6;G[:,btc]=True;ph=rng.integers(0,28,R);sain=np.nan_to_num(C>ma[50]).astype(np.bool_)
    mo={n:np.vstack([np.full((n,N),-9.),np.nan_to_num(C[n:]/C[:-n]-1,nan=-9.)]) for n in n_};bb=np.nan_to_num(b30,nan=-99.);O=np.zeros((3,6,5,5,4,9,R),np.float32)
    for (a,u),(i,n),(j,K),(k,m),(l,pas),y in itertools.product(enumerate(UN),enumerate(n_),enumerate(k_),enumerate(m_),enumerate(p_),range(9)):
        if (i,j,k,l,y)==(0,0,0,0,0):L=listes(UN[u])
        O[a,i,j,k,l,y]=sim(L,mo[n],sain,dern,bb>=m,K,False,max(ts0,idx(2018+y)),min(idx(2019+y)+1,T),G,ph,.006,pas)[0]
    np.save("concours.npy",O);LO=np.log(np.maximum(O,1e-6))   # marche, force, lignes, Bitcoin, rythme, annee, tirage
    nom=lambda c:f"{U[c[0]]:8s} force {n_[c[1]]:2d} j, {k_[c[2]]} lignes, Bitcoin>=+{m_[c[3]]}%, tous les {p_[c[4]]} j"
    med=lambda c,y:np.exp(np.median(LO[c][list(y)].sum(0)))*100
    B=[100*dern[min(idx(a+1),T-1),btc]/dern[max(ts0,idx(a)),btc] for a in range(2018,2027)]
    def note(ys):   # note d'entrainement lissee : moyenne avec les voisins, pour ne pas choisir un coup de chance
        S=np.median(LO[...,ys,:].sum(-2),-1);R=np.zeros_like(S);W=np.zeros_like(S)
        for d in itertools.product((0,),(-1,0,1),(-1,0,1),(-1,0,1),(-1,0,1)):
            sl=[];st=[]
            for a,(q,L) in enumerate(zip(d,S.shape)):
                sl.append(slice(max(0,q),L+min(0,q)));st.append(slice(max(0,-q),L-max(0,q)))
            R[tuple(st)]+=S[tuple(sl)];W[tuple(st)]+=1
        return S,R/W
    S,L=note([0,1,2,3,4])
    print("total essais 9 ans :",O[...,0,:].size,"; atteignent 200 000 :",int((LO.sum(-2)>=np.log(2000)).sum()),"; candidats concernes",int(((LO.sum(-2)>=np.log(2000)).sum(-1)>0).sum()))
    for t,Z in(("SANS lissage",S),("AVEC lissage",L)):
        print("== choisis sur 2018-22",t)
        for u in range(3):
            for i in np.argsort(-Z[u].ravel())[:4]:
                c=(u,)+np.unravel_index(i,Z[u].shape);tir=np.exp(LO[c].sum(0))*100
                print(f"{nom(c)} | 18-22 {med(c,range(5)):7.0f} | 23-26 {med(c,range(5,9)):5.0f} | 9 ans {np.median(tir):7.0f} max {tir.max():9.0f} | "+" ".join(f"{100*np.median(O[c][y]):4.0f}" for y in range(9)))
    print("== le directeur embauche chaque 1er janvier le meilleur du passe (annees connues seulement)")
    for nomu,sel in(("cryptos",[0]),("memes",[1]),("cryptos ou memes",[0,1]),("les trois",[0,1,2])):
        for li in(False,True):
            v=np.zeros(80);det=[]
            for y in range(2,9):
                Z=note(list(range(y)))[int(li)];c=max(((u,)+np.unravel_index(np.argmax(Z[u]),Z[u].shape) for u in sel),key=lambda c:Z[c]);v+=LO[c][y];det.append(f"{2018+y}:{100*np.median(O[c][y]):.0f}")
            v2=0
            print(f"{nomu:17s} lissage={li!s:5s} 2020-26 : 100 -> {100*np.exp(np.median(v)):.0f} |",*det)
    print("Bitcoin garde 2020-26 :",round(100*np.prod(np.array(B[2:])/100)),"; 2023-26",round(100*np.prod(np.array(B[5:])/100)))
    print("== effet moyen de chaque reglage : mediane des candidats 18-22 / 23-26")
    E=np.median(LO[...,5:,:].sum(-2),-1)
