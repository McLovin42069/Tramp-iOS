"""Qtron pattern scanner.

Every night it tests a very large, mechanically generated set of hypotheses of the form
    "be long TARGET during segment T of the trading cycle when SIGNAL did X in an earlier segment"
on two data sets: extended-hours 15-minute bars of US-listed instruments (the archive, growing since the 60-day
backfill) and two years of hourly bars of futures that already trade around the clock.

Searching this widely guarantees false positives, so the scanner is built as a funnel:
  1. SCAN      all hypotheses; keep only those that pass a false-discovery-rate correction over everything tested,
               have the same sign in both halves of the sample and beat their trading cost.
  2. FREEZE    a survivor is stored with the date it was found; its definition never changes afterwards.
  3. LIVE TEST only days AFTER that date count. Confirmed when the live record itself is convincing, rejected when
               it turns negative. Nothing is a signal before stage 3.

The trading cycle of day D runs from the previous close to the close of D (New York time):
    NB 16:00-20:00 · NACHT 20:00-04:00 (exchange night session since 6 Dec 2026) · VB 04:00-09:30 ·
    OPEN 09:30-10:30 · MIDDAG 10:30-15:00 · SLOT 15:00-16:00
Pure pandas/numpy/SQLite; run by the collector, read by the app."""
import json
import math
import numpy as np
import pandas as pd
import store

SEGS = ["NB", "NACHT", "VB", "OPEN", "MIDDAG", "SLOT"]
SEG_NL = {"NB": "nabeurs", "NACHT": "nachtsessie", "VB": "voorbeurs", "OPEN": "openingsuur", "MIDDAG": "middag", "SLOT": "slotuur"}
SEG_BE = {"NB": ("22:00", "02:00"), "NACHT": ("02:00", "10:00"), "VB": ("10:00", "15:30"), "OPEN": ("15:30", "16:30"), "MIDDAG": ("16:30", "21:00"),
          "SLOT": ("21:00", "22:00")}                       # Belgian clock time (New York + 6 h)
CONDS = {"up": "steeg", "down": "daalde", "up1": "sterk steeg (meer dan 1 standaardafwijking)", "down1": "sterk daalde (meer dan 1 standaardafwijking)"}
LEADERS = ["SPY", "QQQ", "TLT", "GLD", "USO", "UUP", "HYG"]
FUT = ["ES=F", "NQ=F", "RTY=F", "GC=F", "CL=F", "ZN=F", "BTC-USD"]
NIGHT_LAUNCH = pd.Timestamp("2026-12-07")                  # first cycle that contains an exchange night session
COST_BP = {"etf_reg": 3.0, "etf_ext": 8.0, "stk_reg": 6.0, "stk_ext": 15.0, "fut": 1.5}     # round trip, basis points
MIN_N, Q_MAX, MAX_ACTIVE = 25, 0.10, 60
LIVE_MIN, LIVE_REJECT = 30, 40


# ── 1. bars -> segment returns ───────────────────────────────────────────────────────────────────
def segment_returns(bars):
    """bars: long frame [ts (New York, naive), ticker, o, c]. Returns {segment: DataFrame [cycle day x ticker]} of simple returns.
    A segment without bars (the night session, until the data vendor carries it) is bridged: its end price is the first
    price of the next segment, so NACHT still measures the full move between 20:00 and 04:00."""
    b = bars[["ts", "ticker", "o", "c"]].dropna()
    m = b["ts"].dt.hour * 60 + b["ts"].dt.minute
    seg = np.select([m < 240, m < 570, m < 630, m < 900, m < 960, m < 1200], [1, 2, 3, 4, 5, 0], 1)        # 20:00-24:00 is NACHT too
    late = (m >= 960).values                                # from 16:00 on, a bar belongs to the next day's cycle
    day = b["ts"].dt.normalize()
    cyc = day.where(~late, day + pd.offsets.BDay(1))
    g = b.assign(seg=seg, cyc=cyc.values).sort_values("ts").groupby(["ticker", "cyc", "seg"], sort=False).agg(fo=("o", "first"), lc=("c", "last"))
    lc, fo = g["lc"].unstack("seg"), g["fo"].unstack("seg")
    for k in range(6):
        if k not in lc:
            lc[k], fo[k] = np.nan, np.nan
    lc, fo = lc[list(range(6))].sort_index(), fo[list(range(6))].sort_index()
    end = lc.copy()
    end[1] = lc[1].fillna(fo[2])                            # night bridged by the pre-market open
    end[0] = lc[0]
    prev_close = end[5].groupby(level="ticker").shift(1)    # yesterday's 16:00
    base = pd.concat([prev_close, end[0].fillna(prev_close), end[1], end[2].fillna(end[1]), end[3], end[4]], axis=1)
    base.columns = range(6)
    ret = end / base - 1
    ret[0] = ret[0].where(lc[0].notna())                    # no after-hours trade: no observation, rather than a zero
    out = {}
    for k, name in enumerate(SEGS):
        r = ret[k].unstack("ticker")
        out[name] = r.where(r.abs() < 0.25)                 # bad prints
    return out


