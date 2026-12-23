import sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.datavalidation import DataValidation

OUT = sys.argv[1]
START = datetime.datetime(*map(int, sys.argv[2].split('-'))) if len(sys.argv) > 2 else datetime.datetime(2026, 12, 21)
NROWS = int(sys.argv[3]) if len(sys.argv) > 3 else 2016

F = 'Arial'
fnt = Font(name=F, size=10); bold = Font(name=F, size=10, bold=True)
blue = Font(name=F, size=10, color='0000FF'); green = Font(name=F, size=10, color='008000')
title = Font(name=F, size=14, bold=True); h2 = Font(name=F, size=11, bold=True)
yellow = PatternFill('solid', fgColor='FFFF00'); grey = PatternFill('solid', fgColor='EDEDED')
head = PatternFill('solid', fgColor='D9E1F2')
thin = Side(style='thin', color='999999'); box = Border(top=thin, bottom=thin, left=thin, right=thin)
wrap = Alignment(wrap_text=True, vertical='top')

wb = Workbook()

# ---------------------------------------------------------------- Port Library sheet
import json as _json
SP = _json.load(open(sys.argv[4] if len(sys.argv) > 4 else 'sandpt_const.json'))
LIB_PORTS = ['Brisbane Bar', 'Sand Point (Pittwater)', 'My port 1', 'My port 2', 'My port 3', 'My port 4']
LC = ['C', 'D', 'E', 'F', 'G', 'H']
LIBN = "'Port Library'"
P = wb.active; P.title = 'Port'
L = wb.create_sheet('Port Library')
L['A1'] = 'Port library – one column per port. Paste AusTides constants into a "My port" column, then pick it on the Port sheet.'; L['A1'].font = title
lib_rows = [('Port name', 3), ('Phase time zone (h ahead of UTC)', 4), ('Z0 – MSL above LAT (m)', 5), ('Chart datum correction (m)', 6), ('Source', 7)]
for lab, r in lib_rows: L.cell(r, 1, lab).font = bold
L.cell(9, 1, 'Amplitude H (m)').font = h2; L.cell(33, 1, 'Phase g (°, local standard time)').font = h2
LIB_SRC = ['AusTides Manual 2026 §3.2 (AHO). Z0 = MSL 1.33 m from ANTT 2026 Ch.4 (AusTides shows 1.29).',
           'Derived: least-squares fit to 1,415 BoM 2026 high/low predictions for Sand Pt (NSW_TP032). Reproduces BoM to ~2.5 min / 2 cm, incl. held-out 2027 dates.',
           'Your data', 'Your data', 'Your data', 'Your data']
# Constituent table
HDR = ['Constituent', 'Amplitude H (m)', 'Phase g (°, zone time)', 'Speed (°/h)', 'Greenwich phase G (°)',
       'T', 's', 'h', 'p', 'N', 'p1', 'Const (°)', 'Nodal type', 'f power', 'u multiplier', 'Notes']
TOP = 10
for j, t in enumerate(HDR):
    c = P.cell(TOP, 1 + j, t); c.font = bold; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = box
