"""Build objects.csv: every catalogued object in Earth orbit, with an orbit and a real size.
usage: python3 -I build_data.py <raw data dir> <out dir> [YYYY-MM-DD]   the date the orbits are moved to, today if left out
Raw inputs: CelesTrak satcat.csv + GP csv files, J. McDowell's GCAT satcat.tsv, world-atlas land-110m.json"""
import csv,glob,math,random,statistics,sys,json,collections,base64,io
from datetime import datetime,timezone
raw,out=sys.argv[1:3]; random.seed(1)
DAY=sys.argv[3] if len(sys.argv)>3 else datetime.now(timezone.utc).strftime('%Y-%m-%d')
MU=398600.4418; RE=6378.137; J2=1.08262668e-3; T0=datetime.fromisoformat(DAY).replace(tzinfo=timezone.utc); LAM=0.70
f=lambda s:float(s) if s not in('','-',None) else 0.0
def num(s):
    try:return float(s)
    except: return 0.0
# NASA Size Estimation Model, NASA/TP-2019-220302 table 3-6 (radar cross-section -> diameter)
Z=[.00122,.001735,.002468,.003511,.004993,.007102,.0101,.01437,.02044,.02907,.04135,.05881,.08365,.119,.1692,.2407,.3424,.487,.6927,.9852,1.401,1.993,2.835]
X=[.10997,.11685,.12444,.13302,.14256,.15256,.1622,.17138,.18039,.18982,.20014,.21237,.22902,.25574,.30537,.42028,.56287,.71108,.86714,1.0529,1.279,1.5661,1.8975]
def sem(rcs):
    z=rcs/LAM**2
    if z<=Z[0]: return LAM*(4*z/(9*math.pi**5))**(1/6)
    if z>=Z[-1]: return LAM*math.sqrt(4*z/math.pi)
    i=next(i for i in range(len(Z)-1) if z<=Z[i+1])
    t=math.log(z/Z[i])/math.log(Z[i+1]/Z[i]); return LAM*X[i]*(X[i+1]/X[i])**t
def rates(a,e,i):
    n=math.sqrt(MU/a**3); k=1.5*J2*(RE/(a*(1-e*e)))**2*n; c=math.cos(i)
    return n+k*math.sqrt(1-e*e)*(1-1.5*(1-c*c)), -k*c, k*(2-2.5*(1-c*c))
gp={}
for p in glob.glob(raw+'/gp_*.csv'):
    for r in csv.DictReader(open(p)):
        k=int(r['NORAD_CAT_ID'])
        if k not in gp or r['EPOCH']>gp[k]['EPOCH']: gp[k]=r   # newest elements win
gcat={}
for p in glob.glob(raw+'/gcat_satcat*.tsv'):
  with open(p) as fh:
    h=fh.readline().lstrip('#').rstrip('\n').split('\t')
    for l in fh:
        if l[0]!='#':
            r=dict(zip(h,(x.strip() for x in l.rstrip('\n').split('\t'))))
            if r['Satcat'].isdigit(): gcat[int(r['Satcat'])]=r
# published dimensions where the catalogue's three numbers can't give a panel area:
# (body mean m2, body w, body h) come from geometry; panel = (total length, width) face-on
PANEL={'Starlink':(8.1,2.8,1),'Starlink V2M':(25.6,4.1,2),'Starlink V2MO':(25.6,4.1,2),'Starlink V2MD':(25.6,4.1,2),'Starlink V3':(52,4.94,2),
 'BW3':(8,8,1),'BB Block-1':(8,8,1),'BB Block-2':(14.9,14.9,1)}
BODY={'Starlink':(2.8,1.3,.2),'Starlink V2M':(4.1,2.7,.3),'Starlink V2MO':(4.1,2.7,.3),'Starlink V2MD':(7.4,2.7,.3),'Starlink V3':(7,3.5,.3)}
WHOLE={25544:(4.5,78,104.5,18.6,2),48274:(4,42,51,5.6,2),20580:(4.1,12.5,5.24,2.42,2)}  # measured on the 3D models of the ISS, Tiangong and Hubble
def shape(k,typ,rcs):
    """-> body w,h  panels total length, width (already averaged over tumbling), panel count, source"""
    if k in WHOLE: return (*WHOLE[k],'spec')
    g=gcat.get(k)
    if g:
        L,D,S,sh,bus=num(g['Length']),num(g['Diameter']),num(g['Span']),g['Shape'].lower(),g['Bus']
        if k==54153: D=2.0  # Skif-D: 20.0 in the source is a typo for a 160 kg satellite
        if L or D:
            L=L or D; D=D or L
            dish=0
            if S>max(L,D) and min(L,D)>9: dish=math.pi*L*D/8; L=D=4   # too wide for any rocket: this is the unfolded antenna, a flat disc on a body that went up in a 4 m fairing
            if bus in BODY: a,b,c=BODY[bus]; m=(a*b+b*c+a*c)/2; w,h=a,b
            elif sh.startswith('sphere') and '+' not in sh: m=math.pi*L*D/4; w,h=D,L
            elif 'box' in sh or 'pan' == sh: m=(2*D*D+4*L*D)/4; w,h=D,L
            elif sh.startswith('torus') or 'disk' in sh: m=math.pi*max(L,D)**2/8+L*D/4; w=h=max(L,D)
            else: m=(math.pi*D*L+math.pi*D*D/2)/4; w,h=D,L        # cylinder, cone, irregular
            m+=dish; q=math.sqrt(m/(w*h)); w*=q; h*=q; pl=pw=n=0
            if bus in PANEL: pl,pw,n=PANEL[bus]
            elif any(t in sh for t in('pan','wing','plate')) and S>max(L,D):
                pl=S-max(L,D); pw=max(min(L,D),.5*max(L,D)); n=1 if ('+ pan' in sh or '+pan' in sh or 'plate' in sh) else 2
            return w,h,pl,pw/2,n,'dim'                              # a tumbling flat plate shows half its area on average
    if rcs>0:
        d=sem(rcs) if typ=='DEB' else math.sqrt(4*rcs/math.pi)
        s=d*math.sqrt(math.pi/4); return s,s,0,0,0,'rcs'
    return None