def add_baskets(R, groups, min_n=10):
    """Equal-weight sector baskets ('@Technology', ...) from the single stocks in R."""
    for g in sorted(set(groups.dropna())):
        cols = [t for t in groups.index[groups == g] if t in R["SLOT"].columns]
        if len(cols) >= min_n:
            for s in SEGS:
                x = R[s][cols]
                R[s]["@" + g] = x.mean(axis=1).where(x.notna().sum(axis=1) >= min_n)
    return R


# ── 2. hypotheses ────────────────────────────────────────────────────────────────────────────────
def _cond(S, c):
    if c == "up":
        return S > 0
    if c == "down":
        return S < 0
    z = S / S.rolling(20, min_periods=10).std().shift(1)
    return z > 1 if c == "up1" else z < -1


def _stat(Y, M=None):
    """Column-wise statistics of the returns Y on the days the mask M is true. For a conditional rule the t-statistic is
    that of the DIFFERENCE between active and inactive days (Welch): a rule must add something to simply always holding
    the target in that segment, otherwise a market that happened to drift up would pass as a pattern."""
    import warnings
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        X = Y if M is None else np.where(M, Y, np.nan)
        n = np.sum(~np.isnan(X), axis=0)
        mean, var = np.nanmean(X, axis=0), np.nanvar(X, axis=0, ddof=1)
        h = X.shape[0] // 2
        m1, m2 = np.nanmean(X[:h], axis=0), np.nanmean(X[h:], axis=0)
        if M is None:
            t, edge = mean / np.sqrt(var / n), mean
        else:
            Z = np.where(M, np.nan, Y)
            n0 = np.sum(~np.isnan(Z), axis=0)
            mean0, var0 = np.nanmean(Z, axis=0), np.nanvar(Z, axis=0, ddof=1)
            edge = mean - mean0
            t = np.where(n0 >= 10, edge / np.sqrt(var / n + var0 / np.maximum(n0, 1)), np.nan)
            z1, z2 = np.nanmean(Z[:h], axis=0), np.nanmean(Z[h:], axis=0)
            m1, m2 = np.where(m1 - z1 > 0, m1, -np.abs(m1)), np.where(m2 - z2 > 0, m2, -np.abs(m2))    # each half must beat its own inactive days
    return n, mean, t, m1, m2, edge


