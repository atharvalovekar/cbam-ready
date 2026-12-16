"""Calculation-based method for attributed emissions and specific embedded emissions (SEE).

SEE of a good = (attributed direct emissions of the production process
                 + embedded emissions of precursors used) / tonnes of good produced
Indirect emissions (electricity x grid factor) are calculated and reported,
and counted only for sectors outside DIRECT_ONLY_SECTORS.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .factors import DIRECT_ONLY_SECTORS, FUELS, PROCESS


@dataclass
class FuelUse:
    fuel: str
    tonnes: float
    ncv_gj_per_t: float | None = None      # measured value overrides IPCC default
    ef_t_per_tj: float | None = None
    oxidation: float = 1.0

    def tco2(self) -> float:
        if self.fuel not in FUELS and (self.ncv_gj_per_t is None or self.ef_t_per_tj is None):
            raise ValueError(f"Unknown fuel '{self.fuel}': give ncv_gj_per_t and ef_t_per_tj")
        ncv, ef = FUELS.get(self.fuel, (None, None))
        ncv = self.ncv_gj_per_t or ncv
        ef = self.ef_t_per_tj or ef
        return self.tonnes * ncv / 1000.0 * ef * self.oxidation


@dataclass
class ProcessInput:
    material: str
    tonnes: float
    ef_t_per_t: float | None = None

    def tco2(self) -> float:
        ef = self.ef_t_per_t if self.ef_t_per_t is not None else PROCESS.get(self.material)
        if ef is None:
            raise ValueError(f"Unknown process material '{self.material}': give ef_t_per_t")
        return self.tonnes * ef


@dataclass
class Precursor:
    name: str
    tonnes: float
    see_direct: float                 # tCO2 per tonne of precursor (supplier's actual value or EU default)
    see_indirect: float = 0.0


@dataclass
class Installation:
    name: str
    sector: str                       # "iron_steel" or "aluminium"
    product: str
    output_tonnes: float
    fuels: list[FuelUse] = field(default_factory=list)
    process: list[ProcessInput] = field(default_factory=list)
    precursors: list[Precursor] = field(default_factory=list)
    electricity_mwh: float = 0.0
    grid_ef_t_per_mwh: float = 0.0    # e.g. India's grid factor from CEA's CO2 baseline database
    exported_heat_tco2: float = 0.0   # emissions attributed to heat sent to other processes (subtracted)
    waste_gas_credit_tco2: float = 0.0

    def direct_emissions(self) -> float:
        d = sum(f.tco2() for f in self.fuels) + sum(p.tco2() for p in self.process)
        return max(0.0, d - self.exported_heat_tco2 - self.waste_gas_credit_tco2)

    def indirect_emissions(self) -> float:
        return self.electricity_mwh * self.grid_ef_t_per_mwh


@dataclass
class SEEResult:
    product: str
    output_tonnes: float
    direct_process_t: float
    precursor_direct_t: float
    indirect_process_t: float
    precursor_indirect_t: float
    see_direct: float
    see_indirect: float
    see_counted: float               # what CBAM counts for this sector
    indirect_counted: bool

    def as_rows(self) -> list[tuple[str, float]]:
        return [
            ("Direct emissions of the process (tCO2)", self.direct_process_t),
            ("Direct embedded emissions of precursors (tCO2)", self.precursor_direct_t),
            ("Indirect emissions of the process (tCO2)", self.indirect_process_t),
            ("Indirect embedded emissions of precursors (tCO2)", self.precursor_indirect_t),
            ("Specific direct embedded emissions (tCO2/t)", self.see_direct),
            ("Specific indirect embedded emissions (tCO2/t)", self.see_indirect),
            ("Specific embedded emissions counted by CBAM (tCO2/t)", self.see_counted),
        ]


def specific_embedded_emissions(inst: Installation) -> SEEResult:
    if inst.output_tonnes <= 0:
        raise ValueError("output_tonnes must be positive")
    dp = inst.direct_emissions()
    pd = sum(p.tonnes * p.see_direct for p in inst.precursors)
    ip = inst.indirect_emissions()
    pi = sum(p.tonnes * p.see_indirect for p in inst.precursors)
    see_d = (dp + pd) / inst.output_tonnes
    see_i = (ip + pi) / inst.output_tonnes
    indirect_counted = inst.sector not in DIRECT_ONLY_SECTORS
    return SEEResult(inst.product, inst.output_tonnes, dp, pd, ip, pi, see_d, see_i,
                     see_d + (see_i if indirect_counted else 0.0), indirect_counted)
