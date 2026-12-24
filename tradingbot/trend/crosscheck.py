"""Data check: swap Yahoo FX closes for the Federal Reserve's daily noon rates and re-run the SAME rule."""
import io, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
import strategy as st, backtest as bt
F={"EURUSD":"DEXUSEU","GBPUSD":"DEXUSUK","USDJPY":"DEXJPUS","AUDUSD":"DEXUSAL","USDCAD":"DEXCAUS","USDCHF":"DEXSZUS","NZDUSD":"DEXUSNZ"}
def g(i): return pd.to_numeric(pd.read_csv(io.BytesIO(st._get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}&cosd=2000-01-01","curl/8.5.0")),index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
with ThreadPoolExecutor(3) as ex: fed=pd.DataFrame(dict(zip(F,ex.map(g,F.values()))))
px,rates=bt.load()
print("fed data to",fed.index[-1].date())
d=(px[list(F)]/fed.reindex(px.index)-1).loc["2006-06":]
print("Yahoo vs Fed, days differing >3%:",(d.abs()>.03).sum().to_dict())
for m in F:
    b=d[m][d[m].abs()>.03]
    if len(b): print(m,b.round(3).head(12).to_dict())
alt=px.copy(); alt[list(F)]=fed.reindex(px.index).ffill(limit=7); alt=alt.loc[:fed.index[-1]]
for lab,p in (("yahoo",px),("fed-fx",alt)):
    w=st.targets(p); r=rates.reindex(p.index)
    n,gr,fi,fe,sp=bt.pnl(w,p,r,parts=True)
    print(lab,bt.stats(n),"H1",bt.stats(n[:"2014"])["sharpe"],"H2",bt.stats(n["2015":])["sharpe"],"before costs",bt.stats(gr+fi)["sharpe"], "futures-like", bt.stats(bt.pnl(w,p,r,markup=dict.fromkeys(bt.MARKUP,.003)))["sharpe"])
    for k in bt.MARKUP:
        ww=w.copy(); ww[[m for m,v in st.MARKETS.items() if v[1]!=k]]=0.0
        n,gr,fi,fe,sp=bt.pnl(ww,p,r,parts=True); print("  ",k,"net",bt.stats(n)["sharpe"],"before costs",bt.stats(gr+fi)["sharpe"])
