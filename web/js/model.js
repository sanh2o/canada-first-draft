// Pure helpers, shared with the tests.
(function (root) {
  const round = (n, s) => { const v = Math.round(n / s) * s; return v === 0 ? 0 : v; }, sign = n => n > 0 ? "+" : n < 0 ? "−" : "";
  const fine = n => { const v = round(n, 10); return sign(v) + Math.abs(v).toLocaleString("en-CA"); };
  const jobs = n => { const v = round(n, 100); return sign(v) + Math.abs(v).toLocaleString("en-CA"); }, gdp = n => { const v = Math.round(n * 100) / 100; return sign(v) + Math.abs(v).toFixed(2) + "%"; };
  const show = (k, n) => n == null ? "not yet" : k === "jobs" ? jobs(n) : gdp(n);
  const month = m => new Date(m + "-01T00:00Z").toLocaleDateString("en-CA", { month: "long", year: "numeric", timeZone: "UTC" });
  const covid = m => m >= "2020-03" && m <= "2020-12";
  const FLAT = { jobs: 500, gdp: 0.05 };
  const dir = (k, v) => Math.abs(v) < FLAT[k] ? "about flat" : v > 0 ? "a gain" : "a loss";
  const sentence = (k, r) => {
    const [m, , a, , y, now] = r, end = y ?? now, when = y == null ? "It now stands at" : "A year later it stood at", what = k === "jobs" ? "payroll jobs" : "GDP", A = dir(k, a), B = dir(k, end);
    return `First report for ${month(m)}: ${what} ${show(k, a)}. ${when} ${show(k, end)}. ` + (A === B ? "The direction held." : `What was first reported as ${A} became ${B}.`);
  };
  const api = { jobs, fine, gdp, show, month, covid, dir, sentence };
  if (typeof module !== "undefined") module.exports = api; else root.FD = api;
})(typeof self !== "undefined" ? self : this);
