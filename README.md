# CausalImpact in R and its two Python wrappers, on data with a known answer

One Jupyter notebook (`notebooks/causalimpact_r_vs_python.ipynb`) runs Google's CausalImpact (R, through rpy2) and the two Python ports, pycausalimpact and tfcausalimpact, on the same synthetic data: a +10 % lift and a placebo series with no lift. It adds data quality checks (pandera) before the model and trust checks after it (placebos in time and space, leave one control out, agreement between engines).

## Setup (Windows, Python 3.12, R 4.6.2)
```
python -m venv .venv
.venv/Scripts/python -m pip install jupyter nbconvert ipykernel pandas numpy matplotlib "statsmodels==0.14.4" setuptools tensorflow tensorflow-probability tf-keras rpy2 pandera
.venv/Scripts/python -m pip install --no-deps --target libs/pycausalimpact pycausalimpact==0.1.1
.venv/Scripts/python -m pip install --no-deps --target libs/tfcausalimpact tfcausalimpact==0.0.19
Rscript -e 'install.packages("CausalImpact")'
python make_data.py && .venv/Scripts/python build_notebooks.py
```
Both Python ports install as `causalimpact`, so each lives in its own folder under `libs/` and the notebook loads them in turn.

## Known issues
- pycausalimpact 0.1.1 with current SciPy: `fmin_l_bfgs_b() got an unexpected keyword argument 'disp'`. The notebook patches it.
- rpy2 3.6.9 on Windows without Rtools: `IndexError` in `rpy2/rinterface_lib/openrlib.py` (R CMD config returns nothing). Local fix: catch `IndexError` next to `CalledProcessError` in that file. R's `bin/x64` must also be on the DLL path (done in the notebook).
- tfcausalimpact on Python 3.12 needs `setuptools` (distutils).
