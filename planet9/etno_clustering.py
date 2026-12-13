# Rayleigh test for clustering of longitude of perihelion (varpi) among distant TNOs, from live JPL SBDB data.
# NOTE: raw statistics, NOT corrected for survey selection bias.
import json, re, os, numpy as np
d=json.load(open(os.path.join(os.path.dirname(__file__),'data','etno.json'))); f=d['fields']
rows=[dict(zip(f,r)) for r in d['data']]
for r in rows:
    for k in ['a','e','q','i','om','w']: r[k]=float(r[k])
    r['varpi']=(r['om']+r['w'])%360; r['arc']=float(r['data_arc']) if r['data_arc'] else np.nan
    m=re.search(r'(\d{4}) [A-Z]{2}',r['full_name']); r['yr']=int(m.group(1)) if m else None
def ray(ang):
    a=np.radians(ang); n=len(a); C,S=np.cos(a).sum(),np.sin(a).sum(); R=np.hypot(C,S)/n; z=n*R*R
    p=np.exp(-z)*(1+(2*z-z*z)/(4*n)-(24*z-132*z**2+76*z**3-9*z**4)/(288*n*n)); return n,np.degrees(np.arctan2(S,C))%360,R,max(p,0)
print(len(rows),'objects with a>150 au, q>30 au')
for lab,sel in [('a>250,q>30',lambda r:r['a']>250 and r['q']>30),('a>250,q>40',lambda r:r['a']>250 and r['q']>40),
                ('a>250,q>30,arc>1yr',lambda r:r['a']>250 and r['q']>30 and r['arc']>365),('a>250,q>40,arc>1yr',lambda r:r['a']>250 and r['q']>40 and r['arc']>365)]:
    n,m,R,p=ray([r['varpi'] for r in rows if sel(r)]); print(f'{lab:22s} N={n:3d} mean varpi={m:6.1f} R={R:.2f} Rayleigh p={p:.3f}')
print('Detached (a>250,q>40) vs. designation year:')
for cut in [2015,2016,2018,2020,2022,2024,2025,2026]:
    n,m,R,p=ray([r['varpi'] for r in rows if r['a']>250 and r['q']>40 and r['yr'] and r['yr']<=cut])
    print(f'  <= {cut}: N={n:3d} mean varpi={m:6.1f} R={R:.2f} p={p:.3f}')
