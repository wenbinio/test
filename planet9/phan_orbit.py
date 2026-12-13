# Test whether IRAS F02211-4844 (1983) + AKARI-MUSL J0220440-491247 (2006) can be one bound distant body.
import numpy as np, sys
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric, HeliocentricTrueEcliptic, ICRS, CartesianRepresentation
import astropy.units as u
from astropy.coordinates import solar_system_ephemeris
GM = 2.959122082855911e-4  # AU^3/day^2 (Sun)
eps = np.radians(23.43928)
def eq2ecl(v):
    R=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]]); return R@v
def ecl2eq(v):
    R=np.array([[1,0,0],[0,np.cos(eps),-np.sin(eps)],[0,np.sin(eps),np.cos(eps)]]); return R@v
def earth_helio(t):  # heliocentric equatorial ICRS-axes position of Earth, AU
    return (get_body_barycentric('earth',t).xyz - get_body_barycentric('sun',t).xyz).to(u.au).value
def unit(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec); return np.array([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
def helio_from_dist(t,ra,dec,r):
    E=earth_helio(t); n=unit(ra,dec)
    b=2*E@n; c=E@E-r*r; rho=(-b+np.sqrt(b*b-4*c))/2   # geocentric range giving heliocentric distance r
    return E+rho*n, rho
# --- universal-variable Kepler propagation ---
def stumpff(z):
    if z>1e-8: s=np.sqrt(z); return (1-np.cos(s))/z,(s-np.sin(s))/s**3
    if z<-1e-8: s=np.sqrt(-z); return (np.cosh(s)-1)/(-z),(np.sinh(s)-s)/s**3
    return 0.5,1/6
def propagate(r0,v0,dt):
    r0n=np.linalg.norm(r0); vr0=r0@v0/r0n; alpha=2/r0n-v0@v0/GM; sq=np.sqrt(GM)
    x=sq*abs(alpha)*dt if alpha>0 else sq*dt/r0n
    for _ in range(200):
        z=alpha*x*x; C,S=stumpff(z)
        F=r0n*vr0/sq*x*x*C+(1-alpha*r0n)*x**3*S+r0n*x-sq*dt
        dF=r0n*vr0/sq*x*(1-alpha*x*x*S)+(1-alpha*r0n)*x*x*C+r0n
        dx=F/dF; x-=dx
        if abs(dx)<1e-12: break
    z=alpha*x*x; C,S=stumpff(z)
    f=1-x*x/r0n*C; g=dt-x**3/sq*S; r=f*r0+g*v0; rn=np.linalg.norm(r)
    fd=sq/(rn*r0n)*(alpha*x**3*S-x); gd=1-x*x/rn*C
    return r, fd*r0+gd*v0
def lambert_shoot(r1,r2,dt):
    v=(r2-r1)/dt   # initial guess: straight line (accel negligible over 23 yr)
    for _ in range(50):
        rp,_=propagate(r1,v,dt); err=r2-rp
        J=np.zeros((3,3)); h=1e-9
        for k in range(3):
            dv=np.zeros(3); dv[k]=h; J[:,k]=(propagate(r1,v+dv,dt)[0]-rp)/h
        dvv=np.linalg.solve(J,err); v+=dvv
        if np.linalg.norm(dvv)<1e-14: break
    return v
def elements(r,v):  # ecliptic elements
    r=eq2ecl(r); v=eq2ecl(v); h=np.cross(r,v); rn=np.linalg.norm(r)
    a=1/(2/rn-v@v/GM); ev=np.cross(v,h)/GM-r/rn; e=np.linalg.norm(ev)
    i=np.degrees(np.arccos(h[2]/np.linalg.norm(h)))
    return a,e,i,a*(1-e) if a>0 else np.nan
IRAS=(35.74075,-48.5125); AKARI=(35.18379,-49.2135)
t_iras_list=[Time('1983-06-26'),Time('1983-07-29'),Time('1983-09-01')]
t_ak_list={'AKARI 2006-12-26 (epoch the paper says the source was detected)':Time('2006-12-26'),
           'AKARI 2006-06-26 (alternative)':Time('2006-06-26')}
tnow=Time('2026-12-13')
for lab,tak in t_ak_list.items():
    print('\n=== ',lab)
    print(' IRAS epoch   r1    r2 |  a(au)     e     i(deg)  q(au)  bound? v/v_esc  | predicted RA,Dec on 2026-12-13')
    for ti in t_iras_list:
        for r1 in [300,400,500,600,700,900]:
            for dr in [-5,0,5]:
                r2=r1+dr
                p1,_=helio_from_dist(ti,*IRAS,r1); p2,_=helio_from_dist(tak,*AKARI,r2)
                dt=(tak-ti).to_value('day'); v=lambert_shoot(p1,p2,dt)
                vesc=np.sqrt(2*GM/np.linalg.norm(p1)); a,e,i,q=elements(p1,v)
                rN,_=propagate(p1,v,(tnow-ti).to_value('day'))
                g=rN-earth_helio(tnow); g/=np.linalg.norm(g)
                ra=np.degrees(np.arctan2(g[1],g[0]))%360; dec=np.degrees(np.arcsin(g[2]))
                print(f' {ti.iso[:10]} {r1:5d} {r2:5d} | {a:9.1f} {e:6.3f} {i:7.1f} {q:7.1f}  {"yes" if np.linalg.norm(v)<vesc else "NO ":3s}  {np.linalg.norm(v)/vesc:5.2f}  | {ra:7.3f} {dec:8.3f}')