P.row_dimensions[TOP].height = 30
# Nodal types: 1 none,2 M2,3 O1,4 K1,5 K2,6 Mf,7 Mm,8 L2
CON = [
 ('M2', .708, 275.1, (2,-2, 2, 0,0,0,   0), 2, 1, 1, 'Principal lunar semidiurnal'),
 ('S2', .193, 302.0, (2, 0, 0, 0,0,0,   0), 1, 1, 0, 'Principal solar semidiurnal'),
 ('K1', .213, 171.3, (1, 0, 1, 0,0,0, -90), 4, 1, 1, 'Luni-solar diurnal'),
 ('O1', .117, 131.4, (1,-2, 1, 0,0,0,  90), 3, 1, 1, 'Principal lunar diurnal'),
 ('SA', .050,  15.7, (0, 0, 1, 0,0,0,   0), 1, 1, 0, 'Solar annual (seasonal MSL). Schureman convention V = h'),
 ('SSA',.007, 152.5, (0, 0, 2, 0,0,0,   0), 1, 1, 0, 'Solar semi-annual'),
 ('MM', .005,   9.3, (0, 1, 0,-1,0,0,   0), 7, 1, 1, 'Lunar monthly'),
 ('MSF',.003,  68.0, (0, 2,-2, 0,0,0,   0), 2, 1,-1, 'Luni-solar synodic fortnightly'),
 ('MF', .005,   5.5, (0, 2, 0, 0,0,0,   0), 6, 1, 1, 'Lunar fortnightly'),
 ('S1', .014, 103.8, (1, 0, 0, 0,0,0, 180), 1, 1, 0, 'Solar diurnal (radiational)'),
 ('Q1', .024, 102.8, (1,-3, 1, 1,0,0,  90), 3, 1, 1, 'Larger lunar elliptic diurnal. AusTides may label this row "O1" a 2nd time – put it here'),
 ('P1', .060, 169.3, (1, 0,-1, 0,0,0,  90), 1, 1, 0, 'Principal solar diurnal'),
 ('N2', .139, 265.4, (2,-3, 2, 1,0,0,   0), 2, 1, 1, 'Larger lunar elliptic semidiurnal'),
 ('NU2',.031, 253.9, (2,-3, 4,-1,0,0,   0), 2, 1, 1, 'Larger lunar evectional'),
 ('K2', .058, 294.5, (2, 0, 2, 0,0,0,   0), 5, 1, 1, 'Luni-solar semidiurnal'),
 ('L2', .037, 265.1, (2,-1, 2,-1,0,0, 180), 8, 1, 1, 'Smaller lunar elliptic semidiurnal'),
 ('2N2',.022, 251.4, (2,-4, 2, 2,0,0,   0), 2, 1, 1, 'Lunar elliptic semidiurnal 2nd order'),
 ('MU2',.026, 344.2, (2,-4, 4, 0,0,0,   0), 2, 1, 1, 'Variational'),
 ('T2', .011, 319.1, (2, 0,-1, 0,0,1,   0), 1, 1, 0, 'Larger solar elliptic'),
 ('M4', .014, 133.4, (4,-4, 4, 0,0,0,   0), 2, 2, 2, 'Shallow water overtide of M2'),
 ('MS4',.008, 150.6, (4,-2, 2, 0,0,0,   0), 2, 1, 1, 'Shallow water quarter-diurnal'),
 ('2MS6',.011,161.0, (6,-4, 4, 0,0,0,   0), 2, 2, 2, 'Shallow water sixth-diurnal'),
]

SPD = {n: (H, g) for n, H, g in SP['cons']}
lib_vals = [[(H, g) for (nm, H, g, *_r) in CON], [SPD[nm] for (nm, *_r) in CON]] + [[(None, None)] * len(CON)] * 4
lib_hdr = [[LIB_PORTS[0], 10, 1.33, 0.0], [LIB_PORTS[1], 10, SP['Z0'], 0.0]] + [[p, 10, None, 0.0] for p in LIB_PORTS[2:]]
for j, col in enumerate(LC):
    for i, v in enumerate(lib_hdr[j]):
        c = L[f'{col}{3+i}']; c.value = v; c.font = blue if i else bold; c.fill = yellow; c.border = box
        if i == 2: c.number_format = '0.000'
    L[f'{col}7'] = LIB_SRC[j]; L[f'{col}7'].font = Font(name=F, size=8, italic=True); L[f'{col}7'].alignment = wrap
    for k, (H, g) in enumerate(lib_vals[j]):
        for rr, v, fm in ((10 + k, H, '0.0000'), (34 + k, g, '0.0')):
            c = L[f'{col}{rr}']; c.value = v; c.font = blue; c.fill = yellow; c.border = box; c.number_format = fm
    L.column_dimensions[col].width = 22
