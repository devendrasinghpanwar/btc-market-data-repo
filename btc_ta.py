import json, urllib.request, datetime as dt
import pandas as pd, numpy as np

def klines(interval, limit=1000):
    url = f"https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval={interval}&limit={limit}"
    raw = json.load(urllib.request.urlopen(url, timeout=30))
    df = pd.DataFrame(raw, columns=["open_time","o","h","l","c","v","ct","qv","n","tb","tq","ig"])
    for k in ["o","h","l","c","v","qv"]:
        df[k] = df[k].astype(float)
    df["t"] = pd.to_datetime(df["open_time"], unit="ms")
    return df[["t","o","h","l","c","v","qv"]]

def ema(s, n): return s.ewm(span=n, adjust=False).mean()

def rsi(s, n=14):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100/(1 + up/dn)

def atr(df, n=14):
    pc = df["c"].shift()
    tr = pd.concat([df["h"]-df["l"], (df["h"]-pc).abs(), (df["l"]-pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/n, adjust=False).mean()

def report(df, label, mas=(20,50,100,200)):
    print(f"\n===== {label} =====")
    last = df.iloc[-1]
    print(f"last close {last.c:,.0f}  open {last.o:,.0f} high {last.h:,.0f} low {last.l:,.0f}")
    for n in mas:
        if len(df) > n:
            e = ema(df.c, n).iloc[-1]
            print(f"  EMA{n:<3} {e:>10,.0f}   price {'ABOVE' if last.c>e else 'BELOW'} ({(last.c/e-1)*100:+.1f}%)")
    print(f"  RSI14  {rsi(df.c).iloc[-1]:.1f}")
    print(f"  ATR14  {atr(df).iloc[-1]:,.0f}  ({(atr(df).iloc[-1]/last.c)*100:.1f}% of price)")
    # swing structure: last 6 fractal pivots
    piv = []
    for i in range(2, len(df)-2):
        h, l = df.h.iloc[i], df.l.iloc[i]
        if h == df.h.iloc[i-2:i+3].max(): piv.append((df.t.iloc[i], "H", h))
        if l == df.l.iloc[i-2:i+3].min(): piv.append((df.t.iloc[i], "L", l))
    print("  recent pivots:")
    for t, k, p in piv[-8:]:
        print(f"    {t.date()}  {k}  {p:,.0f}")
    print(f"  20-period high {df.h.iloc[-21:-1].max():,.0f} / low {df.l.iloc[-21:-1].min():,.0f}")
    print(f"  52-period high {df.h.iloc[-53:-1].max():,.0f} / low {df.l.iloc[-53:-1].min():,.0f}")
    return last

w = klines("1w", 300)
d = klines("1d", 500)
h4 = klines("4h", 400)
h1 = klines("1h", 400)

report(w, "WEEKLY")
report(d, "DAILY")
report(h4, "4H")
report(h1, "1H")

print("\n===== LAST 10 WEEKLY CANDLES =====")
for _, r in w.tail(10).iterrows():
    print(f"{r.t.date()}  O{r.o:>9,.0f} H{r.h:>9,.0f} L{r.l:>9,.0f} C{r.c:>9,.0f}  {((r.c/r.o-1)*100):+6.2f}%")

print("\n===== LAST 15 DAILY CANDLES =====")
for _, r in d.tail(15).iterrows():
    print(f"{r.t.date()}  O{r.o:>9,.0f} H{r.h:>9,.0f} L{r.l:>9,.0f} C{r.c:>9,.0f}  {((r.c/r.o-1)*100):+6.2f}%")

# ATH / drawdown
ath = d.h.max(); ath_t = d.loc[d.h.idxmax(),"t"]
print(f"\nAll-time high in data: {ath:,.0f} on {ath_t.date()}   drawdown from ATH: {(d.c.iloc[-1]/ath-1)*100:.1f}%")
print(f"60d high {d.h.tail(60).max():,.0f} / 60d low {d.l.tail(60).min():,.0f}")
print(f"180d high {d.h.tail(180).max():,.0f} / 180d low {d.l.tail(180).min():,.0f}")

# volume-weighted high-volume nodes (rough: price bin volume over last 180d)
sub = d.tail(180)
bins = np.arange(sub.l.min()*0.98, sub.h.max()*1.02, 1000)
vprof = {}
for _, r in sub.iterrows():
    for b in range(int(r.l//1000)*1000, int(r.h//1000)*1000+1, 1000):
        vprof[b] = vprof.get(b,0)+r.v
top = sorted(vprof.items(), key=lambda x:-x[1])[:12]
print("\nHigh-volume price nodes (last 180d, $1k bins):")
for p,v in sorted(top): print(f"  {p:>9,.0f}")
