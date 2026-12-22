#!/usr/bin/env python3
"""results/revisions.json -> web/data/study.json. Standard library only."""
import datetime as dt, json, pathlib, re
H = pathlib.Path(__file__).resolve().parents[1]; D = json.loads((H / "results/revisions.json").read_text()); HEAD = dict(jobs="Industrial aggregate including unclassified businesses [00-91N]", gdp="All industries [T001]")
COVID = {f"2020-{m:02d}" for m in range(3, 13)}; OWN = {"jobs": ("Industrial aggregate excluding",), "gdp": ("Business sector industries",)}
name = lambda s: re.sub(r" \[.*", "", s)
def means(rows, f):
    x = [r for r in rows if r["first"] is not None and r["year"] is not None and f(r["m"])]; n = len(x); d = [r["year"] - r["first"] for r in x]
    return dict(n=n, first=sum(r["first"] for r in x) / n, year=sum(r["year"] for r in x) / n, next=sum(r["next"] for r in x) / n, up=sum(v > 0 for v in d), mean=sum(d) / n, next_share=sum(r["next"] - r["first"] for r in x) / sum(d))
out = dict(built=dt.date.today().isoformat(), checks=json.loads((H / "config/hand_checks.json").read_text())["rows"])
for k in ("jobs", "gdp"):
    h = D[k][HEAD[k]]; R = h["rows"]
    out[k] = dict(releases=h["releases"], summary=h["summary"], main=means(R, lambda m: m not in COVID), strict=means(R, lambda m: not "2020-03" <= m <= "2021-12"), years=[dict(y=y, **means(R, lambda m: m[:4] == str(y))) for y in range(2015, 2026)],
                  rows=[[r["m"], r["rel"], r["first"], r["next"], r["year"], r["now"]] for r in R], sectors=[dict(n=name(s), **{q: v["summary"][q] for q in ("n", "mean", "mean_ci", "abs", "up", "typical_first")}) if False else dict(name=name(s), **{q: v["summary"][q] for q in ("n", "mean", "mean_ci", "abs", "up", "typical_first")}) for s, v in D[k].items() if s != HEAD[k] and not s.startswith(OWN[k])])
f = lambda o: {k: f(v) for k, v in o.items()} if isinstance(o, dict) else [f(v) for v in o] if isinstance(o, list) else round(o, 4) if isinstance(o, float) else o
(H / "web/data/study.json").write_text(json.dumps(f(out), separators=(",", ":")))
for k in ("jobs", "gdp"): print(k, f(out[k]["main"]), f(out[k]["strict"]), out[k]["summary"])
