import sys, json, math, datetime
from openpyxl import load_workbook
def evs(f):
    H = load_workbook(f, data_only=True)['High-Low']
    return [(H.cell(r,2).value, H.cell(r,5).value) for r in range(5, H.max_row+1) if isinstance(H.cell(r,2).value, datetime.datetime)]
def cmp(label, ev, obs):
    dt=[];dh=[]
    for o,h in obs:
        e=min(ev,key=lambda x:abs((x[0]-o).total_seconds())); dt.append((e[0]-o).total_seconds()/60); dh.append(e[1]-h)
    r=lambda v: math.sqrt(sum(x*x for x in v)/len(v))
    print(f"{label}: n={len(dt)} time rms {r(dt):.1f} max {max(map(abs,dt)):.0f} min | height rms {r(dh):.3f} max {max(map(abs,dh)):.3f}")
mode=sys.argv[1]
if mode=='sp':
    raw=json.load(open('sandpt_raw.json'))
    obs=[(datetime.datetime.fromisoformat(i),h) for i,h,_ in raw if i<'2026-01-31']
    ev=evs('test_sp.xlsx'); print('first events', ev[:4])
    cmp('Spreadsheet vs BoM Sand Pt, Jan 2026 (AEDT)', ev, obs)
else:
    obs=[(datetime.datetime(2026,1,d,H,M),h) for d,H,M,h in json.load(open('bris_jan.json')) if d<31]
    cmp('Spreadsheet (Brisbane Bar selected) vs ANTT Jan 2026', evs('test_br.xlsx'), obs)