for k, (nm, *_r) in enumerate(CON):
    L.cell(10 + k, 2, nm).font = bold; L.cell(34 + k, 2, nm).font = bold
L.row_dimensions[7].height = 70
L.column_dimensions['A'].width = 32; L.column_dimensions['B'].width = 7
L['A57'] = ('Phases must be AusTides-style: referred to the LOCAL STANDARD time zone given in row 4. AusTides may list Q1 as a second "O1" – '
            'put it in the Q1 row. Leave unused amplitudes blank.'); L['A57'].font = Font(name=F, size=9, italic=True)
L.freeze_panes = 'C8'

for c in P['A1:Z60']:
    for x in c: x.font = fnt
P['A1'] = 'Selected port – constants are pulled from the Port Library sheet'; P['A1'].font = title
P['A2'] = 'Choose the port in the yellow cell. To add a port, fill a "My port" column on the Port Library sheet.'; P['A2'].font = fnt
P['A4'] = 'Port'; P['A4'].font = bold
P['B4'] = LIB_PORTS[1]; P['B4'].font = blue; P['B4'].fill = yellow; P['B4'].border = box
dv = DataValidation(type='list', formula1=f"={LIBN}!$C$3:$H$3", allow_blank=False); P.add_data_validation(dv); dv.add('B4')
P['B8'] = f'=MATCH($B$4,{LIBN}!$C$3:$H$3,0)'; P['A8'] = 'Library column #'; P['A8'].font = bold
labels = [('Phase time zone (hours ahead of UTC)', 4, '0.0',
  'AusTides phases are referred to LOCAL STANDARD time (header "Local standard time zone: -10:00 UTC" → 10). 0 only for Greenwich phases. Daylight saving goes on the Predict sheet, not here.'),
 ('Z0 – mean sea level above LAT (m)', 5, '0.000',
  'MSL above the port\'s own LAT/chart datum. Each port\'s LAT is set by its own tide, so Z0 differs between nearby ports even though the water level is the same.'),
 ('Chart datum correction (m, added to heights)', 6, '0.00', 'AusTides "Source" tab → To Chart Datum Corrections. Usually 0.0.')]
for i, (lab, lr, fm, com) in enumerate(labels):
    r = 5 + i
    P.cell(r, 1, lab).font = bold
    c = P.cell(r, 2, f'=INDEX({LIBN}!$C${lr}:$H${lr},$B$8)'); c.font = green; c.number_format = fm
    c.comment = Comment(com, 'Tide model', width=400, height=120)
    P.cell(r, 3, com).font = Font(name=F, size=8, italic=True, color='555555')
P.column_dimensions['C'].width = 14
RATES = 'Port!$H$5'  # placeholder unused
r0 = TOP + 1
for k, (nm, H, g, co, typ, fp, um, note) in enumerate(CON):
    r = r0 + k
    P.cell(r, 1, nm).font = bold
    for col, lr, fm in ((2, 10 + k, '0.0000'), (3, 34 + k, '0.0')):
        c = P.cell(r, col, f'=N(INDEX({LIBN}!$C${lr}:$H${lr},$B$8))'); c.font = green; c.border = box
        c.number_format = fm
    # speed from Doodson-style coefficients and rates of T,s,h,p,N,p1 (deg/hour)
    P.cell(r, 4, f'=F{r}*15+G{r}*0.5490165+H{r}*0.0410686+I{r}*0.0046418+J{r}*-0.0022064+K{r}*0.0000020').number_format = '0.0000000'
    P.cell(r, 5, f'=MOD(C{r}-D{r}*$B$5,360)').number_format = '0.0'
    for j, v in enumerate(co): P.cell(r, 6 + j, v).fill = grey
    P.cell(r, 13, typ).fill = grey; P.cell(r, 14, fp).fill = grey; P.cell(r, 15, um).fill = grey
    P.cell(r, 16, note).font = Font(name=F, size=9, color='555555')
    for col in range(1, 17): P.cell(r, col).border = box
