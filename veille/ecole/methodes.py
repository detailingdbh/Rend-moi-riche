# Les profs : regles publiques ecrites AVANT le test, une seule version chacun, puis le meme examen que les autres
from outils import *
t0=time.time();hier=lambda X,k=1:np.vstack([np.full((k,N),np.nan),X[:-k]])
ma|={n:roul(C,n,np.mean) for n in(5,150)};hx={n:hier(roul(C,n,np.max)) for n in(20,55)};lx={n:hier(roul(C,n,np.min)) for n in(10,20)}
mx365=roul(C,365,np.max);mn365=roul(C,365,np.min);ret=lambda n:C/hier(C,n)-1
rs=.4*ret(90)+.2*ret(180)+.2*ret(270)+.2*ret(360)
def rang(X,U):
    R=np.full(X.shape,np.nan)
    for t in range(T):
        q=np.flatnonzero(U[t]&~np.isnan(X[t]))
        if len(q)>4:R[t,q]=100*np.argsort(np.argsort(X[t,q]))/(len(q)-1)
    return R
tr=np.fmax(H-L_,np.fmax(np.abs(H-hier(C)),np.abs(L_-hier(C))));atr=roul(tr,20,np.mean)
d1=C-hier(C)
def rsi(n):   # lissage de Wilder
    g,p=np.where(d1>0,d1,0.),np.where(d1<0,-d1,0.);G=np.full(C.shape,np.nan);P=G.copy();G[1],P[1]=g[1],p[1]
    for t in range(2,T):
        a=np.where(np.isnan(G[t-1])|np.isnan(C[t-1]),g[t],G[t-1]+(g[t]-G[t-1])/n);b=np.where(np.isnan(P[t-1])|np.isnan(C[t-1]),p[t],P[t-1]+(p[t]-P[t-1])/n);G[t],P[t]=a,b
    return 100*G/np.where(G+P==0,1,G+P)
r2=rsi(2);v7=roul(np.where(np.isnan(C),np.nan,Q),7,np.mean);F=np.zeros(C.shape,bool);inf=np.full(C.shape,0.)
def profs(U):
    rk=rang(rs,U);r7=rang(ret(7),U)
    return {
    "Minervini":(U&(C>ma[50])&(ma[50]>ma[150])&(ma[150]>ma[200])&(ma[200]>hier(ma[200],30))&(C>=1.3*mn365)&(C>=.75*mx365)&(rk>=70)&(C>hx[20]),C<ma[50],C*.92,0,999),
    "Tortues (55 j / 20 j)":(U&(C>hx[55]),C<lx[20],C-2*atr,0,999),
    "Tortues (20 j / 10 j)":(U&(C>hx[20]),C<lx[10],C-2*atr,0,999),
    "Connors RSI2":(U&(C>ma[200])&(r2<=5),C>ma[5],inf,0,999),
    "Ansem (inspire)":(U&(r7>=80)&(ret(7)>0)&(v7>=1.5*v30),F,C*.7,1,90),
    "Hasard":(U&(np.random.default_rng(1).random(C.shape)<.03),F,C*.8,0,30)}
@nb.njit
def port(S,X,SL,C,dern,a,b,moitie,hd,g):
    np.random.seed(g);N=C.shape[1];ok_=np.random.random(N)<.6;lig=np.full(10,-1);q=np.zeros(10);pa=np.zeros(10);sl=np.zeros(10);dt=np.zeros(10,np.int64);pris=np.zeros(10);mi=np.zeros(10);cash=100.;n=0;gg=0;last=np.full(N,-999);bas=100.;haut=100.
    for t in range(a,b):
        for k in range(10):
            j=lig[k]
            if j<0:continue
            x=dern[t,j]
            if moitie and pris[k]==0 and x>=2*pa[k]:cash+=q[k]/2*x*.994;pris[k]=q[k]/2*x*.994;q[k]/=2
            if np.isnan(C[t,j]) or x<=sl[k] or X[t,j] or t-dt[k]>=hd or t==b-1:
                r=q[k]*x*.994;cash+=r;n+=1;gg+=r+pris[k]>mi[k];lig[k]=-1;last[j]=t
        v=cash
        for k in range(10):
            if lig[k]>=0:v+=q[k]*dern[t,lig[k]]
        haut=max(haut,v);bas=min(bas,100*v/haut)
        if t==b-1:break
        c=np.flatnonzero(S[t]&ok_)
        if len(c):
            np.random.shuffle(c);ac=0
            for j in c:
                if ac==2:break
                if t-last[j]<7 or (lig==j).any():continue
                f=np.flatnonzero(lig<0)
                if len(f)==0:break
                m=min(v/10,cash)
                if m<1:break
                k=f[0];lig[k]=j;pa[k]=C[t,j];q[k]=m*.994/C[t,j];cash-=m;mi[k]=m;pris[k]=0;sl[k]=SL[t,j];dt[k]=t;ac+=1
    return cash,n,gg,bas
if __name__=="__main__":
    b_=b30[:,None]
    for nom,U,Y in(("CRYPTOS",UC,range(2018,2027)),("MEMECOINS",UM,range(2021,2027))):
        print("==",nom,"annees",Y[0],"a",Y[-1]);print(f"{'Bitcoin garde':34s}      "+" ".join(f"{100*B[min(idx(y+1),T)-1]/B[max(100,idx(y))]:4.0f}" for y in Y))
        for k,(S,X,SL,mo,hd) in profs(U).items():
            for f,Sx in(("",S),(" + Bitcoin >= +10 %",S&(b_>=10))):
                O_=[[port(Sx,X,SL,C,dern,max(100,idx(y)),min(idx(y+1),T),mo,hd,g) for g in range(200)] for y in Y];A=np.array(O_);m=np.median(A[:,:,0],1)
                print(f"{k+f:38s}{20*(A[:,:,0]>100).mean():3.0f}/20 "+" ".join(f"{x:4.0f}" for x in m)+f" | bout a bout {100*np.prod(m/100):5.0f} depuis 2023 {100*np.prod(m[[y>=2023 for y in Y]]/100):4.0f} pire {m.min():3.0f} ; {A[:,:,1].mean():3.0f} op/an {100*A[:,:,2].sum()/max(1,A[:,:,1].sum()):.0f}% gagn. baisse max {100-np.median(A[:,:,3]):.0f}%")
    print(f"{time.time()-t0:.0f} s")
