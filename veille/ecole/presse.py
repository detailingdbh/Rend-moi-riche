# Combien d'articles (presse et blogs du monde entier, archive publique GDELT) parlent de chaque crypto ? Fichier du jour (GKG 1.0), adresses des articles seulement :
# les noms ambigus (EOS, KAVA, APT...) comptent parfois un article qui parle d'autre chose. `python3 presse.py 2 0 4` : un jour sur deux, 4 processus, environ 17 minutes. Dossier presse/.
import subprocess,urllib.request,zipfile,io,re,sys,json,time,datetime as D,os
from multiprocessing import Pool
NOMS={"BTC":"bitcoin|btc","ETH":"ethereum","BNB":"binance coin|bnb","LTC":"litecoin","ADA":"cardano","XRP":"xrp|ripple","TRX":"tron trx|tron price|trx","LINK":"chainlink","DOGE":"dogecoin","SOL":"solana","AVAX":"avalanche avax|avax","DOT":"polkadot","SHIB":"shiba inu|shib","FIL":"filecoin","ETC":"ethereum classic","XLM":"stellar lumens|xlm|stellar xlm","MATIC":"matic|polygon matic","NEAR":"near protocol","BCH":"bitcoin cash","FET":"fetch ai|artificial superintelligence alliance","EOS":"eos","PEOPLE":"constitutiondao","ATOM":"cosmos atom|cosmos hub","FTM":"fantom ftm|fantom price","UNI":"uniswap","VET":"vechain","AAVE":"aave","NEO":"neo price|neo neo|neo coin","ZEC":"zcash","SUI":"sui sui|sui price|sui network|sui token","PEPE":"pepe coin|pepecoin|pepe pepe|pepe price|pepe memecoin|pepe meme","FLOKI":"floki","APT":"aptos","OP":"optimism op|optimism price","ARB":"arbitrum","WLD":"worldcoin","GALA":"gala games|gala gala|gala price","CRV":"curve dao|curve finance","ONT":"ontology ont|ontology price","ALGO":"algorand","RUNE":"thorchain","QTUM":"qtum","BONK":"bonk","MEME":"memecoin meme|memecoin price","WAVES":"waves waves|waves price","DASH":"dash dash|dash price|dash coin","HBAR":"hedera","WIF":"dogwifhat|dogwif","1000SATS":"sats ordinals|1000sats","BOME":"book of meme","ICP":"internet computer","ENA":"ethena","THETA":"theta network|theta token|theta price","TAO":"bittensor","SAND":"the sandbox sand|sandbox price","CHZ":"chiliz","IOTA":"iota","XMR":"monero","INJ":"injective","ZIL":"zilliqa","ICX":"icon icx","SEI":"sei sei|sei price","BTT":"bittorrent","NEIRO":"neiro","IOST":"iost","PNUT":"peanut the squirrel|pnut","TURBO":"turbo turbo|turbo price|turbo coin","OMG":"omisego|omg network","DOGS":"dogs dogs|dogs coin|dogs token","ACT":"act i the ai prophecy","LDO":"lido dao|lido ldo","AXS":"axie infinity","PENGU":"pudgy penguins","DYDX":"dydx","TIA":"celestia","1MBABYDOGE":"baby doge","TRUMP":"trump coin|trump memecoin|official trump|trump meme coin","ENJ":"enjin","TST":"test token tst","BAT":"basic attention token","MUBARAK":"mubarak coin|mubarak token|mubarakah","APE":"apecoin","BROCCOLI714":"broccoli memecoin","JASMY":"jasmy","XTZ":"tezos","CAKE":"pancakeswap","LUNA":"terra luna|terraform labs","SUSHI":"sushiswap","1000CAT":"simons cat","RNDR":"render token|rndr","RENDER":"render render|render price","TON":"toncoin","KAVA":"kava","ONE":"harmony one","ZRX":"0x zrx|zrx","1000CHEEMS":"cheems","HOT":"holo hot|holotoken","ORDI":"ordi","MANA":"decentraland","SXP":"swipe sxp|solar sxp|sxp","BAND":"band protocol","ETHFI":"ether fi","ENS":"ethereum name service","CFX":"conflux","NULS":"nuls","EGLD":"multiversx|elrond egld","GMT":"stepn price|stepn gmt|stepn","PENDLE":"pendle price|pendle token|pendle finance|pendle pendle","MASK":"mask network","ONDO":"ondo finance|ondo price|ondo token|ondo ondo","RVN":"ravencoin","GIGGLE":"giggle fund","STX":"stacks stx","ERD":"elrond","TRB":"tellor","SNX":"synthetix","LUNC":"terra classic|lunc","ASTER":"aster dex|aster aster","PUMP":"pump fun","OGN":"origin protocol","WIN":"winklink","ROSE":"oasis network","VIRTUAL":"virtuals protocol|virtual protocol","OM":"mantra om|mantra dao","LRC":"loopring","TOMO":"tomochain","TFUEL":"theta fuel","CELR":"celer network","SLP":"smooth love potion","JUP":"jupiter jup|jupiter price","GRT":"the graph grt","STRK":"starknet","MKR":"maker mkr|makerdao","COMP":"compound comp","ZRO":"layerzero","WLFI":"world liberty financial","AR":"arweave","NANO":"nano nano|nano price|nano cryptocurrency","EIGEN":"eigenlayer|eigen price|eigen token","ANKR":"ankr","YFI":"yearn finance","ARKM":"arkham","RAY":"raydium","FTT":"ftx token","ZEN":"horizen","JTO":"jito","NOT":"notcoin","QNT":"quant qnt","KSM":"kusama","MINA":"mina protocol","CKB":"nervos","DENT":"dent dent|dent coin","TWT":"trust wallet token","CELO":"celo","PYTH":"pyth","IMX":"immutable x|immutable imx","KAITO":"kaito"}
CLE=list(NOMS);RX=re.compile(r"\b(?:"+"|".join(f"(?P<c{i}>{NOMS[k]})" for i,k in enumerate(CLE))+r")\b");NET=re.compile(r"[^a-z0-9]+")
MOTS=sorted({v.replace(" ","-").encode() for w in NOMS.values() for v in w.split("|")}|{b"crypto"},key=len)   # dans une adresse, les mots sont separes par des tirets
MOTS=[m for m in MOTS if not any(o!=m and o in m for o in MOTS)]
MOTS2=[x for m in MOTS for x in ([m] if len(m)>4 or m in(b"aave",b"bonk",b"iota",b"qtum",b"shib") else [b"-"+m+b"-",b"/"+m+b"-"])]
B="https://storage.googleapis.com/data.gdeltproject.org/gkg/"
def dl(j):
    for i in range(3):
        try:return urllib.request.urlopen(B+j+".gkg.csv.zip",timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404:return None
        except Exception:pass
        time.sleep(1+i)
def lire(x):
    z=zipfile.ZipFile(io.BytesIO(x));d=z.read(z.namelist()[0])
    us=set(b"\n".join(l[l.rfind(b"\t")+1:] for l in d.split(b"\n")[1:]).replace(b"<UDIV>",b"\n").lower().split(b"\n"))
    cand=subprocess.run(["grep","-aF","-f","presse/mots.txt"],input=b"\n".join(us),capture_output=True,env={"LC_ALL":"C","PATH":"/usr/bin:/bin"}).stdout.splitlines()
    c=0;n={}
    for u in cand:
        s=NET.sub(" ",u.decode("utf-8","replace"));v={CLE[int(m.lastgroup[1:])] for m in RX.finditer(s)};c+=bool(v) or "crypto" in s
        for k in v:n[k]=n.get(k,0)+1
    return len(us),c,n
def jour(j):
    f=f"presse/{j}.json"
    if os.path.exists(f):return 1
    x=dl(j)
    if not x:return 0
    try:r=lire(x)
    except Exception:return 0
    json.dump([j,1,*r],open(f,"w"));return 1
if __name__=="__main__":
    os.makedirs("presse",exist_ok=True);open("presse/mots.txt","wb").write(b"\n".join(MOTS2))
    pas=int(sys.argv[1]);dec=int(sys.argv[2]);J=[D.date(2018,1,1)+D.timedelta(i) for i in range(dec,3280,pas)];J=[j.strftime("%Y%m%d") for j in J if j<D.date(2026,12,22)];t=time.time()
    with Pool(int(sys.argv[3])) as p:
        k=0
        for i,r in enumerate(p.imap_unordered(jour,J,chunksize=2),1):
            k+=r
            if i%100==0:print(i,"/",len(J),"lus",k,round(time.time()-t),"s",flush=True)
    print("fini",k,flush=True)
