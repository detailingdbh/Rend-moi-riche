"""La règle de veille.py aurait-elle rapporté ? Test sur 365 jours de prix quotidiens.

Usage : python3 veille/backtest.py [cache.json]   (environ 5 minutes, limite de débit de l'API)
"""
import json
import statistics as st
import sys
import time
from pathlib import Path

from veille import get, regle

IDS = """bitcoin ethereum binancecoin ripple solana tron hyperliquid zcash dogecoin monero chainlink cardano
sui bittensor shiba-inu pepe stellar litecoin avalanche-2 hedera-hashgraph bitcoin-cash near uniswap
aave ondo-finance bonk dogwifcoin pudgy-penguins official-trump floki""".split()
FRAIS = 1.2  # % aller-retour (0,6 % par ordre)

cache = Path(sys.argv[1] if len(sys.argv) > 1 else "cache.json")
D = json.loads(cache.read_text()) if cache.exists() else {}
for i in IDS:
    if i in D:
        continue
    try:
        D[i] = [p for _, p in get(f"https://api.coingecko.com/api/v3/coins/{i}/market_chart?vs_currency=usd&days=365&interval=daily", 6)["prices"]]
        cache.write_text(json.dumps(D))
    except Exception as e:
        print("absent :", i, e)
    time.sleep(6)

n = min(len(v) for v in D.values())
D = {k: v[-n:] for k, v in D.items()}
var = lambda s, t, j: 100 * (s[t] / s[t - j] - 1)
print(len(D), "cryptos,", n, "jours")
MEMES = {"dogecoin", "shiba-inu", "pepe", "bonk", "dogwifcoin", "pudgy-penguins", "official-trump", "floki"}
f = lambda x: f"moyenne {st.mean(x):+.1f} %, médiane {st.median(x):+.1f} %, gagnants {100*sum(v > 0 for v in x)/len(x):.0f} %, pire {min(x):+.0f} %, meilleur {max(x):+.0f} %"
for groupe, membres in (("tout", set(D)), ("cryptos sans memecoins", set(D) - MEMES), ("memecoins", MEMES & set(D))):
    for horizon in (7, 30):
        sig, tous, btc = [], [], []
        for k in membres - {"bitcoin"}:
            s = D[k]
            actif = lambda t: regle(var(s, t, 1), var(s, t, 7), var(s, t, 30), var(D["bitcoin"], t, 30))
            for t in range(31, n - horizon):
                g = var(s, t + horizon, horizon) - FRAIS
                tous.append(g)
                if actif(t) and not actif(t - 1):
                    sig.append(g)
                    btc.append(var(D["bitcoin"], t + horizon, horizon) - FRAIS)
        print(f"--- {groupe}, revente après {horizon} jours, frais inclus")
        print(f"signaux ({len(sig)}) :", f(sig))
        print(f"achat au hasard ({len(tous)}) :", f(tous))
        print("Bitcoin aux mêmes dates :", f(btc))
