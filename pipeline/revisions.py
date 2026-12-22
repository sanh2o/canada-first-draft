#!/usr/bin/env python3
"""How far do first figures move? Reads the extracts in ~/canadadata/derived/23_stat_vintage, writes results/revisions.json. Standard library only."""
import csv, datetime as dt, gzip, json, pathlib, random
HERE = pathlib.Path(__file__).resolve().parents[1]; DER = pathlib.Path.home() / "canadadata/derived/23_stat_vintage"
LATER, BLOCK, BOOT = 12, 6, 2000; COVID = {f"2020-{m:02d}" for m in range(3, 13)}
prev = lambda m: f"{int(m[:4]) - (m[5:] == '01')}-{(int(m[5:]) - 2) % 12 + 1:02d}"

def load(name, keep, ri):
    out = {}                                            # series -> release date -> month -> value
    for r in csv.reader(gzip.open(DER / f"{name}.csv.gz", "rt")):
        s = keep(r); v = r[ri + 7]
        if s and v: out.setdefault(s, {}).setdefault(dt.datetime.strptime(r[ri], "%B %d, %Y").date().isoformat(), {})[r[0]] = float(v)
    return out
def rows(rel, diff):
    """diff=False: month-on-month growth in %. diff=True: change in persons."""
    R = sorted(rel); g = lambda k, m: None if m not in rel[R[k]] or prev(m) not in rel[R[k]] else (rel[R[k]][m] - rel[R[k]][prev(m)] if diff else 100 * (rel[R[k]][m] / rel[R[k]][prev(m)] - 1)); out = []
    for k in range(1, len(R)):
        for m in sorted(set(rel[R[k]]) - set(rel[R[k - 1]])):      # months first seen in this release; the first release itself is skipped (no "before")
            if m < max(rel[R[k - 1]]): continue
            out.append(dict(m=m, rel=R[k], first=g(k, m), next=g(k + 1, m) if k + 1 < len(R) else None, year=g(k + LATER, m) if k + LATER < len(R) else None, now=g(len(R) - 1, m)))
    return out
def summary(rs, nd):
    x = [(r["first"], r["year"]) for r in rs if r["m"] not in COVID and r["first"] is not None and r["year"] is not None]; d = [b - a for a, b in x]; n = len(d); g = random.Random(5)
    def st(i): v = [d[k] for k in i]; return sum(v) / len(v), sum(map(abs, v)) / len(v)
    starts = range(n - BLOCK + 1); bs = [st([s + j for s in (g.choice(starts) for _ in range(n // BLOCK)) for j in range(BLOCK)]) for _ in range(BOOT)]; ci = lambda k: [round(sorted(b[k] for b in bs)[int(q * BOOT)], nd) for q in (.025, .975)]
    mean, mae = st(range(n)); same = lambda a, b: (round(a, 1) > 0) - (round(a, 1) < 0) == (round(b, 1) > 0) - (round(b, 1) < 0)
    return dict(n=n, first_month=min(r["m"] for r in rs if r["year"] is not None), last_month=max(r["m"] for r in rs if r["year"] is not None), mean=round(mean, nd), mean_ci=ci(0), abs=round(mae, nd), abs_ci=ci(1), up=sum(v > 0 for v in d), typical_first=round(sum(abs(a) for a, _ in x) / n, nd), sign_changed=sum(not same(a, b) for a, b in x), opposite=sum(a * b < 0 and abs(round(a, 1)) > 0 and abs(round(b, 1)) > 0 for a, b in x))
def main():
    gdp = load("gdp", lambda r: r[5] if r[4].startswith("Chained") else None, 6); jobs = load("jobs", lambda r: r[4], 5); out = {}
    for name, data, diff, nd in (("gdp", gdp, False, 3), ("jobs", jobs, True, 0)):
        out[name] = {}
        for s, rel in data.items():
            rs = rows(rel, diff)
            if sum(r["year"] is not None and r["first"] is not None for r in rs) < 60: print("too few", name, s, len(rel)); continue
            out[name][s] = dict(releases=len(rel), summary=summary(rs, nd), rows=[{k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rs])
    (HERE / "results/revisions.json").write_text(json.dumps(out, separators=(",", ":")))
    for name in out:
        for s, d in sorted(out[name].items(), key=lambda t: -abs(t[1]["summary"]["mean"])): print(name, s[:60], d["releases"], {k: v for k, v in d["summary"].items() if k not in ("first_month", "last_month")})
    for name, s in (("gdp", "All industries [T001]"), ("jobs", "Industrial aggregate including unclassified businesses [00-91N]")): print(name, out[name][s]["rows"][:3], out[name][s]["rows"][-15:-10])
if __name__ == "__main__": main()
