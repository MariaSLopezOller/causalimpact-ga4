"""Datos sintéticos con un efecto conocido (+10 % en el periodo posterior) y una serie placebo sin efecto."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n, pre_n = 140, 100
t = np.arange(n)
x1 = 100 + 10*np.sin(2*np.pi*t/7) + 0.1*t + rng.normal(0, 2, n)
x2 = 50 + 5*np.sin(2*np.pi*t/7 + 1) + rng.normal(0, 1.5, n)
y = 1.2*x1 + 0.8*x2 + rng.normal(0, 3, n)
y_effect = y.copy(); y_effect[pre_n:] *= 1.10
df = pd.DataFrame({'date': pd.date_range('2026-01-01', periods=n, freq='D'),
                   'y_effect': y_effect.round(2), 'y_placebo': y.round(2), 'x1': x1.round(2), 'x2': x2.round(2)})
df.to_csv('data/synthetic.csv', index=False)
true_abs = (y_effect[pre_n:] - y[pre_n:]).sum()
print(f"guardado data/synthetic.csv · efecto real acumulado {true_abs:.1f} (+10.0 %)")