r_last = r0 + len(CON) - 1
P.cell(r_last + 2, 1, 'Nodal types: 1 = none, 2 = M2, 3 = O1, 4 = K1, 5 = K2, 6 = Mf, 7 = Mm, 8 = L2 (Schureman 1958 formulas, on the Predict sheet).').font = Font(name=F, size=9, italic=True)
P.cell(r_last + 3, 1, 'Columns F–L: V = T·a + s·b + h·c + p·d + N·e + p1·f + const, where T = hour angle of mean sun, s/h/p/N/p1 = mean longitudes of Moon, Sun, lunar perigee, lunar node, solar perigee.').font = Font(name=F, size=9, italic=True)
P.cell(r_last + 4, 1, 'Speeds in column D are computed from those coefficients – they are not typed in. Greenwich phase G = g − speed × zone (column E).').font = Font(name=F, size=9, italic=True)
P.cell(r_last + 5, 1, 'Values here are pulled from the Port Library sheet – edit them there.').font = Font(name=F, size=9, italic=True)
widths = [26, 12, 13, 12, 12, 5, 5, 5, 5, 5, 5, 8, 8, 7, 9, 60]
for j, w in enumerate(widths): P.column_dimensions[CL(j + 1)].width = w
P.column_dimensions['A'].width = 38
P.freeze_panes = 'A11'

# ---------------------------------------------------------------- Predict sheet
S = wb.create_sheet('Predict')
S['A1'] = 'Tide prediction (height above LAT, m)'; S['A1'].font = title
S['A2'] = 'Start (local clock time)'; S['A2'].font = bold
S['B2'] = START; S['B2'].number_format = 'yyyy-mm-dd hh:mm'
S['A3'] = 'Clock offset (hours ahead of UTC)'; S['A3'].font = bold
S['B3'] = 11
S['A4'] = 'Interval (minutes)'; S['A4'].font = bold
S['B4'] = 10
for a in ('B2', 'B3', 'B4'):
    S[a].font = blue; S[a].fill = yellow; S[a].border = box
S['B3'].comment = Comment('Offset of the times you want to READ. Standard time: QLD/NSW/VIC/TAS = 10, SA/NT = 9.5, WA = 8. '
                          'During daylight saving (NSW, VIC, TAS, ACT, SA) use 11 / 10.5. This is independent of the phase time zone on the Port sheet.', 'Tide model', width=380, height=120)
S['B4'].comment = Comment(f'Rows below cover {NROWS} intervals (e.g. 10 min × {NROWS} = {NROWS*10/1440:.0f} days).', 'Tide model')
S['C2'] = '=Port!B4'; S['C2'].font = green
S['C3'] = 'Mean sea level Z0 →'; S['D3'] = '=Port!B6'; S['D3'].font = green
S['C4'] = 'CD correction →'; S['D4'] = '=Port!B7'; S['D4'].font = green

R0 = 8
cols = ['Local time', 'Height (m LAT)', 'High/Low', 'Event time', 'Event height', 'Event #',
        'UTC (Excel serial)', 'T centuries J2000', 'T (°)', 's (°)', 'h (°)', 'p (°)', 'N (°)', 'p1 (°)',
        'I (rad)', 'ν (rad)', 'ξ (rad)', "ν' (rad)", "2ν'' (rad)", 'P (rad)', 'tan²(I/2)']
ftypes = ['none', 'M2', 'O1', 'K1', 'K2', 'Mf', 'Mm', 'L2']
cols += ['f ' + t for t in ftypes] + ['u ' + t + ' (°)' for t in ftypes] + [c[0] for c in CON]
for j, t in enumerate(cols):
    c = S.cell(R0 - 1, 1 + j, t); c.font = bold; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = box
