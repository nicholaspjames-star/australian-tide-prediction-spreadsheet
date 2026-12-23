import json, sys, math, datetime
import numpy as np
sys.path.insert(0, sys.argv[1]); import tide
NAMES = ['M2','S2','K1','O1','SA','SSA','MM','MSF','MF','S1','Q1','P1','N2','NU2','K2','L2','2N2','MU2','T2','M4','MS4','2MS6']
def aest(iso):
    t = datetime.datetime.fromisoformat(iso)
    dst = (t < datetime.datetime(2026,4,5,3)) or (datetime.datetime(2026,10,4,3) <= t < datetime.datetime(2027,4,4,3))
    return t - datetime.timedelta(hours=1 if dst else 0)
def jd_utc(t): return tide.jd(t.year, t.month, t.day, t.hour + t.minute/60 - 10)
def basis(j):
    a = tide.astro(j); f, u = tide.nodal(a)
    c = []; s = []
    for n in NAMES:
        arg, ff = tide.vu(n, a, f, u); w = math.radians(tide.SPEED[n])  # rad/hour
        c.append((ff*math.cos(math.radians(arg)), ff*math.sin(math.radians(arg)), w))
    return c
def design(events):
    Ah, Ad, yh, curv = [], [], [], []
    for t, h, typ in events:
        b = basis(jd_utc(t))
        Ah.append([1.0] + [x for cc, ss, w in b for x in (cc, ss)])
        Ad.append([0.0] + [x for cc, ss, w in b for x in (-w*ss, w*cc)])   # d/dt of cc*a + ss*b
        yh.append(h)
    return np.array(Ah), np.array(Ad), np.array(yh)
if __name__ == '__main__':
    ev = [(aest(i), h, ty) for i, h, ty in json.load(open(sys.argv[2]))]
    Ah, Ad, yh = design(ev)
    wd = np.ones(len(ev)) * 0.05
    for it in range(3):
        A = np.vstack([Ah / 0.005, Ad * wd[:, None]]); y = np.concatenate([yh / 0.005, np.zeros(len(ev))])
        x, *_ = np.linalg.lstsq(A, y, rcond=None)
        # curvature at each event -> weight slope eq so residual ~ time error / 0.5 min
        Acurv = []
        for t, h, typ in ev: pass
        slope_scale = []
        for k, (t, h, typ) in enumerate(ev):
            b = basis(jd_utc(t))
            cv = sum(-w*w*(cc*x[1+2*i] + ss*x[2+2*i]) for i, (cc, ss, w) in enumerate(b))
            slope_scale.append(1.0 / (abs(cv) * (0.5/60) + 1e-6))
        wd = np.array(slope_scale)
    rh = Ah @ x - yh; rd = Ad @ x
    print(f"fit: height rms {np.sqrt(np.mean(rh**2)):.3f} m; slope rms {np.sqrt(np.mean(rd**2)):.4f} m/h")
    Z0 = x[0]; out = []
    for i, n in enumerate(NAMES):
        a, b = x[1+2*i], x[2+2*i]; H = math.hypot(a, b); G = math.degrees(math.atan2(b, a)) % 360
        g = (G + tide.SPEED[n]*10) % 360
        out.append((n, round(H, 4), round(g, 1)))
    print('Z0', round(Z0, 3)); [print(o) for o in out]
    json.dump({'Z0': round(Z0, 3), 'cons': out}, open(sys.argv[3], 'w'))
