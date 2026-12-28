# Lire la carte : chaque signe classique du graphique, puis ce qui s'est vraiment passe 14 et 30 jours apres
from outils import *
t0=time.time();r1=np.full(C.shape,np.nan);r1[1:]=100*(C[1:]/C[:-1]-1)
up=roul(np.where(r1>0,r1,np.where(np.isnan(r1),np.nan,0)),14,np.mean);dn=roul(np.where(r1<0,-r1,np.where(np.isnan(r1),np.nan,0)),14,np.mean);rsi=100-100/(1+up/np.where(dn==0,1e-9,dn))
sd=roul(C,20,np.std);pos={n:(C-mn[n])/np.where(mx[n]>mn[n],mx[n]-mn[n],np.nan) for n in(7,30,90)};ch={n:100*(C/mx[n]-1) for n in(7,30,90)}
hier=lambda X,k=1:np.vstack([np.full((k,N),np.nan),X[:-k]]);ql=Q/v30;nl=NB/nb30;reb=100*(C/mn[7]-1)
# double creux : deux creux au meme niveau (3 %) dans les 60 derniers jours, sommet >= 10 % entre les deux, et on repasse ce sommet
@nb.njit(parallel=True)
def dc(C):
    T,N=C.shape;R=np.zeros((T,N),nb.boolean)
    for i in nb.prange(N):
        for t in range(60,T):
            if np.isnan(C[t-60,i]) or np.isnan(C[t,i]):continue
            a=t-60+int(np.argmin(C[t-60:t-14,i]));best=a+5+int(np.argmin(C[a+5:t,i])) if t-a>8 else a
            if best-a<10:continue
            m=np.max(C[a:best+1,i])
            if abs(C[best,i]/C[a,i]-1)<.03 and m>1.1*C[a,i] and C[t,i]>m and C[t-1,i]<=m:R[t,i]=True
    return R
corps=np.abs(C-O);S={
"tous les achats (repere)":liste,
"au plus bas de 7 jours":pos[7]<=.05,"au plus bas de 30 jours":pos[30]<=.05,"au plus bas de 90 jours":pos[90]<=.05,
"tombe de 30 % (90 j)":ch[90]<=-30,"tombe de 50 % (90 j)":ch[90]<=-50,"tombe de 70 % (90 j)":ch[90]<=-70,
"creux 30 j puis remonte de 10 %":(mn[7]<=mn[30]*1.001)&(reb>=10)&(hier(reb)<10),
"RSI sous 30":rsi<30,"RSI au-dessus de 70":rsi>70,"sous la bande de Bollinger":C<ma[20]-2*sd,
"double creux":dc(C),"marteau (longue meche basse)":(np.minimum(O,C)-L_>2*corps)&(np.minimum(O,C)-L_>.05*C)&(pos[30]<.3),
"au plus haut de 30 jours":pos[30]>=.95,"au plus haut de 90 jours":pos[90]>=.95,
"moyenne 20 j passe au-dessus de 50 j":(ma[20]>ma[50])&(hier(ma[20])<=hier(ma[50])),"au-dessus de la moyenne 200 j":C>ma[200],"sous la moyenne 200 j":C<ma[200],
"bas de 30 j mais au-dessus de la moy. 200 j":(pos[30]<=.1)&(C>ma[200]),
"panique : -10 % et volume x3":(r1<=-10)&(ql>=3),"foule : volume x3 et ca monte":(r1>=5)&(ql>=3),"foule : 3x plus d'echanges":nl>=3,"plus personne : echanges /2":nl<=.5,
"acheteurs presses (taker > 53 %)":TK>=.53,"vendeurs presses (taker < 45 %)":TK<=.45}
A14,A30=apres(14),apres(30);jt=np.arange(T)>=ts0
for nom,U in(("CRYPTOS (40 plus echangees)",UC),("MEMECOINS",UM)):
    U=U&jt[:,None];print("==",nom);print(f"{'signe':46s}| 2018-22: cas gagn14 ecart14 gagn30 ecart30 | 2023-26: idem | annees ou l'ecart 30j est positif")
    m14=np.nanmean(np.where(U,np.minimum(A14,100),np.nan),1,keepdims=True);m30=np.nanmean(np.where(U,np.minimum(A30,100),np.nan),1,keepdims=True)
    e14=np.minimum(A14,100)-m14;e30=np.minimum(A30,100)-m30
    for s,X in S.items():
        l=f"{s:46s}"
        for per in((an<2023),(an>=2023)):
            q=U&X&per[:,None]&~np.isnan(A30)
            l+=f"|{q.sum():6d} {100*(A14[q]>0).mean():4.0f}% {e14[q].mean():+5.1f} {100*(A30[q]>0).mean():4.0f}% {e30[q].mean():+5.1f} " if q.sum()>=30 else f"|{q.sum():6d}   trop peu               "
        ys=[e30[U&X&(an==y)[:,None]&~np.isnan(A30)] for y in range(2018,2027)];ys=[y.mean() for y in ys if len(y)>=20];print(l+f"| {sum(y>0 for y in ys)}/{len(ys)}")
print(f"{time.time()-t0:.0f} s")
