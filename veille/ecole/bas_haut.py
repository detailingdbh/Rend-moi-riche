# Acheter bas, revendre haut : toutes les facons d'acheter un creux x toutes les facons de revendre. Appris 2018-2022, examen 2023-2026.
from outils import *
pos={n:(C-mn[n])/np.where(mx[n]>mn[n],mx[n]-mn[n],np.nan) for n in(7,30,90)};reb=100*(C/mn[7]-1);ql=Q/v30
TP=[0,10,20,30,50,100,-7,-30,-90];ST=[0,10,20,30];HD=[7,14,30,60,90];E=np.array(list(itertools.product(TP,ST,HD)),float)
@nb.njit(parallel=True,fastmath=False)
def simule(C,mx7,mx30,mx90,ts,js,E):
    n=len(ts);R=np.empty((n,len(E)),np.float32);DU=np.empty((n,len(E)),np.float32);T=C.shape[0]
    for a in nb.prange(n):
        t,j=ts[a],js[a];p=C[t,j]
        for e in range(len(E)):
            tp,st,hd=E[e];but=1e300
            if tp>0:but=p*(1+tp/100)
            elif tp==-7:but=mx7[t,j]*.97
            elif tp==-30:but=mx30[t,j]*.97
            elif tp==-90:but=mx90[t,j]*.97
            u=t;x=p
            while u<T-1 and u-t<hd:
                y=C[u+1,j]
                if np.isnan(y):break
                u+=1;x=y
                if x>=but or (st>0 and x<=p*(1-st/100)):break
            R[a,e]=min(100*(x/p*.988-1),300);DU[a,e]=u-t
    return R,DU
@nb.njit(parallel=True)
def note(R,M,per):   # moyenne et part gagnante par filtre, vente et periode
    F,n=M.shape;K=R.shape[1];S=np.zeros((F,2,K));G=np.zeros((F,2,K));Z=np.zeros((F,2))
    for f in nb.prange(F):
        for a in range(n):
            if M[f,a]:
                p=per[a];Z[f,p]+=1
                for e in range(K):S[f,p,e]+=R[a,e];G[f,p,e]+=R[a,e]>0
    return S,G,Z
def etude(nom,U,mini):
    t0=time.time();U=U.copy();U[:ts0]=False;U[T-91:]=False;ts,js=np.nonzero(U);R,DU=simule(C,mx[7],mx[30],mx[90],ts,js,E);per=(an[ts]>=2023).astype(np.int64)
    g=lambda X:X[ts,js]
    Z=[("toutes",np.ones(len(ts),bool))]+[(f"bas {int(100*q)} % de {n} j, creux >= {d_} %",(g(pos[n])<=q)&(100*(g(C)/g(mx[n])-1)<=-d_)) for n in(7,30,90) for q in(.05,.1,.2) for d_ in(10,20,30,50,70)]+[(f"rebond de {r} % depuis le bas de 7 j, creux 90 j >= {d_} %",(g(reb)>=r)&(g(reb)<2.5*r)&(100*(g(C)/g(mx[90])-1)<=-d_)) for r in(3,5,10,15) for d_ in(10,20,30,50,70)]
    BF=[-99,-10,0,10];VF=[("",np.ones(len(ts),bool)),("volume calme",g(ql)<.7),("volume x2",g(ql)>=2)];TF=[("",np.ones(len(ts),bool)),("au-dessus moy. 200 j",g(C)>g(ma[200])),("sous moy. 200 j",g(C)<g(ma[200]))]
    nf=[];M=[]
    for (a,x),b,(v,y),(c,w) in itertools.product(Z,BF,VF,TF):nf.append((a,b,v,c));M.append(x&(b30[ts]>=b)&y&w)
    M=np.array(M);Sx,G,Zc=note(R,M,per);k=(Zc[:,0]>=mini)&(Zc[:,1]>=mini)
    with np.errstate(all="ignore"):mo=Sx/Zc[:,:,None];ga=G/Zc[:,:,None]
    creux=np.array([f[0]!="toutes" for f in nf]);q=k&creux;A,Bx=mo[q,0].ravel(),mo[q,1].ravel()
    print(f"== {nom} : {len(ts)} departs, {q.sum()*len(E)} regles, {(Zc[q].sum()*len(E))/1e6:.0f} millions d'operations, {time.time()-t0:.0f} s")
    print(f"gagnent a l'entrainement {100*(A>0).mean():.0f} %, a l'examen {100*(Bx>0).mean():.0f} %, aux deux {100*((A>0)&(Bx>0)).mean():.0f} %")
    o=np.argsort(-A)[:100];print(f"les 100 meilleures : entrainement {A[o].mean():+.1f} %, examen {Bx[o].mean():+.1f} %, encore gagnantes {100*(Bx[o]>0).mean():.0f} %")
    i0=0;print("repere, acheter n'importe quand, garder 30 j :",[round(float(mo[i0,p,list(map(tuple,E)).index((0,0,30))]),1) for p in(0,1)])
    ref=lambda f,e:[round(float(mo[f,p,e]),1) for p in(0,1)]
    print("effet du filtre Bitcoin (moyenne sur toutes les regles de creux), entrainement / examen :","  ".join(f">={b}: {np.nanmean(mo[[i for i in np.flatnonzero(q) if nf[i][1]==b],0]):+.1f}/{np.nanmean(mo[[i for i in np.flatnonzero(q) if nf[i][1]==b],1]):+.1f}" for b in BF if any(nf[i][1]==b for i in np.flatnonzero(q))))
    print("meme chose SANS exiger de creux :","  ".join(f">={b}: {mo[nf.index(('toutes',b,'','')),0].mean():+.1f}/{mo[nf.index(('toutes',b,'','')),1].mean():+.1f}" for b in BF))
    for t_,i,vals in(("revendre a",0,TP),("limite de perte",1,ST),("jours max",2,HD)):print(t_,"  ".join(f"{v}: {np.nanmean(mo[q,0][:,E[:,i]==v]):+.1f}/{np.nanmean(mo[q,1][:,E[:,i]==v]):+.1f} ({100*np.nanmean(ga[q,1][:,E[:,i]==v]):.0f}% gagn.)" for v in vals))
    idx_=np.argwhere(q)[:,0];w=np.minimum(A,Bx);print("les plus stables (choisies EN VOYANT l'examen) :")
    vu=set()
    for r in np.argsort(-w):
        f=idx_[r//len(E)];e=r%len(E)
        if nf[f] in vu:continue
        vu.add(nf[f]);ys=[(y,R[M[f]&(an[ts]==y),e]) for y in range(2018,2027)]
        print("  ",ref(f,e),"gagn.",[int(100*ga[f,p,e]) for p in(0,1)],[int(x) for x in Zc[f]],nf[f],"but/limite/jours",E[e].astype(int).tolist(),[f"{y%100}:{x.mean():+.0f}({len(x)})" for y,x in ys if len(x)])
        if len(vu)==5:break
    return
etude("CRYPTOS",UC,200);etude("MEMECOINS",UM,100)
