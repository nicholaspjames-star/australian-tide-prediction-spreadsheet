import json, sys, math
sys.path.insert(0, sys.argv[1])
import tide
from tide import predict, jd
obs = json.load(open(sys.argv[2]))
exec(open(sys.argv[1]+'/bris_const.py').read())
def ext_near(m,d,H,M,cons,tz,z0):
    t=jd(2026,m,d,H+M/60-10)   # AEST -> UTC
    best=None
    hs=[(k, predict(t+k/1440,cons,z0,tz)) for k in range(-120,121,1)]
    for i in range(1,len(hs)-1):
        a,b,c=hs[i-1][1],hs[i][1],hs[i+1][1]
        if (b-a)*(c-b)<=0 and (best is None or abs(hs[i][0])<abs(best[0])): best=hs[i]
    return best
def run(lbl,cons,tz=10,z0=1.29):
    by={}
    dts=[];dhs=[]
    for m,d,H,M,h in obs:
        e=ext_near(m,d,H,M,cons,tz,z0)
        if e is None: continue
        dts.append(e[0]); dhs.append(e[1]-h); by.setdefault(m,[]).append(e[1]-h)
    r=lambda v: math.sqrt(sum(x*x for x in v)/len(v))
    print(f"{lbl:40s} n={len(dts)} time rms {r(dts):5.1f} min, height rms {r(dhs):.3f}; mean bias by month:",
          ' '.join(f"{k}:{sum(v)/len(v):+.3f}" for k,v in sorted(by.items())))
run("Schureman Sa (V=h), Z0 1.29",BRIS)
run("Schureman Sa (V=h), Z0 1.33",BRIS,z0=1.33)
c=tide.CONST['SA']; tide.CONST['SA']=((0,0,1,0,0,-1,0),'1',1)
run("Foreman Sa (V=h-p1), Z0 1.29",BRIS)
run("Foreman Sa (V=h-p1), Z0 1.33",BRIS,z0=1.33)
