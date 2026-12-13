import os
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.time import Time; import astropy.units as u
p=pd.read_csv(os.path.join(os.path.dirname(__file__),'data','reference_population.csv'),comment='#'); p.columns=[c.strip() for c in p.columns]
# propagate 2018-06-01 -> 2026-12-13 with Keplerian motion (heliocentric, ecliptic J2000)
k=0.01720209895; dt=Time('2026-12-13').jd-2458270.0
a,e,i,W,w=p.a.values,p.e.values,np.radians(p.inc.values),np.radians(p.Omega.values),np.radians((p.varpi-p.Omega).values)
M=np.radians(p.M.values)+k*a**-1.5*dt
E=M.copy()
for _ in range(50): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E)
cw,sw,cW,sW,ci,si=np.cos(w),np.sin(w),np.cos(W),np.sin(W),np.cos(i),np.sin(i)
X=(cW*cw-sW*sw*ci)*x+(-cW*sw-sW*cw*ci)*y; Y=(sW*cw+cW*sw*ci)*x+(-sW*sw+cW*cw*ci)*y; Z=(sw*si)*x+(cw*si)*y
eps=np.radians(23.43928); Xq=X; Yq=Y*np.cos(eps)-Z*np.sin(eps); Zq=Y*np.sin(eps)+Z*np.cos(eps)
t=Time('2026-12-13'); Ea=(get_body_barycentric('earth',t).xyz-get_body_barycentric('sun',t).xyz).to(u.au).value
g=np.vstack([Xq,Yq,Zq]).T-Ea; d=np.linalg.norm(g,axis=1)
ra=np.degrees(np.arctan2(g[:,1],g[:,0]))%360; dec=np.degrees(np.arcsin(g[:,2]/d))
# sanity: at dt=0 this should reproduce the file's RA/Dec
c=SkyCoord(ra*u.deg,dec*u.deg); gb=c.galactic.b.deg; gl=c.galactic.l.deg
rem=p.ZTF.values==0
print(f'ZTF-excluded: {100*(~rem).mean():.1f}%  remaining: {rem.sum()}')
r=rem
for lab,m in [('|b|<10',np.abs(gb)<10),('|b|<20',np.abs(gb)<20),('dec<-30 (south of PS1)',dec<-30),('dec>+30',dec>30)]:
    print(f'{lab:24s} full pop {100*m.mean():5.1f}%   ZTF-remaining {100*m[r].mean():5.1f}%')
print('ZTF-remaining: median V %.2f  V 16/84 pct %.2f %.2f ; median distance %.0f au; mass median %.1f'%(np.median(p.V[r]),*np.percentile(p.V[r],[16,84]),np.median(p.R[r]),np.median(p.mass[r])))
# top RA bins of remaining
h,edges=np.histogram(ra[r],bins=24,range=(0,360)); top=np.argsort(h)[::-1][:6]
print('Most-populated RA bins of ZTF-remaining (15 deg wide):',[(int(edges[j]),int(edges[j+1]),f'{100*h[j]/r.sum():.1f}%') for j in top])
gc=SkyCoord(l=np.linspace(0,360,721)*u.deg,b=np.zeros(721)*u.deg,frame='galactic').icrs
fig,ax=plt.subplots(2,1,figsize=(11,10),subplot_kw={'projection':'mollweide'})
def toplot(r_): x=np.radians(r_); x=np.where(x>np.pi,x-2*np.pi,x); return -x  # RA increasing to left
for axi,sel,title in [(ax[0],np.ones(len(p),bool),'Brown & Batygin (2021) Planet Nine reference population, 100,000 orbits\npositions propagated to 2026-12-13'),
                      (ax[1],r,f'Subset NOT ruled out by ZTF (the only per-object exclusion flag published with the data): {r.sum():,} orbits\n(PS1 + DES remove more; Holman et al. 2025: the remainder concentrates in the galactic plane)')]:
    hb=axi.hexbin(toplot(ra[sel]),np.radians(dec[sel]),gridsize=90,mincnt=1,bins='log',cmap='magma_r')
    o=np.argsort(gc.ra.deg); axi.plot(toplot(gc.ra.deg[o]),np.radians(gc.dec.deg[o]),'c.',ms=1.2,label='galactic plane')
    axi.plot(toplot(np.array([35.74,35.18])),np.radians(np.array([-48.51,-49.21])),'g*',ms=12,label='Phan et al. 2025 IRAS/AKARI pair (ruled out here)')
    axi.set_title(title,fontsize=10); axi.grid(alpha=.3); axi.set_xticklabels(['150°','120°','90°','60°','30°','RA 0°','330°','300°','270°','240°','210°'])
    axi.legend(loc='lower right',fontsize=8)
for j in range(0,360,30):
    s_=(ra[r]>=j)&(ra[r]<j+30); print(f'RA {j:3d}-{j+30:3d}: {100*s_.mean():5.1f}% of ZTF-remaining, median dec {np.median(dec[r][s_]):6.1f}, median |b| {np.median(np.abs(gb[r][s_])):5.1f}, median V {np.median(p.V.values[r][s_]):5.2f}')
plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(__file__),'p9_sky_2026.png'),dpi=150)
