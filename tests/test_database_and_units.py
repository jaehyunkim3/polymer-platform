from concurrent.futures import ThreadPoolExecutor

import pytest

from polymer_platform.db.seed import seed_default_materials
from polymer_platform.db.sqlite_store import (
    init_database,
    insert_material,
    insert_seed_materials,
    list_materials,
)
from polymer_platform.utils.units import normalize_quantity


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setenv("POLYMER_PLATFORM_DB", str(tmp_path / "polymer.db"))


def test_repeated_and_concurrent_seeding_keeps_ids_and_custom_materials():
    init_database()
    custom_id = insert_material({"name": "PEG-400", "notes": "operator's record"})

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(seed_default_materials) for _ in range(3)]
        first, second, third = [future.result() for future in futures]

    assert first == second == third
    assert len(first) == 3
    materials = list_materials()
    assert len(materials) == 4
    custom = next(material for material in materials if material["id"] == custom_id)
    assert custom["notes"] == "operator's record"


def test_seed_rolls_back_on_partial_failure():
    row = {"name": "example", "source": "internal_seed"}
    with pytest.raises(KeyError):
        insert_seed_materials([row, {"source": "internal_seed"}])
    assert list_materials() == []


@pytest.mark.parametrize(("quantity", "source", "target", "expected"), [
    (2, "kg", "g", 2000),
    (750, "mg", "g", 0.75),
    (3000, "mmol", "mol", 3),
])
def test_convert_between_compatible_units(quantity, source, target, expected):
    assert normalize_quantity(quantity, source, target) == pytest.approx(expected)


@pytest.mark.parametrize(("source", "target"), [("mol", "g"), ("kg", "mmol"), ("lb", "kg")])
def test_reject_incompatible_or_unsupported_units(source, target):
    with pytest.raises(ValueError, match="Unsupported unit conversion"):
        normalize_quantity(1, source, target)
