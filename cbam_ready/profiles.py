"""Illustrative installation profiles.

These are ORDER-OF-MAGNITUDE examples built from typical input ratios so the
tool and study have something to run on. They are not data from any real
plant. A real CBAM report must use the installation's own monitored data.
"""
from __future__ import annotations

from .emissions import FuelUse, Installation, Precursor, ProcessInput

INDIA_GRID_EF = 0.72  # tCO2/MWh, approximate; use the latest CEA CO2 baseline database value

ILLUSTRATIVE_NOTE = "Illustrative profile from typical input ratios, not a real plant's data."


def bf_bof_hrc(t: float = 1_000_000) -> Installation:
    return Installation("Illustrative integrated BF-BOF mill", "iron_steel", "Hot-rolled coil", t,
        fuels=[FuelUse("coke_oven_coke", 0.45 * t), FuelUse("other_bituminous_coal", 0.15 * t), FuelUse("natural_gas", 0.02 * t)],
        process=[ProcessInput("limestone_caco3", 0.10 * t)],
        electricity_mwh=0.25 * t, grid_ef_t_per_mwh=INDIA_GRID_EF, waste_gas_credit_tco2=0.10 * t)


def coal_dri_eaf(t: float = 300_000) -> Installation:
    return Installation("Illustrative coal-DRI + EAF/induction mill", "iron_steel", "Steel billets", t,
        fuels=[FuelUse("natural_gas", 0.005 * t)],
        process=[ProcessInput("carbon_electrodes", 0.002 * t), ProcessInput("limestone_caco3", 0.03 * t)],
        precursors=[Precursor("Coal-based DRI (sponge iron)", 1.1 * t, see_direct=2.2)],
        electricity_mwh=0.6 * t, grid_ef_t_per_mwh=INDIA_GRID_EF)


def scrap_eaf(t: float = 300_000) -> Installation:
    return Installation("Illustrative scrap-based EAF mill", "iron_steel", "Steel billets", t,
        fuels=[FuelUse("natural_gas", 0.006 * t)],
        process=[ProcessInput("carbon_electrodes", 0.002 * t), ProcessInput("limestone_caco3", 0.03 * t)],
        electricity_mwh=0.45 * t, grid_ef_t_per_mwh=INDIA_GRID_EF)


def primary_aluminium(t: float = 300_000) -> Installation:
    return Installation("Illustrative prebake aluminium smelter", "aluminium", "Unwrought aluminium", t,
        fuels=[FuelUse("fuel_oil", 0.01 * t)],
        process=[ProcessInput("carbon_anodes_net", 0.42 * t),
                 ProcessInput("pfc_co2e", 1.0 * t, ef_t_per_t=0.2)],  # PFC emissions in tCO2e per t Al; use smelter's measured value
        electricity_mwh=14.0 * t, grid_ef_t_per_mwh=INDIA_GRID_EF)


ALL = {"BF-BOF hot-rolled coil": bf_bof_hrc, "Coal DRI + EAF billets": coal_dri_eaf,
       "Scrap EAF billets": scrap_eaf, "Primary aluminium": primary_aluminium}
