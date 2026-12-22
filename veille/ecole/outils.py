# Indicateurs communs aux etudes du graphique (moyennes, plus hauts, plus bas, univers de l'epoque)
from examen import *
import numba as nb,time,itertools,warnings;warnings.filterwarnings("ignore")
p_=np.load("plus.npz");H,L_,NB,TK,O=[p_[k] for k in("H","L","NB","TK","O")]
an=np.array([(DT.date(1970,1,1)+DT.timedelta(int(j0+t))).year for t in range(T)])
def roul(X,n,f):   # fenetre glissante de n jours finissant a t
    from numpy.lib.stride_tricks import sliding_window_view as sw
    R=np.full(X.shape,np.nan)
    for a in range(0,N,64):R[n-1:,a:a+64]=f(sw(X[:,a:a+64],n,axis=0),-1)
    return R
mx={n:roul(C,n,np.max) for n in(7,30,90)};mn={n:roul(C,n,np.min) for n in(7,30,90)};ma={n:roul(C,n,np.mean) for n in(20,50,200)}
v30=roul(np.where(np.isnan(C),np.nan,Q),30,np.mean);nb30=roul(NB,30,np.mean)
age=np.arange(T)[:,None]-np.array(deb)[None,:];liste=~np.isnan(C)&(age>=90)&ok&(np.arange(N)!=btc)
vv=np.where(liste,np.nan_to_num(v30),0);vc=np.where(meme,0,vv);seuil=-np.sort(-vc,1)[:,39:40]
UC=(vc>0)&(vc>=seuil);UM=liste&meme&(vv>=5e5)
ts0=max(100,idx(2018));B=C[:,btc];b30=np.full(T,np.nan);b30[30:]=100*(B[30:]/B[:-30]-1)
dern=C.copy()
for t in range(1,T):dern[t]=np.where(np.isnan(dern[t]),dern[t-1],dern[t])   # jeton retire : dernier prix connu
def apres(h):R=np.full(C.shape,np.nan);R[:-h]=100*(dern[h:]/C[:-h]*.988-1);return R
