"""Survey-bias-corrected test for clustering of distant TNO orbits.

Method: Brown (2017, AJ 154, 65) / Brown & Batygin (2019, AJ 157, 62).
- Tracers: each distant object a survey detected marks a sky cell it searched (heliocentric
  ecliptic position at detection) and a depth reached there. The depth is the object's predicted
  V = H + 5 log10(r (r-1)) at that moment.
- For each test object, keep (a, e, i, H) fixed and randomize the orientation (Omega, omega) and
  the orbital phase (time-weighted). Weight each sample by the number of tracers in its sky cell
  that are at least as faint as the sample would be. The weighted samples give the distribution
  of (varpi, pole) that this survey alone would produce for that object.
- Null hypothesis: every object draws (varpi, pole) from its own bias distribution. Statistic:
  the mean over objects of the 4-vector (cos varpi, sin varpi, pole_x, pole_y), using
  pole = (sin i sin Om, -sin i cos Om). Significance comes from the Mahalanobis distance of the
  observed mean from the null distribution. Also reported: varpi-only (2D) and pole-only (2D).
"""
import numpy as np, healpy as hp

NSIDE = 16                      # ~3.7 deg cells: larger than the geocentric/heliocentric parallax at r > 30 au
K = 0.01720209895               # Gaussian gravitational constant, au^1.5/day

def kepler_E(M, e):
    E = np.where(e < 0.8, M, np.pi * np.ones_like(M))
    for _ in range(100):
        dE = (E - e * np.sin(E) - M) / (1 - e * np.cos(E)); E = E - dE
        if np.max(np.abs(dE)) < 1e-12: break
    return E

