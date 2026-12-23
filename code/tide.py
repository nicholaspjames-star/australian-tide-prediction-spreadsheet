"""Reference harmonic tide predictor (Schureman astronomical arguments + nodal corrections).
Mirrors exactly the formulas used in the spreadsheet so the two can be checked against each other."""
import math
D = math.radians

def astro(jd):
    """Mean longitudes (deg) at Julian Date jd (UT)."""
    T = (jd - 2451545.0) / 36525.0
    s = 218.3164477 + 481267.88123421 * T
    h = 280.46646 + 36000.76983 * T
    p = 83.3532465 + 4069.0137287 * T
    N = (125.04452 - 1934.136261 * T) % 360
    p1 = 282.93768 + 1.71946 * T
    hours = (jd + 0.5) % 1 * 24.0
    Tang = 180.0 + 15.0 * hours          # hour angle of mean sun
    return dict(T=Tang, s=s, h=h, p=p, N=N, p1=p1)

def nodal(a):
    N = D(a['N'])
    I = math.acos(0.91370 - 0.03569 * math.cos(N))
    nu = math.asin(0.08893 * math.sin(N) / math.sin(I))
    xi = N - 2 * math.atan(0.64412 * math.tan(N / 2)) - nu
    nup = math.atan2(math.sin(2*I) * math.sin(nu), math.sin(2*I) * math.cos(nu) + 0.3347)
    nupp2 = math.atan2(math.sin(I)**2 * math.sin(2*nu), math.sin(I)**2 * math.cos(2*nu) + 0.0727)
    P = D(a['p']) - xi
    t2 = math.tan(I/2)**2
    Ra_inv = math.sqrt(1 - 12*t2*math.cos(2*P) + 36*t2*t2)
    R = math.atan2(math.sin(2*P), 1/(6*t2) - math.cos(2*P))
    f = {}; u = {}
    f['M2'] = math.cos(I/2)**4 / 0.9154;             u['M2'] = 2*xi - 2*nu
    f['O1'] = math.sin(I)*math.cos(I/2)**2 / 0.3800;  u['O1'] = 2*xi - nu
    f['K1'] = math.sqrt(0.8965*math.sin(2*I)**2 + 0.6001*math.sin(2*I)*math.cos(nu) + 0.1006); u['K1'] = -nup
    f['K2'] = math.sqrt(19.0444*math.sin(I)**4 + 2.7702*math.sin(I)**2*math.cos(2*nu) + 0.0981); u['K2'] = -nupp2
    f['Mf'] = math.sin(I)**2 / 0.1578;               u['Mf'] = -2*xi
    f['Mm'] = (2/3 - math.sin(I)**2) / 0.5021;       u['Mm'] = 0.0
    f['L2'] = f['M2'] * Ra_inv;                      u['L2'] = 2*xi - 2*nu - R
    f['1'] = 1.0;                                    u['1'] = 0.0
    return f, {k: math.degrees(v) for k, v in u.items()}

# name: (coefficients of T, s, h, p, N, p1, constant), nodal type, power
CONST = {
 'M2':  ((2,-2, 2, 0,0,0,   0), 'M2', 1),
 'S2':  ((2, 0, 0, 0,0,0,   0), '1', 1),
 'N2':  ((2,-3, 2, 1,0,0,   0), 'M2', 1),
 'K2':  ((2, 0, 2, 0,0,0,   0), 'K2', 1),
 'K1':  ((1, 0, 1, 0,0,0, -90), 'K1', 1),
 'O1':  ((1,-2, 1, 0,0,0,  90), 'O1', 1),
 'P1':  ((1, 0,-1, 0,0,0,  90), '1', 1),
 'Q1':  ((1,-3, 1, 1,0,0,  90), 'O1', 1),
 'SA':  ((0, 0, 1, 0,0,0,   0), '1', 1),
 'SSA': ((0, 0, 2, 0,0,0,   0), '1', 1),
 'MM':  ((0, 1, 0,-1,0,0,   0), 'Mm', 1),
 'MSF': ((0, 2,-2, 0,0,0,   0), 'M2', 1),
 'MF':  ((0, 2, 0, 0,0,0,   0), 'Mf', 1),
 'S1':  ((1, 0, 0, 0,0,0, 180), '1', 1),
 'NU2': ((2,-3, 4,-1,0,0,   0), 'M2', 1),
 'L2':  ((2,-1, 2,-1,0,0, 180), 'L2', 1),
 '2N2': ((2,-4, 2, 2,0,0,   0), 'M2', 1),
 'MU2': ((2,-4, 4, 0,0,0,   0), 'M2', 1),
 'T2':  ((2, 0,-1, 0,0,1,   0), '1', 1),
 'M4':  ((4,-4, 4, 0,0,0,   0), 'M2', 2),
 'MS4': ((4,-2, 2, 0,0,0,   0), 'M2', 1),
 '2MS6':((6,-4, 4, 0,0,0,   0), 'M2', 2),
}
# u for MSF in Schureman is -u(M2) (MSf = S2 - M2); handled below
SPEED = {}
def _speed():
    rates = dict(T=15.0, s=0.5490165, h=0.0410686, p=0.0046418, N=-0.0022064, p1=0.0000020)
    for k, (c, _, _) in CONST.items():
        SPEED[k] = sum(ci*rates[x] for ci, x in zip(c[:6], 'T s h p N p1'.split()))
_speed()

def vu(name, a, f, u):
    c, typ, pw = CONST[name]
    V = c[0]*a['T'] + c[1]*a['s'] + c[2]*a['h'] + c[3]*a['p'] + c[4]*a['N'] + c[5]*a['p1'] + c[6]
    uu = u[typ]*pw; ff = f[typ]**pw
    if name == 'MSF': uu = -u['M2']
    return V + uu, ff

def predict(jd_utc, cons, z0, phase_tz_hours=0.0, nodal_on=True):
    """cons: list of (name, H, g). g referenced to zone phase_tz_hours ahead of UTC (e.g. 10 for AEST)."""
    a = astro(jd_utc)
    f, u = nodal(a)
    if not nodal_on:
        f = {k: 1.0 for k in f}; u = {k: 0.0 for k in u}
    h = z0
    for name, H, g in cons:
        arg, ff = vu(name, a, f, u)
        gG = g - SPEED[name]*phase_tz_hours      # convert zone phase to Greenwich phase
        h += ff*H*math.cos(D(arg - gG))
    return h

def jd(y, m, d, hh=0.0):
    if m <= 2: y -= 1; m += 12
    A = y//100; B = 2 - A + A//4
    return int(365.25*(y+4716)) + int(30.6001*(m+1)) + d + B - 1524.5 + hh/24.0