S.row_dimensions[R0 - 1].height = 30
S.cell(R0 - 2, 7, 'Astronomical arguments and nodal corrections (Schureman 1958) →').font = Font(name=F, size=9, italic=True)
S.cell(R0 - 2, 38, 'Contribution of each constituent (m) = f·H·cos(V + u − G) →').font = Font(name=F, size=9, italic=True)
S.cell(R0 - 2, 1, 'Columns C–F mark turning points, refined with a parabola through the three surrounding points.').font = Font(name=F, size=9, italic=True)

ci = {n: CL(i + 1) for i, n in enumerate(cols)}
FC = [CL(22 + i) for i in range(8)]   # f columns V..AC
UC = [CL(30 + i) for i in range(8)]   # u columns AD..AK
CC = [CL(38 + i) for i in range(len(CON))]  # contributions AL..
first, last = R0, R0 + NROWS - 1
for i in range(NROWS):
    r = R0 + i
    w = lambda col, f, fmt=None: (S.cell(r, col, f), fmt and setattr(S.cell(r, col), 'number_format', fmt))
    w(1, '=$B$2+%d*$B$4/1440' % i, 'yyyy-mm-dd hh:mm')
    w(2, f'=Port!$B$6+Port!$B$7+SUM({CC[0]}{r}:{CC[-1]}{r})', '0.000')
    if 0 < i < NROWS - 1:
        w(3, f'=IF(AND(B{r}>B{r-1},B{r}>=B{r+1}),"High",IF(AND(B{r}<B{r-1},B{r}<=B{r+1}),"Low",""))')
        d = f'(B{r-1}-B{r+1})/(2*(B{r-1}-2*B{r}+B{r+1}))'
        w(4, f'=IF(C{r}="","",A{r}+{d}*$B$4/1440)', 'yyyy-mm-dd hh:mm')
        w(5, f'=IF(C{r}="","",B{r}-(B{r-1}-B{r+1})*{d}/4)', '0.00')
    else:
        w(3, '')
    w(6, f'=IF(C{r}="",{"0" if i == 0 else f"F{r-1}"},{"1" if i == 0 else f"F{r-1}+1"})')
    w(7, f'=A{r}-$B$3/24', 'yyyy-mm-dd hh:mm')
    w(8, f'=(G{r}-36526.5)/36525', '0.0000000')
    w(9, f'=180+360*MOD(G{r},1)', '0.00')
    w(10, f'=MOD(218.3164477+481267.88123421*H{r},360)', '0.00')
    w(11, f'=MOD(280.46646+36000.76983*H{r},360)', '0.00')
    w(12, f'=MOD(83.3532465+4069.0137287*H{r},360)', '0.00')
    w(13, f'=MOD(125.04452-1934.136261*H{r},360)', '0.00')
    w(14, f'=MOD(282.93768+1.71946*H{r},360)', '0.00')
    N = f'RADIANS(M{r})'
    w(15, f'=ACOS(0.9137-0.03569*COS({N}))', '0.00000')
    w(16, f'=ASIN(0.08893*SIN({N})/SIN(O{r}))', '0.00000')
    w(17, f'={N}-2*ATAN(0.64412*TAN({N}/2))-P{r}', '0.00000')
    w(18, f'=ATAN2(SIN(2*O{r})*COS(P{r})+0.3347,SIN(2*O{r})*SIN(P{r}))', '0.00000')
    w(19, f'=ATAN2(SIN(O{r})^2*COS(2*P{r})+0.0727,SIN(O{r})^2*SIN(2*P{r}))', '0.00000')
    w(20, f'=RADIANS(L{r})-Q{r}', '0.00000')
    w(21, f'=TAN(O{r}/2)^2', '0.00000')
    # f
    fM2 = f'COS(O{r}/2)^4/0.9154'
    fs = ['1', fM2, f'SIN(O{r})*COS(O{r}/2)^2/0.38',
          f'SQRT(0.8965*SIN(2*O{r})^2+0.6001*SIN(2*O{r})*COS(P{r})+0.1006)',
          f'SQRT(19.0444*SIN(O{r})^4+2.7702*SIN(O{r})^2*COS(2*P{r})+0.0981)',
          f'SIN(O{r})^2/0.1578', f'(2/3-SIN(O{r})^2)/0.5021',
          f'{FC[1]}{r}*SQRT(1-12*U{r}*COS(2*T{r})+36*U{r}^2)']
    us = ['0', f'DEGREES(2*Q{r}-2*P{r})', f'DEGREES(2*Q{r}-P{r})', f'DEGREES(-R{r})', f'DEGREES(-S{r})',
          f'DEGREES(-2*Q{r})', '0',
          f'DEGREES(2*Q{r}-2*P{r}-ATAN2(1/(6*U{r})-COS(2*T{r}),SIN(2*T{r})))']
    for j in range(8):
        w(22 + j, '=' + fs[j], '0.0000')
        w(30 + j, '=' + us[j], '0.00')
    for k in range(len(CON)):
        pr = r0 + k
        V = (f'Port!$F${pr}*$I{r}+Port!$G${pr}*$J{r}+Port!$H${pr}*$K{r}+Port!$I${pr}*$L{r}'
             f'+Port!$J${pr}*$M{r}+Port!$K${pr}*$N{r}+Port!$L${pr}')
        f_ = f'INDEX($V{r}:$AC{r},Port!$M${pr})^Port!$N${pr}'
        u_ = f'INDEX($AD{r}:$AK{r},Port!$M${pr})*Port!$O${pr}'
        w(38 + k, f'=Port!$B${pr}*{f_}*COS(RADIANS({V}+{u_}-Port!$E${pr}))', '0.0000')
