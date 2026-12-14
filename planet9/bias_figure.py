import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import run_bias_tests as R
from bias_test import *
from astropy.time import Time
rng = np.random.default_rng(3); df = R.df
ok = df.disc_date.notna() & df.disc_date.str.fullmatch(r'\d{4}-\d\d-\d\d').fillna(False)
allc = df[ok]; jd = Time(list(allc.disc_date)).jd; lonA, latA, rA = R.at_time(allc, jd)
rows, t1 = [], []
for k, row in df.iterrows():
    ob = R.load_obs(row.id)
    if not ob: continue
    x = sorted(o['obstime'] for o in ob if o['stn'] == 'X05')
    if x: rows.append(k); t1.append(x[0])
sub = df.loc[rows]; lonR, latR, rR = R.at_time(sub, Time([t.replace('Z', '') for t in t1], format='isot').jd)
okR = np.isfinite(lonR) & sub.H.notna().values; trR = Tracers(lonR[okR], latR[okR], mag(sub.H.values[okR], rR[okR]))
okA = np.isfinite(lonA) & allc.H.notna().values; trA = Tracers(lonA[okA], latA[okA], mag(allc.H.values[okA], rA[okA]))
fig, ax = plt.subplots(3, 1, figsize=(9, 11))
b = np.linspace(0, 360, 37)
ax[0].hist(lonA[okA & (allc.site != 'X05').values], b, alpha=.6, label='all other surveys: discoveries (to 2026)', density=True)
ax[0].hist(lonR[okR], b, alpha=.6, label=f'Rubin: first detection of each of {okR.sum()} distant objects', density=True)
ax[0].axvspan(18, 108, color='k', alpha=.08, label='cluster window (varpi 63 +- 45 deg)')
ax[0].set_xlabel('heliocentric ecliptic longitude at detection (deg)'); ax[0].set_ylabel('density'); ax[0].legend(fontsize=8)
ax[0].set_title('Where the surveys looked (distant-object detections)')
def panel(a, smp, tr, title):
    tot = np.zeros(72)
    for _, o in smp.iterrows():
        vp, _, wt = bias_samples(o.a, o.e, o.i, o.H, tr, rng); h, _ = np.histogram(vp, 72, (0, 360), weights=wt); tot += h / h.sum()
    c = np.arange(72) * 5 + 2.5
    a.fill_between(c, tot / tot.sum() * len(smp) * 72 / 36, step='mid', alpha=.35, label='expected from survey bias alone (no clustering)')
    a.hist(smp.varpi, np.linspace(0, 360, 37), histtype='step', lw=2, color='C3', label=f'observed (N={len(smp)})')
    a.axvspan(18, 108, color='k', alpha=.08); a.set_xlim(0, 360); a.set_xlabel('longitude of perihelion varpi (deg)'); a.set_ylabel('objects per 10 deg')
    a.set_title(title, fontsize=10); a.legend(fontsize=8)
panel(ax[1], df[ok & (df.a > 250) & (df.q > 30) & (df.data_arc > 365)], trA,
      'Well-determined orbits (arc > 1 yr), a>250, q>30, all surveys: bias-corrected joint p = 0.009')
panel(ax[2], df[(df.site == 'X05') & (df.a > 250) & (df.q > 30)], trR,
      "Rubin's 16 distant discoveries vs Rubin's own selection function: p = 0.08-0.19 (no power at varpi~60)")
plt.tight_layout(); plt.savefig('bias_corrected_clustering.png', dpi=150)
inw = ((lonR[okR] - 18) % 360) < 90; inwA = ((lonA[okA & (allc.site != 'X05').values] - 18) % 360) < 90
print(f'fraction of Rubin detections with ecliptic longitude 18-108 deg: {inw.mean():.3f}; other surveys: {inwA.mean():.3f}')
