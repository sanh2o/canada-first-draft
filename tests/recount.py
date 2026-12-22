#!/usr/bin/env python3
"""Recount the headline from the raw extracts by another route: read levels straight from the release strings, no shared code. Exits 1 on mismatch."""
import csv, datetime as dt, gzip, json, pathlib, statistics
H = pathlib.Path(__file__).resolve().parents[1]; DER = pathlib.Path.home() / "canadadata/derived/23_stat_vintage"; D = json.loads((H / "web/data/study.json").read_text()); bad = []
for k, col, want, ri in (("jobs", 4, "Industrial aggregate including unclassified businesses [00-91N]", 5), ("gdp", 5, "All industries [T001]", 6)):
    lev = {}
    for r in csv.DictReader(gzip.open(DER / f"{k}.csv.gz", "rt"), fieldnames=[str(i) for i in range(20)]):
        if r[str(col)] == want and (k == "jobs" or r["4"] == "Chained (2017) dollars") and r[str(ri + 7)]: lev[(dt.datetime.strptime(r[str(ri)], "%B %d, %Y").date(), r["0"])] = float(r[str(ri + 7)])
    rel = sorted({a for a, _ in lev}); months = sorted({m for _, m in lev}); at = {}
    for a, m in lev: at.setdefault(m, []).append(a)
    for m, first, *_ in [(r[0], *r[2:]) for r in D[k]["rows"]]:
        p = months[months.index(m) - 1]; a = min(at[m]); ch = lambda d: lev[(d, m)] - lev[(d, p)] if k == "jobs" else 100 * (lev[(d, m)] / lev[(d, p)] - 1); i = rel.index(a); row = next(r for r in D[k]["rows"] if r[0] == m)
        if a.isoformat() != row[1] or abs(ch(a) - row[2]) > 1e-3: bad.append((k, m, a, ch(a), row))
        if (i + 12 < len(rel)) != (row[4] is not None) or (row[4] is not None and abs(ch(rel[i + 12]) - row[4]) > 1e-3): bad.append((k, m, "year", row))
    d = [r[4] - r[2] for r in D[k]["rows"] if r[4] is not None and not "2020-03" <= r[0] <= "2020-12"]; S = D[k]["summary"]
    if len(d) != S["n"] or sum(x > 0 for x in d) != S["up"] or abs(statistics.mean(d) - S["mean"]) > (0.6 if k == "jobs" else 0.0006): bad.append((k, "summary"))
    print(k, len(rel), "releases", len(D[k]["rows"]), "months", "up", sum(x > 0 for x in d), "of", len(d), "mean", round(statistics.mean(d), 3), "newest level", lev[(rel[-1], months[-1])] if (rel[-1], months[-1]) in lev else None)
print("PASS" if not bad else bad[:6]); raise SystemExit(bool(bad))