for j in range(len(cols)):
    S.column_dimensions[CL(j + 1)].width = 10
S.column_dimensions['A'].width = 17; S.column_dimensions['D'].width = 17; S.column_dimensions['G'].width = 17
S.column_dimensions['B'].width = 11
S.freeze_panes = S.cell(R0, 3)

# chart
ch = ScatterChart(); ch.title = 'Predicted tide (m above LAT)'; ch.style = 13
ch.x_axis.title = 'Local time'; ch.y_axis.title = 'Height (m)'
ch.x_axis.number_format = 'dd-mmm hh:mm'; ch.x_axis.majorTimeUnit = 'days'
xs = Reference(S, min_col=1, min_row=R0, max_row=last); ys = Reference(S, min_col=2, min_row=R0 - 1, max_row=last)
se = Series(ys, xs, title_from_data=True); se.marker.symbol = 'none'; se.smooth = False
se.graphicalProperties.line.width = 15000
ch.series.append(se); ch.legend = None
ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
ch.title.overlay = False; ch.x_axis.title.overlay = False; ch.y_axis.title.overlay = False
ch.height = 9; ch.width = 30
S.add_chart(ch, 'F1')
S.row_dimensions[1].height = 18

# ---------------------------------------------------------------- High / Low sheet
H_ = wb.create_sheet('High-Low', 1)
H_['A1'] = 'High and low waters'; H_['A1'].font = title
H_['A2'] = '=Port!B4&"   ·   times at UTC"&IF(Predict!B3>=0,"+","")&Predict!B3&"   ·   heights in m above LAT (+ chart datum correction)"'
H_['A2'].font = fnt
for j, t in enumerate(['#', 'Date', 'Time', 'High / Low', 'Height (m)']):
    c = H_.cell(4, 1 + j, t); c.font = bold; c.fill = head; c.border = box
