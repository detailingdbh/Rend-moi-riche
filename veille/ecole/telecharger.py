# Prix quotidiens publics de Binance depuis 2017, cryptos disparues comprises. A lancer dans un dossier vide (environ 1 Go).
import os
os.makedirs('binance/zips',exist_ok=True)
import re,subprocess,urllib.request,urllib.parse,concurrent.futures as F,json,time,os
B="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision";P="data/spot/monthly/klines/"
def lire(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=30) as r:return r.read().decode()
        except Exception as e:
            if i==4:raise
            time.sleep(2*i+1)
S=[];m=""
while True:
    x=lire(f"{B}?delimiter=/&prefix={P}&marker={urllib.parse.quote(m)}");S+=re.findall(rf"<Prefix>{P}([^/<]+)/</Prefix>",x)
    if "<IsTruncated>true" not in x:break
    m=re.search(r"<NextMarker>([^<]+)",x).group(1)
U=[s for s in S if s.endswith("USDT") and s.isascii() and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$",s) or s in("JUPUSDT","SYRUPUSDT")]
print("paires",len(S),"USDT",len(U),flush=True)
cle=lambda s:re.findall(r"<Key>([^<]+\.zip)</Key>",lire(f"{B}?prefix={P}{s}/1d/"))
with F.ThreadPoolExecutor(24) as e:K=[k for l in e.map(cle,U) for k in l]
print("fichiers",len(K),flush=True)
faits=set(os.listdir("binance/zips"));K=[k for k in K if k.split("/")[-1] not in faits]
for i in range(4):
    with open(f"binance/c{i}.txt","w") as f:
        for k in K[i::4]:f.write(f'url = "{B}/{k}"\noutput = "binance/zips/{k.split("/")[-1]}"\n')
t=time.time()
ps=[subprocess.Popen(["curl","-sS","--fail","-Z","--parallel-max","12","--retry","4","-K",f"binance/c{i}.txt"],stderr=open(f"binance/e{i}.txt","w")) for i in range(4)]
while any(p.poll() is None for p in ps):
    time.sleep(10);print(int(time.time()-t),"s",len(os.listdir("binance/zips")),flush=True)
print("FINI",len(os.listdir("binance/zips")),[p.returncode for p in ps])
