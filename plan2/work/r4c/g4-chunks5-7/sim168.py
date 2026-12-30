import numpy as np
rng = np.random.default_rng(5)
N = 400000
def beyond(ch, centre_all):
    cur, earlier = ch[:, 0], ch[:, 1:]
    m = np.median(ch if centre_all else earlier, axis=1)
    return (np.abs(cur - m)[:, None] > np.abs(earlier - m[:, None])).all(axis=1)
for n in (4, 9, 12, 19):
    V = np.exp(rng.normal(0, 0.0113, (N, n + 2)))
    ch = V[:, :-1] / V[:, 1:] - 1
    X = rng.normal(0, 0.02, (N, n + 1))
    print(n, "nominal", round(100/(n+1), 1),
          "indep levels: centre incl. current", round(100*beyond(ch, True).mean(), 1), "centre earlier only", round(100*beyond(ch, False).mean(), 1),
          "| exchangeable: centre incl.", round(100*beyond(X, True).mean(), 1), "earlier only", round(100*beyond(X, False).mean(), 1))
