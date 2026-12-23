# Australian tide prediction spreadsheet

An Excel workbook that predicts tides at Australian ports from harmonic constants, using formulas only (no macros).

**Workbook:** `Tide Predictor Sand Point and Brisbane Bar 2026-12-22.xlsx`

| Sheet | What it does |
|---|---|
| Read Me | How to use it, and why AusTides constants often fail to reproduce the official tide tables |
| Port | Pick the port from a drop-down |
| Port Library | Constants for each port: Sand Point (Pittwater), Brisbane Bar, and four blank columns for your own |
| Predict | Tide height every 10 minutes for 14 days, with a chart |
| High-Low | The high and low waters as a tide table |

Formula: h(t) = Z0 + Σ f·H·cos(V(t) + u − G), with astronomical arguments V and nodal corrections f, u from Schureman (1958).

## Why AusTides constants didn't match the tide tables

Tested on Brisbane Bar (22 AusTides constants) against 242 official 2026 high and low waters:

| Mistake | Effect |
|---|---|
| Phases treated as UTC (Greenwich) | Times wrong by 2.5 h RMS, up to 3.8 h. AusTides phases are referred to **local standard time**. |
| Z0 (mean sea level above LAT) left out | Every height about 1.3 m low |
| Second "O1" row on the AusTides Levels screen used as O1 | It is Q1. Height errors double. |
| Only M2, S2, K1, O1 | Times wrong by up to 57 min |
| No nodal corrections | Small at Brisbane; decimetres at diurnal ports in 2025–27 |

Done correctly: **6.5 min RMS in time, 0.05 m RMS in height** (official heights are rounded to 0.1 m).

## Sand Point (Pittwater)

The nearest tide-table port to Great Mackerel Beach (AHO port 60340, BoM NSW_TP032). Official AusTides constants are licensed, so the 22 constants here were **derived** by least-squares fitting to the Bureau of Meteorology's 1,415 high/low predictions for 2026. Each turning point must have the right height and zero slope.

- 2026: 2.4 min / 1.7 cm RMS
- 2027 dates not used in the fit: 2.5 min / 1.7 cm RMS

Z0 = 0.87 m, lower than Sydney's 0.98 m because each port's heights are measured from its own Lowest Astronomical Tide, not because the water is lower.

## Code (`code/`)

- `tide.py` – reference tide engine with the same formulas as the workbook
- `build.py` – writes the workbook: `python build.py out.xlsx 2026-12-21 2016 sandpt_const.json` (needs openpyxl; recalculate in Excel or LibreOffice afterwards)
- `fit.py` – fits the 22 constants to high/low events: `python fit.py . events.json out_const.json`
- `parse_bom.py` – turns a scraped BoM tide print page into high/low events
- `validate.py`, `check.py`, `test_bris.py`, `test2.py` – checks against BoM and the tide tables
- `sandpt_const.json` – the fitted Sand Point constants (phases in local standard time, UTC+10)
- `bris_const.py` – Brisbane Bar constants from the AusTides Manual 2026

The raw official tide tables used for fitting and testing are not included. The check scripts need them, so they won't run as-is.

## Sources

- Australian Hydrographic Office: AusTides Manual 2026; Australian National Tide Tables 2026 (AHP11)
- Bureau of Meteorology tide predictions, Sand Point (Pittwater)
- Schureman, P. (1958) *Manual of Harmonic Analysis and Prediction of Tides*, US Coast and Geodetic Survey SP-98

Not for navigation: use the official AHO and BoM predictions.
