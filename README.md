# Antalya rooftop PV · 22 kWp

How much energy would a south-facing rooftop array in Kömürcüler, Antalya, Türkiye export to the grid? PVsyst estimates **31,613 kWh per year**. This early-stage teaching project lets students trace that estimate back to monthly results, check units and explore seasonal variation in Python.

All production figures are simulated. The repository provides no evidence of installation or field validation.

## Quick start

Use Python 3.11 (tested on Windows with 3.11.9). Clone the repository and create an isolated environment.

```sh
git clone https://github.com/GAksoz/pv-system-design-analysis-antalya.git
cd pv-system-design-analysis-antalya
python -m venv .venv
```

Use `python3.11` for environment creation if needed. Activate with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` in Bash or Zsh on Linux/macOS.

```sh
python -m pip install -r requirements.txt
python analysis.py
python -m unittest discover -s tests -v
```

Close the interactive plot to see the final summary. For headless use, set `$env:MPLBACKEND="Agg"` in PowerShell or `export MPLBACKEND=Agg` in Bash/Zsh. Each run writes `outputs/pv_analysis.png` beside the script's source tree, preserving the original dashboard below.

![Original simulation dashboard showing monthly and cumulative exports, seasonal shares and system parameters](pv_analysis.png)

## System and simulation methodology

The [PVsyst V8.0.20 trial report](22kWp_PV_System_Simulation_Report.pdf) dated 8 March 2026 describes a grid-connected system with unlimited grid acceptance. Pages 2–3 specify a free horizon, no 3D scene or near shading, Perez transposition and synthetic Meteonorm 8.2 weather (2003–2013, Sat=100%).

| Parameter | Simulation input |
|---|---|
| Site | 37.07° N, 30.62° E, 297 m, UTC+3 |
| Fixed plane | 7° tilt, 0° azimuth (south), albedo 0.20 |
| TSM-DE19-550 | 4 strings of 10 series modules × 550 Wp = 22 kWp |
| Module area and STC efficiency | 105 m² and 21.05% as displayed |
| SUN2000-20KTL-M2 | One inverter, 20 kWac nominal, 160–950 V operating range |
| DC/AC ratio | 22 / 20 = 1.10 |

[System specifications](system_specs.xlsx) associate the models with Trina Solar and Huawei. Page 3 lists both manufacturers as Generic. The workbook is a reference summary, not independent equipment certification.

## Performance and losses

| Annual quantity | PVsyst pages 4–5 |
|---|---:|
| Horizontal / in-plane / effective irradiation | 1,627.9 / 1,704.7 / 1,642.6 kWh/m² |
| Array output | 32,492 kWh |
| Grid export (E_Grid) | 31,613 kWh |
| Specific production | 1,437 kWh/kWp/year |
| Performance ratio | 84.29% |

Page 3 sets thermal coefficients Uc = 20 W/m²K and Uv = 0, wiring loss at STC of 1.50%, module mismatch of 2.00% at MPP and string mismatch of 0.05%. Page 5 gives annual effects at successive stages. These percentages have different bases.

| Stage | Effect |
|---|---:|
| Plane orientation / incidence angle modifier | +4.7% / −3.6% |
| Irradiance level / temperature | −0.7% / −7.0% |
| Module quality / combined mismatch | +0.4% / −2.0% |
| DC wiring | −1.0% |
| Inverter operation / night consumption | −2.6% / −0.1% |

## Python workflow and example results

[analysis.py](analysis.py) reads [monthly production](monthly_production.xlsx), sheet **Monthly Production**, headers in row 3, months and kWh in A4:B15. Each entry agrees with page 4 E_Grid. The loader checks month order, numeric values and the TOTAL marker. Python recomputes totals independently of Excel formulas.

- The displayed months sum to **31,612 kWh**, 1 kWh below the annual row. Rounding could explain the difference. Unrounded values are unavailable. Both totals are preserved.
- Dividing the monthly sum by 22 kWp gives **1,436.9 kWh/kWp/year**. Mean monthly export is 2,634 kWh. July peaks at 3,942 kWh and December reaches 1,312 kWh.
- Winter (Dec–Feb), spring, summer and autumn contribute 4,418, 9,042, 11,358 and 6,794 kWh respectively. The dashboard also shows cumulative export.
- Capacity, area, module count and PR are case constants. PR comes from the report. Python does not simulate losses or rerun PVsyst.

### Experimental linear regression

Ordinary least squares fits monthly E_Grid against month number (1–12). Training and scoring reuse all 12 observations. **Training MAE is 856 kWh and R² is 0.003**. A straight line misses the seasonal peak. There is no independent test period, so these scores cannot establish forecast accuracy. No random split or seed is involved.

## Reproducibility and development

[Requirements](requirements.txt) pin direct dependencies. Transitive versions and font rendering can vary. The PDF and workbooks support reproducing the analysis only. Native simulation project files and hourly weather inputs are absent.

[Tests](tests/test_analysis.py) cover input validation, report values, seasonal totals, regression and PNG generation. The [CI workflow](.github/workflows/ci.yml) runs checks on pushes and pull requests. See [contributing](CONTRIBUTING.md) and the [roadmap](ROADMAP.md) for proposed multi-site analysis and forecasting research.

## License and author

The [MIT License](LICENSE) covers only Gani Aksöz's original source code, tests, automation and documentation in this repository. It does not grant rights to the PDF, either Excel workbook, dashboard images, or third-party material embedded in any file, including simulation data and manufacturer content.

Simulation figures and tables are credited to PVsyst V8.0.20, using synthetic Meteonorm 8.2 weather. Permission to redistribute the full trial report and derived materials has not been independently confirmed. Check the applicable terms before reusing these assets.

Gani Aksöz · Electrical and Electronics Engineering student
