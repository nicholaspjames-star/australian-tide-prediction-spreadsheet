import json, sys, math, datetime
sys.path.insert(0, sys.argv[1]); import tide
from fit import aest, jd_utc
C = json.load(open(sys.argv[2]))
def ext_near(t, h0):
    j = jd_utc(t); pts = [(k, tide.predict(j + k/1440, C['cons'], C['Z0'], 10)) for k in range(-90, 91)]
    best = None
    for i in range(1, len(pts)-1):
        a, b, c = pts[i-1][1], pts[i][1], pts[i+1][1]
        if (b-a)*(c-b) <= 0 and (best is None or abs(pts[i][0]) < abs(best[0])): best = pts[i]
    return best
def test(label, evs):
    dt = []; dh = []
    for t, h in evs:
        e = ext_near(t, h); dt.append(e[0]); dh.append(e[1]-h)
    r = lambda v: math.sqrt(sum(x*x for x in v)/len(v))
    print(f"{label:34s} n={len(dt):4d}  time rms {r(dt):4.1f} max {max(map(abs,dt)):3.0f} min | height rms {r(dh):.3f} max {max(map(abs,dh)):.3f} m")
raw = json.load(open(sys.argv[3]))
test('2026 (fitted year)', [(aest(i), h) for i, h, _ in raw])
# held-out 2027 checks typed from BoM print page (AEDT)
d = datetime.datetime
hold = [(d(2027,1,1,3,48),1.42),(d(2027,1,1,10,11),.46),(d(2027,1,1,15,58),1.16),(d(2027,1,1,22,4),.33),
 (d(2027,1,22,2,15),.29),(d(2027,1,22,8,45),2.00),(d(2027,1,22,15,29),.07),(d(2027,1,22,21,27),1.40),
 (d(2027,2,20,2,4),.26),(d(2027,2,20,8,29),1.98),(d(2027,2,20,15,4),.07),(d(2027,2,20,21,6),1.53),
 (d(2027,2,28,2,27),1.38),(d(2027,2,28,9,26),.43),(d(2027,2,28,15,11),.95),(d(2027,2,28,20,43),.49)]
test('2027 held out (not fitted)', [(aest(t.isoformat()), h) for t, h in hold])
