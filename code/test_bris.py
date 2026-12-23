import json, sys, math
sys.path.insert(0, sys.argv[1])
from tide import predict, jd
obs = json.load(open(sys.argv[2]))
BRIS = [('M2',0.708,275.1),('S2',0.193,302.0),('K1',0.213,171.3),('O1',0.117,131.4),('SA',0.050,15.7),
 ('SSA',0.007,152.5),('MM',0.005,9.3),('MSF',0.003,68.0),('MF',0.005,5.5),('S1',0.014,103.8),('Q1',0.024,102.8),
 ('P1',0.060,169.3),('N2',0.139,265.4),('NU2',0.031,253.9),('K2',0.058,294.5),('L2',0.037,265.1),('2N2',0.022,251.4),
 ('MU2',0.026,344.2),('T2',0.011,319.1),('M4',0.014,133.4),('MS4',0.008,150.6),('2MS6',0.011,161.0)]
Z0=1.29
def run(cons, tz, nodal=True, z0=Z0):
    step=2/60; t0=jd(2026,1,1,0)-10/24  # local midnight AEST in UTC
    n=int(31*24/step)+60
    hs=[predict(t0+i*step/24, cons, z0, tz, nodal) for i in range(n)]
    ext=[]
    for i in range(1,n-1):
        if (hs[i]-hs[i-1])*(hs[i+1]-hs[i])<=0 and hs[i]!=hs[i-1]:
            ext.append((i*step*60, hs[i]))   # minutes since local midnight Jan 1
    dt=[];dh=[]
    for d,H,M,h in obs:
        tm=(d-1)*1440+H*60+M
        best=min(ext,key=lambda e:abs(e[0]-tm))
        dt.append(best[0]-tm); dh.append(best[1]-h)
    rms=lambda v: math.sqrt(sum(x*x for x in v)/len(v))
    return rms(dt), sum(dt)/len(dt), max(map(abs,dt)), rms(dh), sum(dh)/len(dh), max(map(abs,dh))
def show(lbl,r): print(f"{lbl:55s} time rms {r[0]:6.1f} mean {r[1]:7.1f} max {r[2]:6.0f} min | height rms {r[3]:.3f} mean {r[4]:+.3f} max {r[5]:.3f} m")
show("A: phases = local zone (-10), nodal on", run(BRIS,10))
show("B: phases = Greenwich/UTC, nodal on", run(BRIS,0))
show("C: zone phases, NO nodal corrections", run(BRIS,10,False))
show("D: zone phases, Q1 mislabelled as 2nd O1 (overwrites)", run([c if c[0]!='O1' else ('O1',0.024,102.8) for c in BRIS if c[0]!='Q1'],10))
show("E: zone phases, Z0 omitted", run(BRIS,10,True,0))
show("F: zone phases, only M2 S2 K1 O1", run(BRIS[:4],10))
show("G: zone phases, Z0 = 1.33 (MSL from ANTT levels table)", run(BRIS,10,True,1.33))
import tide
c=list(tide.CONST['S1'][0]); c[6]=0; tide.CONST['S1']=(tuple(c),'1',1)
show("H: as G but S1 offset 0", run(BRIS,10,True,1.33))
