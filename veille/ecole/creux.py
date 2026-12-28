# Les meilleures regles "bas -> haut" jouees comme un vrai portefeuille : 100 EUR, 10 lignes, 2 achats/jour, frais 1,2 %, 60 tirages par an
from outils import *
pos={n:(C-mn[n])/np.where(mx[n]>mn[n],mx[n]-mn[n],np.nan) for n in(7,30,90)};reb=100*(C/mn[7]-1);ql=Q/v30;cr=100*(C/mx[90]-1)
@nb.njit
def port(S,C,dern,mx90,mx7,a,b,tp,st,hd,g):
    np.random.seed(g);N=C.shape[1];lig=np.full(10,-1);q=np.zeros(10);pa=np.zeros(10);but=np.zeros(10);dt=np.zeros(10,np.int64);cash=100.;n=0;gg=0;last=np.full(N,-999)
    for t in range(a,b):
        for k in range(10):
            j=lig[k]
            if j<0:continue
            x=dern[t,j]
            if np.isnan(C[t,j]) or x>=but[k] or (st>0 and x<=pa[k]*(1-st/100)) or t-dt[k]>=hd:
                cash+=q[k]*x*.994;n+=1;gg+=x*.994*.994>pa[k];lig[k]=-1;last[j]=t
        v=cash
        for k in range(10):
            if lig[k]>=0:v+=q[k]*dern[t,lig[k]]
        c=np.flatnonzero(S[t])
        if len(c):
            np.random.shuffle(c);ac=0
            for j in c:
                if ac==2:break
                if t-last[j]<7 or (lig==j).any():continue
                f=np.flatnonzero(lig<0)
                if len(f)==0:break
                m=min(v/10,cash)
                if m<1:break
                k=f[0];lig[k]=j;pa[k]=C[t,j];q[k]=m*.994/C[t,j];cash-=m;dt[k]=t;ac+=1
                but[k]=pa[k]*(1+tp/100) if tp>0 else (mx90[t,j]*.97 if tp==-90 else (mx7[t,j]*.97 if tp==-7 else 1e300))
    v=cash
    for k in range(10):
        if lig[k]>=0:v+=q[k]*dern[b-1,lig[k]]*.994
    return v,n,gg
def ligne(nom,S,tp,st,hd,ys):
    r=[];nn=gg=0
    for y in ys:
        a,b=max(100,idx(y)),min(idx(y+1),T);o=[port(S,C,dern,mx[90],mx[7],a,b,tp,st,hd,g) for g in range(60)];r.append(np.median([x[0] for x in o]));nn+=sum(x[1] for x in o)/60;gg+=sum(x[2] for x in o)/60
    p=np.array(r);print(f"{nom:62s} "+" ".join(f"{x:4.0f}" for x in r)+f" | /an {100*(np.prod(p/100)**(1/len(p))-1):+4.0f}% pire {p.min():.0f} ; {nn/len(ys):.0f} ventes/an, {100*gg/max(nn,1):.0f}% gagn.")
def btcl(ys):print(f"{'Bitcoin garde':62s} "+" ".join(f"{100*B[min(idx(y+1),T)-1]/B[max(100,idx(y))]:4.0f}" for y in ys))
Y=range(2018,2027);b_=b30[:,None];haus=C>ma[200]
print("== CRYPTOS 2018..2026");btcl(Y);ligne("au hasard, garde 30 j, limite -20",UC,0,20,30,Y)
ligne("idee simple : bas de 7 j, revendre au haut de 7 j",UC&(pos[7]<=.1),-7,20,30,Y)
ligne("idem, pertes jamais coupees, 90 j",UC&(pos[7]<=.1),-7,0,90,Y)
ligne("bas de 30 j, revendre a +20 %",UC&(pos[30]<=.1),20,20,30,Y)
ligne("bas de 90 j, revendre au haut de 90 j",UC&(pos[90]<=.1),-90,30,90,Y)
ligne("chute de 50 % puis revendre a +50 %",UC&(cr<=-50),50,30,60,Y)
ligne("* creux 50 % en 90 j, bas 20 %, au-dessus moy 200, +50",UC&(pos[90]<=.2)&(cr<=-50)&haus&(b_>=-10),50,30,60,Y)
ligne("* rebond 10 % volume x2 sous moy 200, Bitcoin>=0, +50",UC&(reb>=10)&(reb<25)&(cr<=-10)&(ql>=2)&(C<ma[200])&(b_>=0),50,30,90,Y)
ligne("* rebond 15 %, Bitcoin>=10, volume x2, +100",UC&(reb>=15)&(reb<37.5)&(cr<=-10)&(ql>=2)&(b_>=10),100,20,30,Y)
Y=range(2022,2027);print("== MEMECOINS 2022..2026 (connus, sur Binance)");btcl(Y);ligne("au hasard, garde 30 j, limite -20",UM,0,20,30,Y);ligne("au hasard, garde 90 j sans limite",UM,0,0,90,Y)
ligne("idee simple : bas de 7 j, revendre au haut de 7 j",UM&(pos[7]<=.1),-7,20,30,Y)
ligne("idem, pertes jamais coupees, 90 j",UM&(pos[7]<=.1),-7,0,90,Y)
ligne("bas de 30 j, revendre a +20 %",UM&(pos[30]<=.1),20,20,30,Y)
for d_ in(30,50,70):
    for h in(60,90):ligne(f"* creux {d_} % (90 j), bas 20 %, volume calme, haut de 90 j, {h} j",UM&(pos[90]<=.2)&(cr<=-d_)&(ql<.7),-90,0,h,Y)
ligne("* creux 50 %, bas 5 %, calme, +100, 90 j",UM&(pos[90]<=.05)&(cr<=-50)&(ql<.7),100,0,90,Y)
ligne("  creux 50 %, bas 20 %, avec limite -20",UM&(pos[90]<=.2)&(cr<=-50)&(ql<.7),-90,20,90,Y)
q=UM&(pos[90]<=.2)&(cr<=-50)&(ql<.7);A=apres(90);RB=100*(dern[90:,btc]/B[:-90]*.988-1)
import collections
for y in Y:
    t_,j_=np.nonzero(q&(an==y)[:,None]&~np.isnan(A));
    if len(t_):print(y,"departs",len(t_),"semaines differentes",len(set(t_//7)),"jetons",len(set(j_)),"moy 90 j",round(np.minimum(A[t_,j_],300).mean(),1),"Bitcoin memes dates",round(RB[t_].mean(),1))
