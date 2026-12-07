"""Round 6b: baseline before 23-hour trading. Where in the 24-hour cycle did index returns accrue, and where does the
'night after a down day' effect sit? S&P 500 and Nasdaq 100 futures, hourly bars (Yahoo, about two years), New York time.
Segments: A 16:00-20:00 (after-hours, existed) · C 20:00-04:00 (the NEW exchange night session, incl. the 20-21 pause)
· D 04:00-09:30 (pre-market, existed) · E 09:30-16:00 (regular session). Purely descriptive: no rule is selected here."""
import json
import numpy as np, pandas as pd, yfinance as yf
out = {}
for tk in ("ES=F", "NQ=F"):
    h = yf.Ticker(tk).history(period="730d", interval="1h")
    h.index = h.index.tz_convert("America/New_York").tz_localize(None)
    px = h["Close"].copy()
    px.index = px.index + pd.Timedelta(hours=1)                       # bar close time
    px = pd.concat([h["Open"].rename(None), px]).sort_index()
    px = px[~px.index.duplicated(keep="last")]
    def at(day, hh, mm=0):
        t = pd.Timestamp(day) + pd.Timedelta(hours=hh, minutes=mm)
        s = px[(px.index <= t) & (px.index > t - pd.Timedelta(hours=3))]
        return float(s.iloc[-1]) if len(s) else np.nan
    days = pd.bdate_range(px.index[0].normalize() + pd.Timedelta(days=1), px.index[-1].normalize())
    rows = []
    for i in range(1, len(days) - 1):
        d0, d1 = days[i], days[i + 1]
        if (d1 - d0).days > 3:
            continue
        c_prev, o, c = at(days[i - 1], 16), at(d0, 9, 30), at(d0, 16)
        e20, n04, o1 = at(d0, 20), at(d1, 4), at(d1, 9, 30)
        if np.isnan([c_prev, c, e20, n04, o1]).any() or min(c_prev, c, e20, n04, o1) <= 0:
            continue
        rows.append({"day": d0, "weekend": (d1 - d0).days > 1, "day_ret": c / c_prev - 1, "A": e20 / c - 1, "C": n04 / e20 - 1, "D": o1 / n04 - 1,
                     "night": o1 / c - 1, "E_next": at(d1, 16) / o1 - 1})
    R = pd.DataFrame(rows).dropna().set_index("day")
    R = R[(R[["A", "C", "D", "night"]].abs() < 0.08).all(axis=1)]
    def st(x):
        return {"n": int(len(x)), "gem_bp": round(float(x.mean() * 1e4), 1), "t": round(float(x.mean() / x.std() * np.sqrt(len(x))), 1), "pct_pos": round(float((x > 0).mean() * 100))}
    res = {"van": str(R.index[0].date()), "tot": str(R.index[-1].date()), "dagen": len(R)}
    for lab, m in (("alle dagen", R["day_ret"] == R["day_ret"]), ("na een daldag", R["day_ret"] < 0), ("na een stijgdag", R["day_ret"] >= 0)):
        res[lab] = {seg: st(R.loc[m, col]) for seg, col in (("A 16-20u", "A"), ("C 20-04u (nieuw)", "C"), ("D 04-09:30u", "D"), ("hele nacht", "night"), ("dag erna", "E_next"))}
    res["nacht 20-04u voorspelt voorbeurs 04-09:30u (correlatie)"] = round(float(R["C"].corr(R["D"])), 3)
    res["nacht 20-04u voorspelt dag erna (correlatie)"] = round(float(R["C"].corr(R["E_next"])), 3)
    res["weekend (vr-ma) 20-04u"] = st(R.loc[R["weekend"], "C"])
    out[tk] = res
json.dump(out, open("night_segments.json", "w"), indent=1, ensure_ascii=False)
for tk, r in out.items():
    print("\n", tk, r["van"], r["tot"], r["dagen"], "dagen")
    for lab in ("alle dagen", "na een daldag", "na een stijgdag"):
        print("  ", lab, {k: (v["gem_bp"], v["t"], v["n"]) for k, v in r[lab].items()})
    print("   corr nacht->voorbeurs", r["nacht 20-04u voorspelt voorbeurs 04-09:30u (correlatie)"], "| nacht->dag", r["nacht 20-04u voorspelt dag erna (correlatie)"], "| weekend", r["weekend (vr-ma) 20-04u"])