NE = 250
rng = f'Predict!$F${first}:$F${last}'
for k in range(1, NE + 1):
    r = 4 + k
    H_.cell(r, 1, k).font = fnt
    m = f'MATCH(A{r},{rng},0)'
    H_.cell(r, 2, f'=IFERROR(INDEX(Predict!$D${first}:$D${last},{m}),"")').number_format = 'ddd dd-mmm-yyyy'
    H_.cell(r, 3, f'=IF(B{r}="","",B{r})').number_format = 'hh:mm'
    H_.cell(r, 4, f'=IFERROR(INDEX(Predict!$C${first}:$C${last},{m}),"")')
    H_.cell(r, 5, f'=IFERROR(INDEX(Predict!$E${first}:$E${last},{m}),"")').number_format = '0.00'
    for col in range(1, 6): H_.cell(r, col).font = fnt
for col, wd in zip('ABCDE', (5, 18, 8, 11, 11)): H_.column_dimensions[col].width = wd
H_.freeze_panes = 'A5'

# ---------------------------------------------------------------- Read Me / diagnosis
M = wb.create_sheet('Read Me', 0)
M.column_dimensions['A'].width = 4; M.column_dimensions['B'].width = 34; M.column_dimensions['C'].width = 110
M['B1'] = 'Australian tide predictor – harmonic method'; M['B1'].font = title
row = 3
def para(lbl, txt, f=fnt):
    global row
    M.cell(row, 2, lbl).font = bold; M.cell(row, 2).alignment = wrap
    c = M.cell(row, 3, txt); c.font = f; c.alignment = wrap
    M.row_dimensions[row].height = max(15, 14 * (len(txt) // 120 + 1 + txt.count('\n')))
    row += 1
M.cell(row, 2, 'How to use').font = h2; row += 1
para('1. Port sheet', 'Pick the port from the drop-down. Included: Sand Point (Pittwater) and Brisbane Bar. To add a port: in AusTides open it → LEVELS, '
     'and copy each constituent\'s Amplitude and Phase, the time zone and Z0 into a "My port" column on the Port Library sheet.')
para('2. Predict sheet', 'Set the start date/time, the clock offset you want to read times in (add 1 h for daylight saving), and the interval. '
     f'{NROWS} rows are calculated (14 days at 10 min).')
para('3. High-Low sheet', 'Lists the turning points as a tide table.')
para('Formula', 'h(t) = Z0 + Σ f·H·cos(V(t) + u − G), with V from the astronomical longitudes at time t (UTC), '
     'f and u the 18.6-year nodal corrections, and G = g − speed × zone the phase converted from local zone time to Greenwich.')
row += 1
M.cell(row, 2, 'Why AusTides constants did not reproduce the tide tables').font = h2; row += 1
para('Test', 'Brisbane Bar: 22 constants from the AusTides Manual 2026 vs 242 official 2026 high/low waters from the Australian National '
     'Tide Tables (AHP11 2026; January and May–August). Each likely mistake was switched on one at a time:')
for j, t in enumerate(['Variant', 'Result vs official table']):
    c = M.cell(row, 2 + j, t); c.font = bold; c.fill = head; c.border = box
row += 1
rows = [
 ('Correct method (this workbook)', 'Times RMS 6 min (max 17); heights RMS 0.05 m, bias −0.01 m. Official heights are rounded to 0.1 m.'),
 ('Phases treated as Greenwich (UTC)', 'Times RMS 152 min, up to 3.8 h out; heights up to 2.2 m out. AusTides phases are referred to LOCAL STANDARD TIME, '
  'not UTC. Most textbooks, apps and code assume Greenwich phases. THIS IS THE MOST LIKELY CAUSE.'),
 ('Z0 omitted', 'Every height 1.34 m too low – AusTides constants give the tide about MSL; predictions are above LAT.'),
 ('Z0 = AusTides "Prediction Datum" 1.29', 'Heights 0.04 m low all year. The tide-table MSL (1.33) fits better.'),
 ('Q1 row read as a second "O1"', 'The Levels screen in the manual lists O1 twice; the 2nd one (0.024 m, 102.8°) is Q1. '
  'If a lookup by name picks it up as O1: heights RMS 0.11 m, max 0.24 m.'),
 ('Only M2, S2, K1, O1', 'Times RMS 24 min (max 57); heights max 0.37 m out.'),
 ('No nodal corrections (f, u)', 'Small at Brisbane (semidiurnal) but 2025–27 is near the 18.6-yr peak: K1 ×1.11, O1 ×1.18, K2 ×1.29. '
  'At diurnal ports (Gulf of Carpentaria, Fremantle, NW Shelf) this is decimetres.'),
 ('Sa phase convention', 'Sa uses V = h (Schureman). The other common convention (V = h − p1, Foreman/UTide) moves Sa by ≈283° and gave a seasonal bias of up to 0.10 m.'),
]
for a, b in rows:
    M.cell(row, 2, a).font = fnt; c = M.cell(row, 3, b); c.font = fnt; c.alignment = wrap
    M.cell(row, 2).alignment = wrap
    M.cell(row, 2).border = box; c.border = box
    M.row_dimensions[row].height = 14 * (len(b) // 110 + 1)
    row += 1
row += 1
M.cell(row, 2, 'Great Mackerel Beach → Sand Point (Pittwater)').font = h2; row += 1
para('Nearest port', 'Sand Point (AHO port 60340, 33°36\'S 151°19\'E) is about 2 km across Pittwater from Great Mackerel Beach – the nearest port '
     'in the official tables. Officially it is predicted from Sydney (Fort Denison) with a +0000 time difference.')
para('Where the constants came from', 'AusTides (paid) has the official constants. The ones here were derived by least-squares fitting the 22 AusTides-style '
     'constituents to all 1,415 BoM 2026 high/low predictions for Sand Pt, requiring the right height and zero slope at each turning point. '
     'Check: 2.4 min / 1.7 cm RMS over 2026; 2.5 min / 1.7 cm RMS on 2027 dates not used in the fit. If you have AusTides, paste the official set into a "My port" column.')
para('Why Z0 is 0.87 m, not 0.98 m like Sydney', 'Heights are measured from each port\'s own Lowest Astronomical Tide (chart datum), not a common level. '
     'Sand Point\'s LAT sits 11 cm closer to mean sea level than Fort Denison\'s, so the same sea level reads 0.87 m there. The ANTT 2026 tidal-levels '
     'table and the BoM predictions both give 0.87 m. Sand Point heights therefore match the depths on the Pittwater chart.')
para('Seasonal sea level', 'The BoM Sand Point predictions carry no annual (Sa) term – the fit found 0.0 m. Real Pittwater water levels swing a few cm '
     'with the seasons, and more with weather.')
row += 1
M.cell(row, 2, 'Other traps').font = h2; row += 1
para('Excel trig', 'COS() takes radians. Phases and arguments are in degrees, so wrap them in RADIANS().')
para('Daylight saving', 'Phases stay on standard time all year. In summer the official NSW/VIC/TAS/SA tables add an hour; set the clock offset to 11 (10.5 SA).')
para('Remaining error', 'AusTides gives 22 constants (the same limit as its "user defined ports"). Official standard-port predictions use the full '
     'analysis, often 60+ constituents, so expect several minutes and a few centimetres of difference. That gap is larger at shallow, '
     'estuarine ports where overtides matter.')
para('Secondary ports', 'AusTides predicts secondary ports from harmonic constants too, so this workbook works for them as well.')
para('Not for navigation', 'Use the official AHO / BoM predictions for navigation. Weather (surge, wind, pressure) is not included.')
row += 1
para('Sources', 'AusTides Manual 2026, AHO (hydro.gov.au); Australian National Tide Tables 2026, AHP11, AHO; '
     'Schureman, P. (1958) Manual of Harmonic Analysis and Prediction of Tides, US Coast & Geodetic Survey SP-98 (V, f, u formulas); '
     'Meeus, Astronomical Algorithms (mean longitudes).', Font(name=F, size=9))

wb.save(OUT)
print('saved', OUT)