def scan(R, targets, kind, dataset):
    """All hypotheses on one data set. Returns a frame with one row per hypothesis that has at least MIN_N active days."""
    idx = R["SLOT"].index
    targets = [t for t in targets if t in R["SLOT"].columns]
    T = {s: R[s].reindex(columns=targets) for s in SEGS}
    dow = pd.Series(idx.dayofweek, index=idx)
    rows = []

    def add(Y, M, tseg, sig, sseg, lag, cond, cols):
        n, mean, t, m1, m2, edge = _stat(Y, M)
        for j in np.flatnonzero((n >= MIN_N) & np.isfinite(t)):
            rows.append((cols[j], tseg, sig, sseg, lag, cond, int(n[j]), mean[j], t[j], m1[j], m2[j], edge[j]))

    for j, tseg in enumerate(SEGS):
        Y = T[tseg].values
        add(Y, None, tseg, "altijd", "", 0, "", targets)
        for d in range(5):                                   # day of the week
            add(Y, np.broadcast_to((dow == d).values[:, None], Y.shape), tseg, "weekdag", "", 0, str(d), targets)
        for k in range(1, 6):                                # the five segments that precede the target within 24 hours
            i = (j - k) % 6
            lag = 0 if j - k >= 0 else 1
            sseg = SEGS[i]
            own = T[sseg].shift(lag)
            for c in CONDS:
                add(Y, _cond(own, c).values, tseg, "zelf", sseg, lag, c, targets)
                for L in LEADERS if dataset == "ext" else FUT:
                    if L in R[sseg].columns:
                        mk = _cond(R[sseg][L].shift(lag), c).reindex(idx).fillna(False).values
                        keep = [q for q, t_ in enumerate(targets) if t_ != L]
                        add(Y[:, keep], np.broadcast_to(mk[:, None], (len(mk), len(keep))), tseg, L, sseg, lag, c, [targets[q] for q in keep])
    H = pd.DataFrame(rows, columns=["target", "tseg", "sig", "sseg", "lag", "cond", "n", "mean", "t", "m1", "m2", "edge"])
    if H.empty:
        return H
    H["dataset"] = dataset
    ext = H["tseg"].isin(["NB", "NACHT", "VB"])
    if dataset == "fut":
        H["cost_bp"] = COST_BP["fut"]
    else:
        stk = H["target"].map(lambda t_: kind.get(t_, "etf") == "stk")
        H["cost_bp"] = np.select([stk & ext, stk, ext], [COST_BP["stk_ext"], COST_BP["stk_reg"], COST_BP["etf_ext"]], COST_BP["etf_reg"])
    H["mean_bp"] = H["mean"] * 1e4
    H["net_bp"] = H["mean_bp"] - H["cost_bp"]
    H["p"] = H["t"].map(lambda v: math.erfc(abs(v) / math.sqrt(2)) if np.isfinite(v) else 1.0)
    H["id"] = [f"{dataset}|{a}|{b}|{c}|{d}|{e}|{f}" for a, b, c, d, e, f in zip(H["target"], H["tseg"], H["sig"], H["sseg"], H["lag"], H["cond"])]
    return H


