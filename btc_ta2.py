import json, urllib.request
import pandas as pd, numpy as np

def klines(interval, limit=1000):
    url = f"https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval={interval}&limit={limit}"
    raw = json.load(urllib.request.urlopen(url, timeout=30))
    df = pd.DataFrame(raw, columns=["ot","o","h","l","c","v","ct","qv","n","tb","tq","ig"])
    for k in ["o","h","l","c","v"]: df[k]=df[k].astype(float)
    df["t"]=pd.to_datetime(df["ot"],unit="ms")
    return df[["t","o","h","l","c","v"]]

def rsi(s,n=14):
    d=s.diff(); up=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean()
    return 100-100/(1+up/dn)

d=klines("1d"); w=klines("1w")
d["rsi"]=rsi(d.c); w["rsi"]=rsi(w.c)
c=d.c.iloc[-1]

print("== RSI at recent daily swing lows (divergence check) ==")
for dt_ in ["2026-09-14","2026-10-08","2026-10-15","2026-10-24","2026-10-30"]:
    row=d[d.t.dt.strftime("%Y-%m-%d")==dt_]
    if len(row): print(f"  {dt_}  low {row.l.iloc[0]:,.0f}  RSI {row.rsi.iloc[0]:.1f}")

print("\n== Fib of the 57,800 -> 87,396 swing (Jun->Sep) ==")
lo,hi=57800.0,87396.0
for f in [0.236,0.382,0.5,0.618,0.786]:
    print(f"  {f:.3f} retrace -> {hi-f*(hi-lo):,.0f}")

print("\n== Fib of the current drop 87,396 -> 76,326 ==")
hi2,lo2=87396.0,76326.0
for f in [0.236,0.382,0.5,0.618]:
    print(f"  {f:.3f} retrace -> {lo2+f*(hi2-lo2):,.0f}")

# Bollinger
for n,df,lb in [(20,d,"daily"),(20,w,"weekly")]:
    m=df.c.rolling(n).mean().iloc[-1]; s=df.c.rolling(n).std().iloc[-1]
    print(f"\n{lb} BB: mid {m:,.0f} upper {m+2*s:,.0f} lower {m-2*s:,.0f} width {(4*s/m)*100:.1f}%  %B {(c-(m-2*s))/(4*s)*100:.0f}")

# 200d/200w
print(f"\nprice {c:,.0f}")
print(f"weekly EMA200 {w.c.ewm(span=200,adjust=False).mean().iloc[-1]:,.0f}, weekly SMA200 {w.c.rolling(200).mean().iloc[-1]:,.0f}")
print(f"daily SMA200 {d.c.rolling(200).mean().iloc[-1]:,.0f}")
# consecutive red weeks
reds=0
for v in w.c.iloc[::-1]:
    if v < w.o.iloc[len(w)-1-reds]: reds+=1
    else: break
print(f"consecutive red weekly candles: {reds}")
# avg true range last 5 days
pc=d.c.shift(); tr=pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1)
print(f"5d avg range {tr.tail(5).mean():,.0f} | 20d avg range {tr.tail(20).mean():,.0f}")
