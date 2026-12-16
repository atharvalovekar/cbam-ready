"""Write an Excel workbook with the installation data, SEE and cost path.

The layout follows the data items the EU's communication template for
installations asks producers to share with importers (installation, product,
emissions, precursors, specific embedded emissions). It is a working file for
the exporter and importer, not the official template or the CBAM registry XML.
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from .cost import CostInputs, cost_path
from .emissions import Installation, specific_embedded_emissions


def write_report(inst: Installation, cost_in: CostInputs, path: str | Path) -> Path:
    res = specific_embedded_emissions(inst)
    wb = Workbook()
    ws = wb.active; ws.title = "Summary"
    bold = Font(bold=True)
    ws.append(["CBAM Ready working file"]); ws["A1"].font = Font(bold=True, size=14)
    ws.append(["Installation", inst.name]); ws.append(["Product", inst.product]); ws.append(["Sector", inst.sector])
    ws.append(["Output (t)", inst.output_tonnes])
    ws.append(["Indirect emissions counted by CBAM for this sector", "yes" if res.indirect_counted else "no (direct only)"])
    ws.append([])
    ws.append(["Result", "Value"]); ws[ws.max_row][0].font = bold
    for k, v in res.as_rows():
        ws.append([k, round(v, 4)])

    src = wb.create_sheet("Source streams")
    src.append(["Type", "Item", "Quantity (t)", "tCO2"]);
    for c in src[1]: c.font = bold
    for f in inst.fuels: src.append(["Fuel", f.fuel, f.tonnes, round(f.tco2(), 1)])
    for p in inst.process: src.append(["Process", p.material, p.tonnes, round(p.tco2(), 1)])
    for p in inst.precursors: src.append(["Precursor", p.name, p.tonnes, round(p.tonnes * p.see_direct, 1)])
    src.append(["Electricity (MWh)", f"grid factor {inst.grid_ef_t_per_mwh}", inst.electricity_mwh, round(inst.indirect_emissions(), 1)])
    if inst.waste_gas_credit_tco2: src.append(["Deduction", "waste gas exported", "", -inst.waste_gas_credit_tco2])
    if inst.exported_heat_tco2: src.append(["Deduction", "heat exported", "", -inst.exported_heat_tco2])

    cp = wb.create_sheet("Cost path")
    cp.append(["Assumptions", f"EU ETS €{cost_in.eu_ets_price_eur}/t", f"benchmark {cost_in.benchmark_t_per_t}",
               f"origin carbon price €{cost_in.origin_carbon_price_eur_per_t}/t", f"EUR/INR {cost_in.eur_inr}"])
    cp.append(["Year", "Embedded tCO2", "Free-allocation adjustment tCO2", "Certificates", "Net cost €", "€ per tonne", "Net cost ₹"])
    for c in cp[2]: c.font = bold
    base = CostInputs(**{**cost_in.__dict__, "see_counted": res.see_counted})
    for r in cost_path(base):
        cp.append([r.year, round(r.embedded_tco2), round(r.free_allocation_adjustment_tco2), round(r.certificates),
                   round(r.net_cost_eur), round(r.cost_per_tonne_eur, 2), None if r.net_cost_inr is None else round(r.net_cost_inr)])
    for sh in wb.worksheets:
        sh.column_dimensions["A"].width = 52
        for col in "BCDEFG": sh.column_dimensions[col].width = 22
    path = Path(path); wb.save(path)
    return path
