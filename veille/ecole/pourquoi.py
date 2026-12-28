# Pourquoi une hausse devient une perte ? Chaque hausse (+5 a +40 % en 7 j, plus que Bitcoin sur 30 j, hausse du jour < 20 %)
# parmi les 40 cryptos les plus echangees du moment. Suite sur 30 jours. Appris sur 2018-2022, verifie sur 2023-2026.
from examen import *
MM=np.full((T,N),False)
V=np.zeros((T,N));
for t in range(60,T):
    v=vol(t);v[~ok]=0;v[np.isnan(C[t])]=0;v[btc]=0;V[t]=v
    o=[i for i in np.argsort(-v)[:60] if v[i]>0 and t-deb[i]>=60][:40];MM[t,o]=True
B=C[:,btc];cas=[]
for i in range(N):
    dern=-99
    for t in np.nonzero(MM[:,i])[0]:
        if t>=T-31 or t-dern<7:continue
        s=C[:,i];f=lambda k:100*(s[t]/s[t-k]-1);h,w,m=f(1),f(7),f(30);b30=100*(B[t]/B[t-30]-1)
        if not(5<=w<=40 and m>0 and m>b30 and h<20) or 100*(B[t]/B[t-1]-1)<=-8:continue
        dern=t;fin=s[t+1:t+31];fin=fin[~np.isnan(fin)]
        if len(fin)<1:continue
        r=100*(fin/s[t]-1);sortie=next((x for x in r if x<=-20),r[-1])-1.2
        n=min(200,t-deb[i]);haut=np.nanmax(s[t-n:t+1]);bn=min(200,t)
        q7=Q[t-6:t+1,i].mean();q30=Q[t-29:t+1,i].mean()
        k=min(len(fin),30);bf=100*(B[t+k]/B[t]-1)
        cas.append((t,i,sortie,r.max(),int(r.argmax())+1,w,m,h,b30,100*(B[t]/B[t-bn:t+1].mean()-1),q7/q30,100*(s[t]/haut-1),bf,meme[i],t-deb[i],
                    100*np.mean([s[t]*0+C[t,j]>np.nanmean(C[t-29:t+1,j]) for j in np.nonzero(MM[t])[0]])))
X=np.array(cas,float);np.save("cas.npy",X)
c0=idx(2023);tr=X[:,0]<c0;te=~tr
gain=X[:,2];print("hausses etudiees",len(X),"dont 2018-22",tr.sum(),"2023-26",te.sum())
def l(nom,m):
    o=[]
    for z in(tr,te):
        q=m&z;o.append(f"{q.sum():5d} cas moy {gain[q].mean():+5.1f} med {np.median(gain[q]):+5.1f} gagn {100*(gain[q]>0).mean():2.0f}%" if q.sum()>20 else f"{q.sum():5d} cas")
    print(f"{nom:44s} | "+" | ".join(o))
tous=np.ones(len(X),bool);l("toutes",tous)
hit=X[:,3]>=10;print(f"montees a +10 % ou plus apres l'achat : {100*hit.mean():.0f} % ; parmi elles finissent en perte : {100*(gain[hit]<0).mean():.0f} %")
per=gain<0;print(f"pertes : {per.sum()} ; deja en gain de 5 %+ avant de perdre : {100*(X[per,3]>=5).mean():.0f} % ; Bitcoin a baisse pendant : {100*(X[per,12]<0).mean():.0f} % (gagnants : {100*(X[~per,12]<0).mean():.0f} %)")
for nom,c,bo in(("Bitcoin sur 30 j",8,[-99,-10,0,10,20,999]),("Bitcoin contre sa moyenne 200 j",9,[-99,-15,0,15,40,999]),("hausse deja faite en 7 j",5,[5,10,15,25,40.1]),("hausse deja faite en 30 j",6,[0,15,30,60,100,9999]),
   ("volume 7 j / 30 j",10,[0,.8,1.1,1.5,2,99]),("distance du plus haut 200 j",11,[-100,-60,-40,-20,-5,1]),("part des cryptos au-dessus de leur moyenne",15,[0,30,50,70,90,101])):
    print("--",nom)
    for a,b in zip(bo,bo[1:]):l(f"   {a} a {b}",(X[:,c]>=a)&(X[:,c]<b))
l("memecoins",X[:,13]==1);l("Bitcoin baisse ensuite (inconnu a l'achat)",X[:,12]<0);l("Bitcoin monte ensuite (inconnu a l'achat)",X[:,12]>=0)
