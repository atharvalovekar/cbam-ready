# Study: what CBAM will cost Indian steel and aluminium exporters

## Why it matters now
- The EU's Carbon Border Adjustment Mechanism moved from reporting to paying on **Jan 1, 2026**. Importers buy CBAM certificates for 2026 imports from **Feb 2027**, and the first annual declaration is due **Sep 30, 2027**.
- India exported **4.03M tonnes** of finished steel to the EU in FY24, up from 1.95M in FY20, and the EU imported **€3.9B** of Indian iron and steel in 2024 (Down To Earth; GTRI). GTRI expects 15–22% price pressure on these exports.
- India's steel is more carbon-intensive than average: about **2.55 tCO2 per tonne vs 1.85** globally (Down To Earth), largely because of coal-based DRI.

## What the model shows
Using illustrative installation profiles (typical input ratios, not real plants), direct emissions only, as CBAM counts them for steel and aluminium:

| Route | Counted emissions (tCO2/t) | Cost per tonne at €60 / €80 / €100, once free allocation ends |
|---|---|---|
| Coal DRI + EAF billets | 2.45 | €147 / €196 / €245 |
| BF-BOF hot-rolled coil | 1.72 | €103 / €138 / €172 |
| Primary aluminium | 1.77 | €106 / €142 / €177 |
| Scrap EAF billets | 0.04 | €2 / €3 / €4 |

![Cost per tonne](cost_per_tonne_2034.png)

If all 4.03M tonnes shipped to the EU were made by the BF-BOF profile, the yearly bill at €80/t would be about **€555M**; on the coal-DRI profile, about **€791M**. The real mix sits somewhere between, and EU free allocation lowers the bill until 2034:

![Phase-out](phase_out.png)

## What an exporter can do first
1. **Measure, don't default.** EU default values carry mark-ups. A plant that monitors its own fuel, limestone and electrode use, and gets actual values from its DRI or pig-iron suppliers, usually reports less than the default.
2. **Know the precursor.** In the coal-DRI profile, about 99% of counted emissions come from the purchased sponge iron. Supplier choice moves the number more than anything inside the melt shop.
3. **Route mix is the long-term lever.** Moving the EU-bound share of output to scrap-EAF or gas-based DRI lines cuts the counted emissions sharply, because only direct emissions count for steel.
4. **Track India's carbon market.** A carbon price actually paid under India's Carbon Credit Trading Scheme can be deducted. CBAM Ready already takes it as an input.

## Limits
- Profiles are illustrative; real numbers need monitored plant data.
- EU CBAM product benchmarks are an input (0 by default), so 2026–2033 figures without a benchmark overstate the cost.
- Carbon price and EUR/INR are assumptions the user sets.

Run `python study/make_study.py` to rebuild the charts and `study_numbers.json`.
