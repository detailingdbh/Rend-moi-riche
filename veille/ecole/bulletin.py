# Bulletin de notes : chaque trader, avec ses regles actuelles et le vrai moteur, 9 annees x R tirages
# (60 % des cryptos au sort, ordre des achats au sort). Note = 20 x part des tests finis au-dessus de 100 EUR.
from examen import *
import random
from multiprocessing import Pool
R=int(sys.argv[1]) if len(sys.argv)>1 else 40
def annee(a):
    A=max(idx(a),100);B=min(idx(a+1),T);random.seed(a);M0={t:marche(t,60) for t in range(A,B)};o=[]
    for r in range(R):
        garde={n for n in noms if random.random()<.6}|{"BTC"};MK={t:[{**c,"jour":f"{t}-{r}"} for c in M if c["coin"] in garde] for t,M in M0.items()}
        eq,pf,G,_=jouer(A,B,juger=False,MK=MK);o.append({i:(len(g),100*eq[i]["valeur"]/eq[i]["depart"]) for i,(g,_k) in G.items()}|{"bitcoin":(1,pf["valeur_btc"])})
    return a,o
if __name__=="__main__":
    with Pool(4) as p:D=dict(p.map(annee,range(2018,2027),chunksize=1))
    for i in D[2018][0]:
        if not sum(o[i][0] for y in D for o in D[y]):print(i,"pas de donnees");continue
        m=[float(np.median([o[i][1] for o in D[y]])) for y in sorted(D)];g=np.mean([o[i][1]>100 for y in D for o in D[y]])
        print(f"{i:10s} {20*g:4.0f}/20 {np.mean([o[i][0] for y in D for o in D[y]]):4.0f} ventes/an  "+" ".join(f"{x:4.0f}" for x in m),f"| depuis 2023 : {100*np.prod(np.array(m[5:])/100):.0f}")
