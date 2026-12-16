"""Emission factors and regulatory parameters.

Fuel factors are IPCC 2006 Guidelines defaults (Vol. 2, Table 1.2 for NCV and
Table 1.4 for CO2 emission factors). Process factors are stoichiometric.
Every value can be overridden by the installation's own measured data, which
is what CBAM expects wherever it is available.
"""
from __future__ import annotations

# name: (net calorific value GJ/t, emission factor tCO2/TJ)
FUELS: dict[str, tuple[float, float]] = {
    "coking_coal": (28.2, 94.6),
    "other_bituminous_coal": (25.8, 94.6),
    "sub_bituminous_coal": (18.9, 96.1),
    "lignite": (11.9, 101.0),
    "coke_oven_coke": (28.2, 107.0),
    "natural_gas": (48.0, 56.1),
    "fuel_oil": (40.4, 77.4),
    "diesel": (43.0, 74.1),
    "lpg": (47.3, 63.1),
}

# process inputs: tCO2 per tonne of material (stoichiometric)
PROCESS: dict[str, float] = {
    "limestone_caco3": 0.440,
    "dolomite_camgco3_2": 0.477,
    "carbon_electrodes": 3.664,   # assumes ~100% carbon
    "carbon_anodes_net": 3.664,   # aluminium smelting (prebake), net anode consumption
}

# Share of free allocation still given in the EU (the "CBAM factor").
# The CBAM obligation is reduced by benchmark x CBAM factor.
CBAM_FACTOR: dict[int, float] = {
    2026: 0.975, 2027: 0.95, 2028: 0.90, 2029: 0.775, 2030: 0.515,
    2031: 0.39, 2032: 0.265, 2033: 0.14, 2034: 0.0,
}

# Under Annex II of Regulation (EU) 2023/956 only direct emissions are counted
# for these goods; cement and fertilisers also count indirect emissions.
DIRECT_ONLY_SECTORS = {"iron_steel", "aluminium", "hydrogen"}

DE_MINIMIS_TONNES = 50  # annual net mass per importer, after the 2025 simplification


def cbam_factor(year: int) -> float:
    if year < 2026:
        return 1.0
    return CBAM_FACTOR.get(year, 0.0)
