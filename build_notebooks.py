"""Crea el notebook único: CausalImpact en R (el original de Google) y sus dos wrappers de Python, con los mismos datos."""
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""# One method, three engines: CausalImpact in R and its two Python wrappers

Google's **CausalImpact** (R, 2014) estimates what would have happened without an intervention, using control series that the intervention did not touch, and reports the difference as the effect.
In Python there are two popular ports:

| | Engine | How it fits the model |
|---|---|---|
| **CausalImpact** (R, Google) | `bsts` | Bayesian, MCMC sampling |
| **pycausalimpact** (Willian Fuks, at Dafiti) | `statsmodels` | Maximum likelihood (UnobservedComponents) |
| **tfcausalimpact** (Willian Fuks) | TensorFlow Probability | Bayesian, variational inference by default |

Same name, same API, different engines. This notebook runs all three on the **same data with a known answer**:
`y_effect` is lifted by exactly **+10 %** after day 100, and `y_placebo` has **no effect**.
A tool you can trust finds the first and stays quiet on the second.""")

md("## Setup\nBoth Python wrappers install as `causalimpact`, so they overwrite each other in one environment. Each one lives in its own folder (`pip install --target`) and is loaded in turn.")
code("""import os, sys, json, time, importlib, warnings
import pandas as pd, numpy as np, matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
R_HOME = r"C:\\Program Files\\R\\R-4.6.2"  # R for Windows: rpy2 needs R_HOME and R's DLL folder
os.environ["R_HOME"] = R_HOME
os.environ["PATH"] = os.path.join(R_HOME, "bin", "x64") + os.pathsep + os.environ["PATH"]
os.add_dll_directory(os.path.join(R_HOME, "bin", "x64"))
LIBS = os.path.abspath("../libs")

def load_causalimpact(name):
    \"\"\"Import CausalImpact from ../libs/<name>, forgetting any version loaded before.\"\"\"
    for m in [m for m in sys.modules if m == "causalimpact" or m.startswith("causalimpact.")]:
        del sys.modules[m]
    sys.path.insert(0, os.path.join(LIBS, name))
    try:
        return importlib.import_module("causalimpact").CausalImpact
    finally:
        sys.path.pop(0)

df = pd.read_csv("../data/synthetic.csv", parse_dates=["date"]).set_index("date")
pre_period = [df.index[0], df.index[99]]
post_period = [df.index[100], df.index[-1]]
true_cum = (df["y_effect"] - df["y_placebo"]).iloc[100:].sum()
results = {}
print(f"pre: {pre_period[0].date()} to {pre_period[1].date()} · post: {post_period[0].date()} to {post_period[1].date()}")
print(f"true effect: +10.0 % (cumulative {true_cum:.0f})")""")

md("""## 0. Data quality before any model
A counterfactual is only as good as the series behind it. Before fitting anything, the input is checked with **pandera** (MIT licence):
one row per day with no gaps, no missing or negative values, and no sudden jumps in the controls during the pre-period.""")
code('''import pandera.pandas as pa
from pandera import Check

schema = pa.DataFrameSchema(
    {c: pa.Column(float, [Check.ge(0)], nullable=False) for c in ["y_effect", "y_placebo", "x1", "x2"]},
    index=pa.Index("datetime64[ns]", unique=True, name="date"),
    checks=[
        Check(lambda d: bool((d.index.to_series().diff().dropna() == pd.Timedelta("1D")).all()), error="one row per day, no gaps"),
        Check(lambda d: bool((d[["x1", "x2"]].iloc[:100].pct_change().abs().dropna() < 0.5).all().all()),
              error="no jumps over 50 % in the controls before the intervention"),
    ])
schema.validate(df, lazy=True)
print("input passes the data quality checks")''')

code("""ax = df[["y_effect", "y_placebo", "x1", "x2"]].plot(figsize=(10, 4), title="Synthetic data: target, placebo and two controls")
ax.axvline(post_period[0], color="grey", ls="--"); plt.show()""")

md("## 1. The original: CausalImpact in R\nR runs inside the notebook with `rpy2` (`%%R` cells): same data frame, no export.")
code("%load_ext rpy2.ipython\ndfr = df.reset_index().assign(date=lambda d: d['date'].dt.strftime('%Y-%m-%d'))")
code("""%%R -i dfr -o r_out
suppressMessages(library(CausalImpact))
run <- function(col) {
  set.seed(1)
  data <- zoo::zoo(cbind(dfr[[col]], dfr$x1, dfr$x2), as.Date(dfr$date))
  t0 <- Sys.time()
  imp <- CausalImpact(data, as.Date(c("2026-01-01", "2026-04-10")), as.Date(c("2026-04-11", "2026-05-20")))
  secs <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
  if (col == "y_effect") { png("../results/r_effect.png", 900, 600); print(plot(imp)); dev.off() }
  s <- imp$summary
  data.frame(series = col, rel = s["Average", "RelEffect"], lo = s["Average", "RelEffect.lower"],
             hi = s["Average", "RelEffect.upper"], p = s["Average", "p"], secs = secs)
}
r_out <- rbind(run("y_effect"), run("y_placebo"))
print(r_out)""")
code("""for _, r in r_out.iterrows():
    results[("R CausalImpact", "effect" if r["series"] == "y_effect" else "placebo")] = dict(
        rel=r["rel"], lo=r["lo"], hi=r["hi"], p=r["p"], secs=r["secs"])""")

def py_section(n, name, title):
    md(f"## {n}. {title}")
    code(f"""CausalImpact = load_causalimpact("{name}")