def helio_ecl(a, e, inc, Om, w, M):
    """Heliocentric ecliptic lon, lat (deg) and r (au) from elements (angles in deg)."""
    a, e = np.asarray(a, float), np.asarray(e, float)
    E = kepler_E(np.radians(M) % (2 * np.pi), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = a * (1 - e * np.cos(E))
    return _pos(r, nu, np.radians(inc), np.radians(Om), np.radians(w))

def _pos(r, nu, i, Om, w):
    u = w + nu
    x = r * (np.cos(Om) * np.cos(u) - np.sin(Om) * np.sin(u) * np.cos(i))
    y = r * (np.sin(Om) * np.cos(u) + np.cos(Om) * np.sin(u) * np.cos(i))
    z = r * np.sin(u) * np.sin(i)
    return np.degrees(np.arctan2(y, x)) % 360, np.degrees(np.arcsin(z / r)), r

def mag(H, r):
    return H + 5 * np.log10(r * np.clip(r - 1, 1e-3, None))

class Tracers:
    """Per-HEALPix-cell sorted depths of the survey's detections of distant objects."""
    def __init__(self, lon, lat, V):
        pix = hp.ang2pix(NSIDE, lon, lat, lonlat=True)
        self.cells = {}
        for p in np.unique(pix): self.cells[p] = np.sort(V[pix == p])
        self.n = len(V)
    def count_fainter(self, pix, V):
        out = np.zeros(len(V))
        for p in np.unique(pix):
            s = self.cells.get(p)
            if s is None: continue
            m = pix == p
            out[m] = len(s) - np.searchsorted(s, V[m], side='left')
        return out

def bias_samples(a, e, inc, H, tr, rng, N=400_000, rmax=200.0):
    """Weighted orientation samples for one object -> (varpi, Om, weights)."""
    if a * (1 + e) <= rmax: numax = np.pi
    else: numax = np.arccos(np.clip((a * (1 - e * e) / rmax - 1) / e, -1, 1))
    nu = rng.uniform(-numax, numax, N)
    r = a * (1 - e * e) / (1 + e * np.cos(nu))
    Om = rng.uniform(0, 2 * np.pi, N); w = rng.uniform(0, 2 * np.pi, N)
    lon, lat, _ = _pos(r, nu, np.radians(inc), Om, w)
    pix = hp.ang2pix(NSIDE, lon, lat, lonlat=True)
    wt = r ** 2 * tr.count_fainter(pix, mag(H, r))          # dt ~ r^2 dnu  x  survey effort to that depth
    return np.degrees(Om + w) % 360, np.degrees(Om) % 360, wt

def vec4(varpi, Om, inc):
    v, O, i = np.radians(varpi), np.radians(Om), np.radians(inc)
    return np.stack([np.cos(v), np.sin(v), np.sin(i) * np.sin(O), -np.sin(i) * np.cos(O)], -1)

def clustering_test(objs, tr, nsim=20000, seed=1):
    """objs: DataFrame with a, e, i, H, varpi, om. Returns dict of p-values and per-object bias info."""
    rng = np.random.default_rng(seed)
    sims = np.zeros((nsim, 4)); info = []
    for _, o in objs.iterrows():
        vp, Om, wt = bias_samples(o.a, o.e, o.i, o.H, tr, rng)
        if wt.sum() == 0: raise ValueError(f'{o.get("name", "?")}: survey has no tracer coverage for this orbit')
        p = wt / wt.sum(); idx = rng.choice(len(p), size=nsim, p=p)
        sims += vec4(vp[idx], Om[idx], np.full(nsim, o.i))
        # bias-only probability of varpi within +-45 deg of observed, for reporting
        d = (vp - o.varpi + 180) % 360 - 180
        info.append(dict(name=o.get('name', ''), frac_within45=float(wt[np.abs(d) < 45].sum() / wt.sum()),
                         bias_mean_varpi=float(np.degrees(np.arctan2((wt * np.sin(np.radians(vp))).sum(),
                                                                       (wt * np.cos(np.radians(vp))).sum())) % 360)))
    sims /= len(objs)
    obs = vec4(objs.varpi.values, objs.om.values, objs.i.values).mean(0)
    res = {}
    for lab, sl in [('joint (varpi+pole)', slice(0, 4)), ('varpi only', slice(0, 2)), ('pole only', slice(2, 4))]:
        S = sims[:, sl]; mu = S.mean(0); C = np.cov(S.T); Ci = np.linalg.inv(C)
        d2s = np.einsum('ij,jk,ik->i', S - mu, Ci, S - mu); d2o = (obs[sl] - mu) @ Ci @ (obs[sl] - mu)
        res[lab] = dict(p=float((np.sum(d2s >= d2o) + 1) / (nsim + 1)), d2=float(d2o))
    res['obs_mean_varpi'] = float(np.degrees(np.arctan2(obs[1], obs[0])) % 360)
    res['null_mean_varpi'] = float(np.degrees(np.arctan2(sims[:, 1].mean(), sims[:, 0].mean())) % 360)
    res['N'] = len(objs); res['per_object'] = info
    return res

# ---------- model comparison: von Mises cluster in varpi vs. uniform, both multiplied by survey bias ----------
from scipy.special import i0
from scipy.optimize import minimize

def bias_hist(o, tr, rng, nb=72):
    vp, _, wt = bias_samples(o.a, o.e, o.i, o.H, tr, rng)
    h, _ = np.histogram(vp, bins=nb, range=(0, 360), weights=wt)
    return h / h.sum()                               # P(varpi bin | bias only)

def vm(x, mu, kappa):
    return np.exp(kappa * np.cos(np.radians(x - mu))) / i0(kappa)   # density relative to uniform

def loglike(varpis, hists, mu, kappa, nb=72):
    c = (np.arange(nb) + 0.5) * 360 / nb; ll = 0.0
    for v, h in zip(varpis, hists):
        b = int(v // (360 / nb)) % nb
        ll += np.log(h[b] * vm(v, mu, kappa) / np.sum(h * vm(c, mu, kappa)) + 1e-300) - np.log(h[b] + 1e-300)
    return ll                                         # log-likelihood ratio relative to the bias-only (uniform) model

def fit_cluster(varpis, hists):
    best = None
    for mu0 in range(0, 360, 30):
        r = minimize(lambda p: -loglike(varpis, hists, p[0], abs(p[1])), [mu0, 1.0], method='Nelder-Mead')
        if best is None or r.fun < best.fun: best = r
    return best.x[0] % 360, abs(best.x[1]), -best.fun

def window_counts(varpis, hists, mu, kappa, lo, hi, nb=72):
    """Expected number of objects with varpi in [lo,hi) under bias-only and under bias x cluster."""
    c = (np.arange(nb) + 0.5) * 360 / nb; inw = ((c - lo) % 360) < ((hi - lo) % 360)
    e0 = sum(h[inw].sum() for h in hists)
    e1 = sum((h * vm(c, mu, kappa))[inw].sum() / (h * vm(c, mu, kappa)).sum() for h in hists)
    obs = sum(((v - lo) % 360) < ((hi - lo) % 360) for v in varpis)
    return e0, e1, obs
