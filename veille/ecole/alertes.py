# La regle des alertes (veille.regle) sur 9 ans : combien gagnent apres 30 jours, selon la forme de Bitcoin. Lancer apres charger.py et completer.py.
from outils import *
r=lambda k:np.vstack([np.full((k,N),np.nan),100*(C[k:]/C[:-k]-1)]);h,w,m=r(1),r(7),r(30);b_=b30[:,None]
S=(w>=5)&(w<=40)&(m>0)&(m>b_)&(h<20);A=apres(30);RB=np.full(T,np.nan);RB[:-30]=100*(B[30:]/B[:-30]*.988-1)
neuf=S&~np.vstack([np.zeros((7,N),bool),np.logical_or.reduce([np.vstack([np.zeros((k,N),bool),S[:-k]])[7:] for k in range(1,8)])])   # pas deja signalee dans les 7 jours
for n,U in(("cryptos",UC),("memecoins",UM)):
    for nom,z in(("toutes",b_>-999),("Bitcoin >= +10 %",b_>=10),("entre -10 et +10",(b_>-10)&(b_<10)),("Bitcoin <= -10 %",b_<=-10)):
        l=f"{n:10s}{nom:18s}"
        for p in(an<2023,an>=2023):
            q=U&neuf&z&p[:,None]&~np.isnan(A);q[:ts0]=False;l+=f"| {q.sum():5d} alertes {100*(A[q]>0).mean():3.0f}% gagn. moy {np.minimum(A[q],300).mean():+5.1f} med {np.median(A[q]):+5.1f} (Bitcoin {np.broadcast_to(RB[:,None],A.shape)[q].mean():+5.1f}) "
        print(l)
print("--- 9 ans ensemble")
for n,U in(("cryptos",UC),("memecoins",UM)):
    for nom,z in(("toutes",b_>-999),("Bitcoin >= +10 %",b_>=10),("entre -10 et +10",(b_>-10)&(b_<10)),("Bitcoin <= -10 %",b_<=-10)):
        q=U&neuf&z&~np.isnan(A);q[:ts0]=False;print(f"{n:10s}{nom:18s}{q.sum():5d} alertes, {100*(A[q]>0).mean():.0f} % gagnantes, mediane {np.median(A[q]):+.1f}")
