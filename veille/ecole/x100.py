# Combien de cryptos ont fait x10 ou x100 en un an, et pouvait-on les reconnaitre avant ?
from examen import *
Vt=np.array([vol(t) if t>=30 else np.zeros(N) for t in range(T)]);B=C[:,btc]
def cas(t):
    o=[i for i in range(N) if ok[i] and i!=btc and not np.isnan(C[t,i]) and Vt[t,i]>=1e6];return o
L=[]
for t in range(idx(2018,3),T-30,15):
    dispo=cas(t);rg=np.argsort(np.argsort([-Vt[t,i] for i in dispo]))
    for k,i in enumerate(dispo):
        s=C[t:min(T,t+366),i];s=s[~np.isnan(s)]
        if T-t<366:continue
        a=t-deb[i];h=C[max(deb[i],t-365):t+1,i]
        L.append((t,i,s.max()/s[0],s[-1]/s[0],int(s.argmax()),a,rg[k],100*(s[0]/h.max()-1),100*(s[0]/C[t-30,i]-1) if a>=30 else np.nan,100*(B[t]/B[max(0,t-199):t+1].mean()-1),meme[i],np.log10(Vt[t,i])))
X=np.array(L,float);np.save("x.npy",X);m=X[:,10]==1;print("departs etudies",len(X),"(cryptos",(~m).sum(),"memecoins",m.sum(),") jetons",len(set(X[:,1])))
def l(nom,q):
    if q.sum()<30:print(f"{nom:46s} {q.sum()} cas");return
    p=X[q,2];f=X[q,3];print(f"{nom:46s} {q.sum():6d} cas | a un moment x2 {100*(p>=2).mean():4.0f}% x5 {100*(p>=5).mean():5.1f}% x10 {100*(p>=10).mean():5.1f}% x100 {100*(p>=100).mean():5.2f}% | un an apres : median {100*(np.median(f)-1):+4.0f}%, perd 50%+ {100*(f<.5).mean():3.0f}%, encore x10 {100*(f>=10).mean():4.1f}%")
l("tout",m|~m);l("cryptos",~m);l("memecoins",m)
for a in range(2018,2026):l(f"  depart en {a}",(X[:,0]>=idx(a))&(X[:,0]<idx(a+1)))
c=set((noms[int(x[1])],(DT.date(1970,1,1)+DT.timedelta(int(x[0])+j0)).year) for x in X if x[2]>=100);print("x100 :",sorted(c))
big=X[X[:,2]>=10];print("parmi les x10 : retombes de 70 %+ depuis leur sommet a la fin de l'annee",f"{100*np.mean(big[:,3]/big[:,2]<.3):.0f} %; jours jusqu'au sommet median {np.median(big[:,4]):.0f}")
print("-- pouvait-on les reconnaitre avant ?")
for nom,q in (("Bitcoin sous sa moyenne 200 j",X[:,9]<0),("Bitcoin au-dessus",X[:,9]>=0),("tombe de 80 %+ depuis son plus haut d'un an",X[:,7]<=-80),("pres de son plus haut (-10 %)",X[:,7]>-10),("deja x2 en 30 j",X[:,8]>=100),("tres echange (30 premiers)",X[:,6]<30),("peu echange (rang 100+)",X[:,6]>=100),("coté depuis moins de 60 j",X[:,5]<60)):
    for nn,z in(("2018-21",X[:,0]<idx(2022)),("2022-25",X[:,0]>=idx(2022))):l(f"{nom} {nn}",q&z)