for series in ["y_effect", "y_placebo"]:
    t0 = time.perf_counter()
    ci = CausalImpact(df[[series, "x1", "x2"]], pre_period, post_period)
    secs = time.perf_counter() - t0
    s = ci.summary_data
    results[("{name}", "effect" if series == "y_effect" else "placebo")] = dict(
        rel=float(s.loc["rel_effect", "average"]), lo=float(s.loc["rel_effect_lower", "average"]),
        hi=float(s.loc["rel_effect_upper", "average"]), p=float(ci.p_value), secs=secs)
    if series == "y_effect":
        print(ci.summary())
        ci.plot(); plt.show()""")

md("""## 2. pycausalimpact (statsmodels)
`pycausalimpact`'s last release (0.1.1) is older than today's SciPy, and with it the model breaks:
SciPy removed the `disp` argument from `fmin_l_bfgs_b`, and the statsmodels code it relies on still passes it.
The small patch below drops that argument so the model can run. This is the hidden cost of wrappers: the method is fine, the plumbing ages.""")
code('''import scipy.optimize, statsmodels.base.optimizer as smopt
_lbfgs = scipy.optimize.fmin_l_bfgs_b
def _lbfgs_no_disp(*args, disp=None, **kwargs):
    return _lbfgs(*args, **kwargs)
smopt.optimize.fmin_l_bfgs_b = _lbfgs_no_disp''')
py_section(2, "pycausalimpact", "pycausalimpact: results")
py_section(3, "tfcausalimpact", "tfcausalimpact (TensorFlow Probability)")

md("## 4. Side by side")
code("""table = pd.DataFrame([
    {"library": lib, "series": case, "relative effect": f"{v['rel']:+.1%}",
     "95% interval": f"[{v['lo']:+.1%}, {v['hi']:+.1%}]", "p-value": round(v["p"], 3),
     "finds an effect": "yes" if v["p"] < 0.05 else "no", "seconds": round(v["secs"], 1)}
    for (lib, case), v in results.items()])
json.dump({f"{k[0]}|{k[1]}": v for k, v in results.items()}, open("../results/results.json", "w"), indent=2, default=float)
print("Truth: effect series +10.0 %, placebo series 0 %")
table""")

md("""## 5. Trust checks: can I believe this number?
None of the three libraries checks its own result. These functions do, and they work with any engine:
you give them a `fit(data, pre, post)` function that returns the relative effect, its interval and the p-value.

