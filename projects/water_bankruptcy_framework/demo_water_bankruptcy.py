"""Minimal water-bankruptcy allocation demonstration.

This transparent, dependency-light script is designed for portfolio review.
It is not a final research model. It illustrates how competing sectoral
water claims can be allocated under scarcity using simple governance rules.
"""

from dataclasses import dataclass
from typing import Dict, Iterable


@dataclass
class BasinCase:
    """A simplified basin-level scarcity case.

    Attributes
    ----------
    available_water_mcm:
        Total water available in million cubic metres.
    demands_mcm:
        Sectoral water claims in million cubic metres.
    """

    available_water_mcm: float
    demands_mcm: Dict[str, float]


def proportional_allocation(case: BasinCase) -> Dict[str, float]:
    """Allocate scarce water in proportion to each sector's demand."""
    total_demand = sum(case.demands_mcm.values())
    if total_demand <= case.available_water_mcm:
        return case.demands_mcm.copy()

    ratio = case.available_water_mcm / total_demand
    return {sector: demand * ratio for sector, demand in case.demands_mcm.items()}


def priority_allocation(case: BasinCase, priority_order: Iterable[str]) -> Dict[str, float]:
    """Allocate water sequentially according to a governance priority order."""
    remaining = case.available_water_mcm
    allocation = {sector: 0.0 for sector in case.demands_mcm}

    for sector in priority_order:
        if sector not in case.demands_mcm:
            raise ValueError(f"Unknown sector in priority order: {sector}")

        demand = case.demands_mcm[sector]
        allocation[sector] = min(demand, max(remaining, 0.0))
        remaining -= allocation[sector]

    return allocation


def unmet_demand(case: BasinCase, allocation: Dict[str, float]) -> Dict[str, float]:
    """Calculate sectoral unmet demand after allocation."""
    return {
        sector: case.demands_mcm[sector] - allocation.get(sector, 0.0)
        for sector in case.demands_mcm
    }


def allocation_stress_index(case: BasinCase, allocation: Dict[str, float]) -> float:
    """Return total unmet demand divided by total demand."""
    total_demand = sum(case.demands_mcm.values())
    total_unmet = sum(unmet_demand(case, allocation).values())
    return total_unmet / total_demand if total_demand else 0.0


if __name__ == "__main__":
    case = BasinCase(
        available_water_mcm=850,
        demands_mcm={
            "irrigation_food": 520,
            "hydropower_energy": 430,
            "domestic_basic": 120,
            "environmental_flow": 150,
        },
    )

    strategies = {
        "proportional": proportional_allocation(case),
        "food_first": priority_allocation(
            case,
            ["domestic_basic", "irrigation_food", "environmental_flow", "hydropower_energy"],
        ),
        "energy_first": priority_allocation(
            case,
            ["domestic_basic", "hydropower_energy", "environmental_flow", "irrigation_food"],
        ),
    }

    for name, allocation in strategies.items():
        print(f"\nStrategy: {name}")
        print("Allocation:", {k: round(v, 1) for k, v in allocation.items()})
        print("Unmet demand:", {k: round(v, 1) for k, v in unmet_demand(case, allocation).items()})
        print("Allocation stress index:", round(allocation_stress_index(case, allocation), 3))
