import pytest
from openpyxl import load_workbook

from cbam_ready.cost import CostInputs, certificate_cost, cost_path
from cbam_ready.emissions import FuelUse, Installation, Precursor, ProcessInput, specific_embedded_emissions
from cbam_ready.factors import cbam_factor
from cbam_ready.profiles import ALL, coal_dri_eaf, primary_aluminium, scrap_eaf
from cbam_ready.report import write_report


def test_fuel_math_matches_ipcc():
    # 1,000 t natural gas: 1000 * 48 GJ/t = 48 TJ * 56.1 = 2692.8 tCO2
    assert FuelUse("natural_gas", 1000).tco2() == pytest.approx(2692.8)


def test_custom_fuel_requires_factors():
    with pytest.raises(ValueError):
        FuelUse("mystery", 1).tco2()
    assert FuelUse("mystery", 1000, ncv_gj_per_t=10, ef_t_per_tj=100).tco2() == pytest.approx(1000)


def test_see_includes_precursors_and_is_direct_only_for_steel():
    inst = Installation("t", "iron_steel", "billet", 100, process=[ProcessInput("limestone_caco3", 10)],
                        precursors=[Precursor("DRI", 110, see_direct=2.0, see_indirect=0.1)],
                        electricity_mwh=50, grid_ef_t_per_mwh=0.7)
    r = specific_embedded_emissions(inst)
    assert r.see_direct == pytest.approx((4.4 + 220) / 100)
    assert r.see_indirect == pytest.approx((35 + 11) / 100)
    assert not r.indirect_counted and r.see_counted == pytest.approx(r.see_direct)


def test_indirect_counted_for_other_sectors():
    inst = Installation("c", "cement", "clinker", 10, electricity_mwh=10, grid_ef_t_per_mwh=1.0)
    assert specific_embedded_emissions(inst).see_counted == pytest.approx(1.0)


def test_cbam_factor_schedule():
    assert cbam_factor(2025) == 1.0 and cbam_factor(2026) == 0.975 and cbam_factor(2030) == 0.515 and cbam_factor(2034) == 0.0


def test_cost_with_benchmark_rises_over_time():
    c = CostInputs(1000, see_counted=2.4, eu_ets_price_eur=80, benchmark_t_per_t=1.4, eur_inr=100)
    path = cost_path(c)
    costs = [r.net_cost_eur for r in path]
    assert costs == sorted(costs)
    assert path[-1].net_cost_eur == pytest.approx(1000 * 2.4 * 80)
    r26 = path[0]
    assert r26.certificates == pytest.approx(2400 - 1400 * 0.975)


def test_origin_price_deduction_and_de_minimis():
    c = CostInputs(100, 2.0, 80, origin_carbon_price_eur_per_t=10)
    r = certificate_cost(c)
    assert r.origin_deduction_eur == pytest.approx(200 * 10) and r.net_cost_eur == pytest.approx(200 * 70)
    assert certificate_cost(CostInputs(40, 2.0, 80, importer_annual_tonnes=40)).net_cost_eur == 0


def test_profiles_order_is_plausible():
    see = {k: specific_embedded_emissions(f()).see_counted for k, f in ALL.items()}
    assert see["Scrap EAF billets"] < see["BF-BOF hot-rolled coil"] < see["Coal DRI + EAF billets"]
    assert specific_embedded_emissions(primary_aluminium()).see_indirect > 5  # smelting is electricity heavy


def test_report_written(tmp_path):
    p = write_report(scrap_eaf(), CostInputs(1000, 0, 80, eur_inr=100), tmp_path / "r.xlsx")
    wb = load_workbook(p)
    assert {"Summary", "Source streams", "Cost path"} <= set(wb.sheetnames)
    assert wb["Cost path"].max_row == 2 + 9