def fdr(H):
    """Benjamini-Hochberg q-values over ALL hypotheses tested in this run."""
    if H.empty:
        return H
    p = H["p"].values
    o = np.argsort(p)
    q = p[o] * len(p) / (np.arange(len(p)) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    H = H.copy()
    H.loc[H.index[o], "q"] = np.minimum(q, 1.0)
    return H


def survivors(H):
    """Long-only rules that pass the false-discovery correction, hold in both halves and earn more than they cost."""
    if H.empty:
        return H
    ok = (H["q"] < Q_MAX) & (H["t"] > 0) & (H["mean"] > 0) & (H["m1"] > 0) & (H["m2"] > 0) & (H["net_bp"] > 0)
    S = H[ok].sort_values("t", ascending=False)
    return S.groupby(["target", "tseg"], sort=False).head(2)          # at most two variants of the same trade


# ── 3. evaluating one frozen rule ────────────────────────────────────────────────────────────────
def rule_returns(R, hid):
    """Daily returns of one frozen rule (NaN = inactive) and its signal mask, from segment returns."""
    dataset, target, tseg, sig, sseg, lag, cond = hid.split("|")
    if target not in R[tseg].columns:
        return None, None
    y = R[tseg][target]
    if sig == "altijd":
        mk = pd.Series(True, index=y.index)
    elif sig == "weekdag":
        mk = pd.Series(y.index.dayofweek == int(cond), index=y.index)
    else:
        src = target if sig == "zelf" else sig
        if src not in R[sseg].columns:
            return None, None
        mk = _cond(R[sseg][src].shift(int(lag)), cond).reindex(y.index).fillna(False)
    return y.where(mk), mk


def describe(hid, names=None):
    """Plain-language description and trading instruction of a rule."""
    dataset, target, tseg, sig, sseg, lag, cond = hid.split("|")
    nm = (names or {}).get(target, target)
    tn = f"{target} ({nm})" if nm != target and not target.startswith("@") else ("sectormandje " + target[1:] if target.startswith("@") else target)
    a, b = SEG_BE[tseg]
    when = f"in de {SEG_NL[tseg]} ({a}–{b} onze tijd)"
    if sig == "altijd":
        why = "elke handelsdag"
    elif sig == "weekdag":
        why = "alleen op " + ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag"][int(cond)]
    else:
        who = "het zelf" if sig == "zelf" else sig
        why = f"als {who} in de {SEG_NL[sseg]}{' van de vorige cyclus' if lag == '1' else ''} {CONDS[cond]}"
    return f"Long {tn} {when}, {why}", f"Koop om {a}, verkoop om {b} (Belgische tijd){'' if tseg not in ('NB', 'NACHT', 'VB') else '; alleen met limietorders'}"


# ── 4. the nightly run ───────────────────────────────────────────────────────────────────────────
def _load_ext(tickers, months=4):
    d = store.ARCHIVE_DIR / "intraday_15m_ext"
    if not d.exists():
        return None
    parts = [pd.read_pickle(f) for f in sorted(d.glob("*.pkl"))[-months:]]
    if not parts:
        return None
    b = pd.concat(parts, ignore_index=True)
    b = b[b["ticker"].isin(set(tickers))].drop_duplicates(["ts", "ticker"], keep="last")
    return b


def _load_fut():
    import yfinance as yf
    got = store.disk("scan_fut.pkl", 20)
    if got is not None:
        return got
    rows = []
    for t in FUT:
        try:
            h = yf.Ticker(t).history(period="730d", interval="1h")
            if h is None or h.empty:
                continue
            ix = h.index.tz_convert("America/New_York").tz_localize(None)
            rows.append(pd.DataFrame({"ts": ix, "ticker": t, "o": h["Open"].values, "c": h["Close"].values}))
        except Exception:
            continue
    if not rows:
        return store.disk("scan_fut.pkl")
    b = pd.concat(rows, ignore_index=True)
    wd, hr = b["ts"].dt.dayofweek, b["ts"].dt.hour
    b = b[(wd < 5) | ((wd == 6) & (hr >= 18))]            # weekend bars of bitcoin fall outside the cycle; Sunday evening opens Monday's
    store.disk_save("scan_fut.pkl", b)
    return b


def _regime_shift(R, cols):
    """Before/after the start of exchange night trading: mean and volatility per segment for a few broad instruments."""
    out = []
    for t in cols:
        for s in SEGS:
            if t not in R[s].columns:
                continue
            x = R[s][t].dropna()
            a, b = x[x.index < NIGHT_LAUNCH], x[x.index >= NIGHT_LAUNCH]
            if len(a) < 15 or len(b) < 1:
                continue
            se = math.sqrt(a.var() / len(a) + (b.var() / len(b) if len(b) > 1 else a.var()))
            out.append({"instrument": t, "segment": s, "dagen_voor": int(len(a)), "dagen_na": int(len(b)), "gem_voor_bp": round(float(a.mean() * 1e4), 1),
                        "gem_na_bp": round(float(b.mean() * 1e4), 1), "vol_voor_bp": round(float(a.std() * 1e4), 1),
                        "vol_na_bp": round(float(b.std() * 1e4), 1) if len(b) > 1 else None,
                        "t_verschil": round(float((b.mean() - a.mean()) / se), 1) if se > 0 and len(b) >= 10 else None})
    return out


def run(meta, today=None):
    """One complete scanner run. meta: the universe table (index ticker; columns cls, group, name, core)."""
    today = pd.Timestamp(today or pd.Timestamp.today()).normalize()
    note, sets = {}, {}
    us = [t for t in meta.index if "." not in t and "=" not in t and "^" not in t and not t.endswith("-USD")]
    b = _load_ext(us)
    if b is not None and len(b):
        R = segment_returns(b)
        stocks = [t for t in us if meta.at[t, "cls"] == "US Stocks"]
        R = add_baskets(R, meta.loc[[t for t in stocks if t in R["SLOT"].columns], "group"])
        etfs = [t for t in us if bool(meta.at[t, "core"])]
        big = [t for t in stocks if not bool(meta.at[t, "core"])][:40]      # the universe file is ordered by size
        targets = etfs + big + [c for c in R["SLOT"].columns if str(c).startswith("@")]
        kind = {**{t: "etf" for t in etfs}, **{t: "stk" for t in big}, **{c: "stk" for c in R["SLOT"].columns if str(c).startswith("@")}}
        sets["ext"] = (R, targets, kind)
        note["ext_dagen"] = int(R["SLOT"].notna().any(axis=1).sum())
        note["nacht_dagen"] = int((R["SLOT"].index >= NIGHT_LAUNCH).sum())
        store.write("INSERT OR REPLACE INTO settings VALUES (?,?)", [("regime_shift", json.dumps(_regime_shift(R, ["SPY", "QQQ", "IWM", "TLT", "GLD", "@Technology"])))])
    try:
        fb = _load_fut()
    except Exception:
        fb = None
    if fb is not None and len(fb):
        Rf = segment_returns(fb)
        sets["fut"] = (Rf, [t for t in FUT if t in Rf["SLOT"].columns], {})
        note["fut_dagen"] = int(Rf["SLOT"].notna().any(axis=1).sum())
    if not sets:
        note["fout"] = "geen data"
        return note

    # (a) forward log of rules that were frozen earlier: only cycles after the day they were found
    old = store.read("SELECT id, found, status FROM scan_candidates")
    fwd_rows = []
    for _, c in old.iterrows():
        ds = c["id"].split("|")[0]
        if ds not in sets:
            continue
        r, mk = rule_returns(sets[ds][0], c["id"])
        if r is None:
            continue
        seg = r[r.index > pd.Timestamp(c["found"])].dropna()
        fwd_rows += [(c["id"], str(d.date()), float(v)) for d, v in seg.items()]
    if fwd_rows:
        store.write("INSERT OR IGNORE INTO scan_forward VALUES (?,?,?)", fwd_rows)

    # (b) scan everything, correct for the number of hypotheses, freeze the survivors
    tested, new = 0, 0
    known = set(old["id"]) if len(old) else set()
    active = int((old["status"].isin(["IN TEST", "BEVESTIGD"])).sum()) if len(old) else 0
    for ds, (R, targets, kind) in sets.items():
        H = fdr(scan(R, targets, kind, ds))
        tested += len(H)
        S = survivors(H)
        note[f"{ds}_getest"], note[f"{ds}_door_de_zeef"] = int(len(H)), int(len(S))
        ins = []
        for _, h in S.iterrows():
            if h["id"] in known or active + len(ins) >= MAX_ACTIVE:
                continue
            ins.append((h["id"], ds, str(today.date()), int(h["n"]), float(h["mean_bp"]), float(h["t"]), float(h["q"]), float(h["net_bp"]), "IN TEST"))
        if ins:
            store.write("INSERT OR IGNORE INTO scan_candidates(id, dataset, found, n, mean_bp, t, q, net_bp, status) VALUES (?,?,?,?,?,?,?,?,?)", ins)
            new += len(ins)
            active += len(ins)
    note["getest"], note["nieuw"] = tested, new

    # (c) status from the live record alone, and whether each rule is active right now
    cand = store.read("SELECT id, found, net_bp, mean_bp, status FROM scan_candidates")
    upd = []
    for _, c in cand.iterrows():
        f = store.read("SELECT ret FROM scan_forward WHERE id=?", (c["id"],))
        n = len(f)
        cost = float(c["mean_bp"] - c["net_bp"])
        m = float(f["ret"].mean() * 1e4) if n else None
        t = float(f["ret"].mean() / f["ret"].std() * math.sqrt(n)) if n > 2 and f["ret"].std() > 0 else None
        status = c["status"]
        if n >= LIVE_MIN and t is not None and t > 2 and m - cost > 0:
            status = "BEVESTIGD"
        elif n >= LIVE_REJECT and m is not None and m - cost < 0:
            status = "VERWORPEN"
        elif status != "VERWORPEN":
            status = "IN TEST"
        now, last_sig = 0, None
        ds = c["id"].split("|")[0]
        if ds in sets:
            r, mk = rule_returns(sets[ds][0], c["id"])
            if mk is not None and mk.any():
                last_sig = str(mk[mk].index[-1].date())
                now = int(bool(mk.iloc[-1]) and pd.isna(sets[ds][0][c["id"].split("|")[2]][c["id"].split("|")[1]].iloc[-1]))
        upd.append((status, n, m, t, last_sig, now, c["id"]))
    if upd:
        store.write("UPDATE scan_candidates SET status=?, fwd_n=?, fwd_mean_bp=?, fwd_t=?, last_signal=?, active_now=? WHERE id=?", upd)
    store.write("INSERT OR REPLACE INTO scan_runs VALUES (?,?,?,?)", [(str(today.date()), tested, new, json.dumps(note))])
    return note
