"""EU CBAM certificate cost for a shipment, by year, with sensitivity to carbon price."""
from __future__ import annotations

from dataclasses import dataclass

from .factors import DE_MINIMIS_TONNES, cbam_factor


@dataclass
class CostInputs:
    tonnes_exported: float
    see_counted: float                 # tCO2 per tonne, from emissions.py
    eu_ets_price_eur: float            # average EU ETS price for the period (assumption, user input)
    benchmark_t_per_t: float | None = None   # EU CBAM benchmark for the product, if known
    origin_carbon_price_eur_per_t: float = 0.0  # carbon price effectively paid in India, per tCO2
    eur_inr: float | None = None
    year: int = 2026
    importer_annual_tonnes: float | None = None


@dataclass
class CostResult:
    year: int
    embedded_tco2: float
    free_allocation_adjustment_tco2: float
    certificates: float
    gross_cost_eur: float
    origin_deduction_eur: float
    net_cost_eur: float
    cost_per_tonne_eur: float
    net_cost_inr: float | None
    exempt_de_minimis: bool


def certificate_cost(c: CostInputs) -> CostResult:
    exempt = c.importer_annual_tonnes is not None and c.importer_annual_tonnes <= DE_MINIMIS_TONNES
    embedded = c.tonnes_exported * c.see_counted
    adj = 0.0
    if c.benchmark_t_per_t is not None:
        adj = min(embedded, c.tonnes_exported * c.benchmark_t_per_t * cbam_factor(c.year))
    certs = 0.0 if exempt else max(0.0, embedded - adj)
    gross = certs * c.eu_ets_price_eur
    deduction = min(gross, certs * c.origin_carbon_price_eur_per_t)
    net = gross - deduction
    per_t = net / c.tonnes_exported if c.tonnes_exported else 0.0
    return CostResult(c.year, embedded, adj, certs, gross, deduction, net, per_t,
                      None if c.eur_inr is None else net * c.eur_inr, exempt)


def cost_path(c: CostInputs, years: range = range(2026, 2035)) -> list[CostResult]:
    out = []
    for y in years:
        c2 = CostInputs(**{**c.__dict__, "year": y})
        out.append(certificate_cost(c2))
    return out


def price_sensitivity(c: CostInputs, prices: list[float]) -> list[tuple[float, float]]:
    return [(p, certificate_cost(CostInputs(**{**c.__dict__, "eu_ets_price_eur": p})).cost_per_tonne_eur) for p in prices]