- **Placebo in time:** pretend the intervention happened earlier, inside the pre-period. There should be no effect.
- **Placebo in space:** run on a series the intervention did not touch. There should be no effect.
- **Leave one control out:** drop each control series. The effect should not change much.
- **Engines agree:** the three libraries should tell the same story.""")
code('''def fit_py(data, pre, post, lib="pycausalimpact"):
    CI = load_causalimpact(lib)
    s = (ci := CI(data, pre, post)).summary_data
    return dict(rel=float(s.loc["rel_effect", "average"]), lo=float(s.loc["rel_effect_lower", "average"]),
                hi=float(s.loc["rel_effect_upper", "average"]), p=float(ci.p_value))

def placebo_in_time(fit, data, n_pre, window=20, starts=(50, 60, 70, 80)):
    rows = []
    for s in starts:
        if s + window > n_pre: continue
        idx = data.index
        r = fit(data.iloc[: s + window], [idx[0], idx[s - 1]], [idx[s], idx[s + window - 1]])
        rows.append(dict(check="placebo in time", detail=f"fake start {idx[s].date()}", **r))
    return rows

def placebo_in_space(fit, data, placebo_col, controls, pre, post):
    return [dict(check="placebo in space", detail=placebo_col, **fit(data[[placebo_col] + controls], pre, post))]

def leave_one_out(fit, data, target, controls, pre, post):
    return [dict(check="leave one control out", detail=f"without {c}",
                 **fit(data[[target] + [k for k in controls if k != c]], pre, post)) for c in controls]

def trust_report(fit, data, target, controls, pre, post, n_pre, placebo_col=None, engines=None, alpha=0.05):
    base = fit(data[[target] + controls], pre, post)
    rows = [dict(check="main result", detail=target, **base)]
    rows += placebo_in_time(fit, data[[target] + controls], n_pre)
    if placebo_col: rows += placebo_in_space(fit, data, placebo_col, controls, pre, post)
    rows += leave_one_out(fit, data, target, controls, pre, post)
    rep = pd.DataFrame(rows)
    def verdict(r):
        if r["check"] in ("placebo in time", "placebo in space"):
            return "ok" if r["p"] >= alpha else "WARNING: finds an effect where there is none"
        if r["check"] == "leave one control out":
            return "ok" if abs(r["rel"] - base["rel"]) <= 0.25 * abs(base["rel"]) else "WARNING: depends on one control"
        return "effect" if r["p"] < alpha else "no clear effect"
    rep["verdict"] = rep.apply(verdict, axis=1)
    if engines:
        rels = [v["rel"] for v in engines]
        spread = max(rels) - min(rels)
        rep.loc[len(rep)] = dict(check="engines agree", detail=f"spread {spread:.1%}", rel=np.mean(rels),
                                 lo=np.nan, hi=np.nan, p=np.nan,
                                 verdict="ok" if spread <= 0.25 * abs(np.mean(rels)) else "WARNING: engines disagree")
    for c in ["rel", "lo", "hi"]: rep[c] = rep[c].map(lambda v: "" if pd.isna(v) else f"{v:+.1%}")
    rep["p"] = rep["p"].round(3)
    return rep

trust_report(fit_py, df, "y_effect", ["x1", "x2"], pre_period, post_period, n_pre=100,
             placebo_col="y_placebo", engines=[v for (lib, case), v in results.items() if case == "effect"])''')

md("""## What to check before believing a result
1. **Controls untouched.** If the intervention also moves `x1` or `x2`, the counterfactual moves with it and the effect shrinks or disappears.
2. **Pre-period fit.** If the model cannot follow the past, its "what would have happened" is a guess.
3. **Placebos.** Run it where nothing happened (other series, fake dates). A tool that finds effects there will find them everywhere.
4. **Same name, different engine.** The three libraries share an API, not a model: check the defaults and the uncertainty they report, not only the headline number.""")

nb = nbf.v4.new_notebook(); nb.cells = cells
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "notebooks/causalimpact_r_vs_python.ipynb")
print("ok: notebooks/causalimpact_r_vs_python.ipynb")
