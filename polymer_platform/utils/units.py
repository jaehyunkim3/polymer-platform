from __future__ import annotations


_MASS_IN_GRAMS = {"mg": 0.001, "g": 1.0, "kg": 1000.0}
_AMOUNT_IN_MOLES = {"mmol": 0.001, "mol": 1.0}


def normalize_quantity(value: float, source_unit: str, target_unit: str) -> float:
    for factors in (_MASS_IN_GRAMS, _AMOUNT_IN_MOLES):
        if source_unit in factors and target_unit in factors:
            return value * factors[source_unit] / factors[target_unit]
    raise ValueError(f"Unsupported unit conversion: {source_unit} -> {target_unit}")
