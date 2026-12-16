"""Streamlit front end: `streamlit run app.py`."""
from __future__ import annotations

import io
import tempfile

import streamlit as st

from cbam_ready.cost import CostInputs, cost_path, price_sensitivity
from cbam_ready.emissions import FuelUse, Installation, Precursor, ProcessInput, specific_embedded_emissions
from cbam_ready.factors import FUELS, PROCESS
from cbam_ready.profiles import ALL, ILLUSTRATIVE_NOTE, INDIA_GRID_EF
from cbam_ready.report import write_report

st.set_page_config(page_title="CBAM Ready", layout="wide")
st.title("CBAM Ready")
st.caption("Embedded emissions and EU CBAM certificate cost for Indian steel and aluminium exporters. "
           "A planning tool: the official declaration must use your installation's monitored data and the EU's templates.")

with st.sidebar:
    st.header("Start from")
    start = st.selectbox("Profile", ["(blank)"] + list(ALL))
    st.caption(ILLUSTRATIVE_NOTE)
    st.header("Cost assumptions")
    price = st.number_input("EU ETS price (€/tCO2)", 0.0, 500.0, 80.0, 5.0)
    bench = st.number_input("EU CBAM benchmark for the product (tCO2/t, 0 = not applied)", 0.0, 10.0, 0.0, 0.05)
    origin = st.number_input("Carbon price paid in India (€/tCO2)", 0.0, 200.0, 0.0, 1.0)
    fx = st.number_input("EUR to INR", 50.0, 200.0, 100.0, 1.0)
    shipped = st.number_input("Tonnes exported to the EU per year", 0.0, 1e8, 10_000.0, 1000.0)

base = ALL[start]() if start != "(blank)" else Installation("My installation", "iron_steel", "Steel billets", 10_000.0)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Installation")
    name = st.text_input("Name", base.name)
    sector = st.selectbox("Sector", ["iron_steel", "aluminium"], index=0 if base.sector == "iron_steel" else 1)
    product = st.text_input("Product", base.product)
    out = st.number_input("Output in the reporting period (t)", 1.0, 1e9, float(base.output_tonnes), 1000.0)
    elec = st.number_input("Electricity used (MWh)", 0.0, 1e10, float(base.electricity_mwh), 1000.0)
    grid = st.number_input("Grid emission factor (tCO2/MWh)", 0.0, 2.0, float(base.grid_ef_t_per_mwh or INDIA_GRID_EF), 0.01)
    credit = st.number_input("Waste gas / exported heat deduction (tCO2)", 0.0, 1e9, float(base.waste_gas_credit_tco2 + base.exported_heat_tco2), 100.0)
with c2:
    st.subheader("Fuels (tonnes)")
    fuels = [FuelUse(f, st.number_input(f, 0.0, 1e9, float(next((x.tonnes for x in base.fuels if x.fuel == f), 0.0)), 100.0, key=f"{start}-f-{f}"))
             for f in FUELS]
    st.subheader("Process materials (tonnes)")
    proc = [ProcessInput(m, st.number_input(m, 0.0, 1e9, float(next((x.tonnes for x in base.process if x.material == m), 0.0)), 10.0, key=f"{start}-p-{m}"))
            for m in PROCESS]
    pfc = next((x for x in base.process if x.material == "pfc_co2e"), None)
    if sector == "aluminium":
        pfc_rate = st.number_input("PFC emissions (tCO2e per t aluminium)", 0.0, 5.0, float(pfc.ef_t_per_t if pfc else 0.0), 0.01)
        proc.append(ProcessInput("pfc_co2e", out, ef_t_per_t=pfc_rate))
    st.subheader("Precursor")
    pre = base.precursors[0] if base.precursors else None
    p_t = st.number_input("Precursor used (t), e.g. DRI or pig iron", 0.0, 1e9, float(pre.tonnes if pre else 0.0), 100.0)
    p_see = st.number_input("Precursor direct SEE (tCO2/t)", 0.0, 10.0, float(pre.see_direct if pre else 0.0), 0.05)

inst = Installation(name, sector, product, out, [f for f in fuels if f.tonnes], [p for p in proc if p.tonnes],
                    [Precursor("Precursor", p_t, p_see)] if p_t else [], elec, grid, waste_gas_credit_tco2=credit)
res = specific_embedded_emissions(inst)

st.divider()
m1, m2, m3 = st.columns(3)
m1.metric("Direct SEE", f"{res.see_direct:.2f} tCO2/t")
m2.metric("Indirect SEE (reported)", f"{res.see_indirect:.2f} tCO2/t")
m3.metric("Counted by CBAM", f"{res.see_counted:.2f} tCO2/t", help="Iron, steel and aluminium count direct emissions only.")

ci = CostInputs(shipped, res.see_counted, price, bench or None, origin, fx)
path = cost_path(ci)
st.subheader("Certificate cost by year")
st.dataframe([{"Year": r.year, "Certificates": round(r.certificates), "Net cost €": round(r.net_cost_eur),
               "€ per tonne": round(r.cost_per_tonne_eur, 1), "Net cost ₹ crore": round(r.net_cost_inr / 1e7, 2)} for r in path],
             hide_index=True, width="stretch")
st.line_chart({r.year: r.cost_per_tonne_eur for r in path}, x_label="Year", y_label="€ per tonne exported")
st.subheader("Sensitivity to EU carbon price (2034, no free allocation)")
st.dataframe([{"EU ETS €/t": p, "€ per tonne": round(v, 1)} for p, v in
              price_sensitivity(CostInputs(**{**ci.__dict__, "year": 2034}), [50, 65, 80, 100, 120])], hide_index=True)

with tempfile.NamedTemporaryFile(suffix=".xlsx") as tf:
    write_report(inst, ci, tf.name)
    st.download_button("Download working file (.xlsx)", open(tf.name, "rb").read(), file_name="cbam_ready.xlsx")
