"""Compare the page's orbit model with SGP4 for every object with published elements.
usage: python3 check_against_sgp4.py <raw data dir> <objects.csv>   (needs numpy and sgp4)"""
import csv,glob,sys,io,numpy as np,datetime as D
from sgp4.api import Satrec,SatrecArray,jday
from sgp4 import omm
gp={}
for p in glob.glob(sys.argv[1]+'/gp_*.csv'):
    for r in csv.DictReader(open(p)):
        k=int(r['NORAD_CAT_ID'])
        if k not in gp or r['EPOCH']>gp[k]['EPOCH']: gp[k]=r
rows=[r for r in csv.DictReader(open(sys.argv[2])) if r['known']=='1' and int(r['id']) in gp]
sats=[]
for r in rows: s=Satrec(); omm.initialize(s,gp[int(r['id'])]); sats.append(s)
g=lambda c:np.array([float(r[c]) for r in rows]); a,e,i,O,w,M=map(g,['a_km','ecc','inc','raan','argp','M'])
MU=398600.4418;RE=6378.137;J2=1.08262668e-3
n0=np.sqrt(MU/a**3);c=np.cos(i);q=1.5*J2*(RE/(a*(1-e*e)))**2*n0
n=n0  # the published mean motion already includes J2; adding it again drifts ~250 km/day
import re;T0=D.datetime.fromisoformat(re.search(r'epoch=([\d-]+)',open(sys.argv[2]).readline())[1]);now=D.datetime.now(D.UTC).replace(tzinfo=None)
arr=SatrecArray(sats)
for lab,when in[('at data time',T0),('now',now),('T0+3d',T0+D.timedelta(3)),('T0+14d',T0+D.timedelta(14))]:
    t=(when-T0).total_seconds();m=(M+n*t)%(2*np.pi);E=m+e*np.sin(m)
    for _ in range(15):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E);W=w+q*(2-2.5*(1-c*c))*t;o=O-q*c*t
    p=x*np.cos(W)-y*np.sin(W);z=x*np.sin(W)+y*np.cos(W);P=np.stack([np.cos(o)*p-np.sin(o)*z*c,np.sin(o)*p+np.cos(o)*z*c,z*np.sin(i)],1)
    jd,fr=jday(when.year,when.month,when.day,when.hour,when.minute,when.second);er,R,_=arr.sgp4(np.array([jd]),np.array([fr]))
    ok=er[:,0]==0;R=R[:,0];d=np.linalg.norm(P-R,axis=1)[ok];h=np.abs(np.linalg.norm(P,axis=1)-np.linalg.norm(R,axis=1))[ok]
    print(f'{lab:13} n={ok.sum()} position error km median {np.median(d):.1f} p90 {np.percentile(d,90):.1f} p99 {np.percentile(d,99):.0f} | height error median {np.median(h):.1f} p99 {np.percentile(h,99):.1f}')
