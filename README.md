# CBAM Ready

**Work out the EU carbon border cost of your steel or aluminium before your EU buyer does.**

From 2026 EU importers pay for the carbon embedded in Indian steel and aluminium (CBAM). Large mills have consultants; small and mid-sized exporters mostly don't, and compliance support is quoted at ₹5–10M for MSMEs (Down To Earth). CBAM Ready gives them the calculation, the cost path and a working file to share with their importer.

## What it does
- **Specific embedded emissions (SEE)** with the calculation-based method: fuels (IPCC 2006 net calorific values and emission factors, overridable with measured values), process materials (limestone, dolomite, electrodes, anodes, PFCs), precursors (e.g. DRI, pig iron), and deductions for waste gas and exported heat.
- **Direct vs indirect:** indirect (electricity × grid factor) is calculated and reported, and counted only for sectors where CBAM counts it. For iron, steel and aluminium only direct emissions are counted.
- **Certificate cost by year, 2026–2034:** EU free-allocation phase-out (97.5% retained in 2026 down to 0% in 2034), optional product benchmark, deduction for carbon price paid in India, 50-tonne importer exemption, € and ₹.
- **Carbon-price sensitivity.**
- **Excel working file** with summary, source streams and cost path, to share with the EU importer.
- **Streamlit app** and a short **exposure study** in [`study/`](study/README.md).

![Cost per tonne](study/cost_per_tonne_2034.png)

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
pytest -q
python study/make_study.py
```

## Layout
```
cbam_ready/  factors.py  emissions.py  cost.py  report.py  profiles.py
app.py       Streamlit front end
study/       exposure study, charts
tests/       unit tests + headless app test
```

## Limits
- A planning tool. The official CBAM declaration uses the EU's templates and the CBAM registry; this tool does not file anything.
- Built-in installation profiles are illustrative, not real plants.
- EU benchmarks, the carbon price and EUR/INR are user inputs. Check the latest EU rules before relying on any figure.