rows=[];skip=0
for r in csv.DictReader(open(raw+'/satcat_full.csv')):
    if r['DECAY_DATE'] or r['ORBIT_CENTER']!='EA' or r['ORBIT_TYPE']!='ORB': continue
    k=int(r['NORAD_CAT_ID']); typ=r['OBJECT_TYPE']; g=gcat.get(k)
    if k in gp:
        e=gp[k]; n=f(e['MEAN_MOTION'])*2*math.pi/86400; a=(MU/n/n)**(1/3); ec=f(e['ECCENTRICITY']); i=math.radians(f(e['INCLINATION']))
        dt=(T0-datetime.fromisoformat(e['EPOCH']).replace(tzinfo=timezone.utc)).total_seconds()
        dM,dO,dw=rates(a,ec,i); dM+=n-math.sqrt(MU/a**3)
        O=math.radians(f(e['RA_OF_ASC_NODE']))+dO*dt; w=math.radians(f(e['ARG_OF_PERICENTER']))+dw*dt; M=math.radians(f(e['MEAN_ANOMALY']))+n*dt; real=1
    else:
        ap,pe,i=f(r['APOGEE']),f(r['PERIGEE']),f(r['INCLINATION'])
        if not r['PERIOD']:
            if not g or num(g['Apogee'])<=0: skip+=1; continue
            ap,pe,i=num(g['Apogee']),num(g['Perigee']),num(g['Inc'])
            if ap<400 and T0.year-num(r['LAUNCH_DATE'][:4])>10: skip+=1; continue  # a secret launch's first orbit, and nothing stays that low for ten years
        if pe<100 or ap>400000: skip+=1; continue
        a=RE+(ap+pe)/2; ec=(ap-pe)/2/a; i=math.radians(i); real=0
        O,w,M=(random.random()*2*math.pi for _ in range(3))
    rows.append([k,r['OBJECT_NAME'],typ,a,ec,i,O,w,M,real,shape(k,typ,f(r['RCS']))])
med={t:statistics.median(x[10][0]*x[10][1]+x[10][2]*x[10][3] for x in rows if x[2]==t and x[10]) for t in('PAY','R/B','DEB')}
n=collections.Counter(x[10][5] if x[10] else 'median' for x in rows)
tot=collections.Counter();cnt=collections.Counter();src=collections.Counter()
with open(out+'/objects.csv','w',newline='') as fh:
    W=csv.writer(fh,lineterminator='\n'); W.writerow('id,name,type,a_km,ecc,inc,raan,argp,M,known,bw,bh,pl,pw,np'.split(',')+[f"epoch={DAY} dim={n['dim']+n['spec']} rcs={n['rcs']} median={n['median']}"]) # the page reads its date from here
    for x in rows:
        s=x[10]
        if not s: q=math.sqrt(med.get(x[2],med['DEB'])); s=(q,q,0,0,0,'median')
        t={'PAY':0,'R/B':1}.get(x[2],2); A=s[0]*s[1]+s[2]*s[3]; tot[t]+=A; cnt[t]+=1; src[t,s[5]]+=1
        tau=2*math.pi
        W.writerow([x[0],x[1],t,f'{x[3]:.2f}',f'{x[4]:.5f}',*(f'{v%tau:.4f}' for v in x[5:9]),x[9],*(f'{v:.3g}' for v in s[:4]),s[4]])
print('objects',len(rows),'skipped',skip,dict(cnt)); print('area m2',{k:round(v) for k,v in tot.items()},round(sum(tot.values()))); print('size source',dict(src)); print('median area',med); print('known orbit',sum(x[9] for x in rows))
# ---- untracked debris: power law through ESA's cumulative counts, area of spheres
def area(N1,d1,N2,d2):
    b=math.log(N1/N2)/math.log(d2/d1); return math.pi/4*b*N1*d1**b*(d2**(2-b)-d1**(2-b))/(2-b)
print('1-10cm m2',area(1.5e6+68450,.01,68450,.1),' 1-10mm m2',area(230e6+1.57e6,.001,1.57e6,.01))
# ---- land mask
from PIL import Image,ImageDraw
t=json.load(open(raw+'/land.json')); sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];arcs=[]
for a in t['arcs']:
    x=y=0;p=[]
    for dx,dy in a: x+=dx;y+=dy;p.append((x*sx+tx,y*sy+ty))
    arcs.append(p)
im=Image.new('L',(2048,1024),0);d=ImageDraw.Draw(im)
for g in t['objects']['land']['geometries']:
    for poly in(g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
        for j,ring in enumerate(poly):
            p=[]
            for q in ring: p+=arcs[q] if q>=0 else arcs[~q][::-1]
            u=[p[0]]                                                # unwrap rings that cross the date line
            for x,y in p[1:]: u.append((x+360*round((u[-1][0]-x)/360),y))
            if abs(u[-1][0]-u[0][0])>180: u+=[(u[-1][0],-90),(u[0][0],-90)]  # Antarctica circles the pole
            for o in(-360,0,360): d.polygon([((x+o+180)/360*2048,(90-y)/180*1024) for x,y in u],fill=0 if j else 255)
im.resize((1024,512),Image.LANCZOS).quantize(8).save(out+'/land.png',optimize=True)
