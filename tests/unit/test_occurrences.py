"""Assembly normalization and hierarchical occurrence-path tests."""

import pytest

from common_geometry import Assembly, Box
from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import Instance

_SKID_A_PUMP_X_MM = 105
_SKID_B_PUMP_X_MM = 205


def test_unique_direct_child_is_normalized_to_identity_instance() -> None:
    """Give a unique direct definition an identity placement and local tag."""
    bracket = Box(length=1, width=2, height=3, units=u.mm, id="bracket")
    assembly = Assembly(id="machine", children=[bracket])

    child = assembly.children[0]
    assert isinstance(child, Instance)
    assert child.id == "machine:bracket"
    assert child.tag == "bracket"
    assert child.definition is bracket
    assert all(component.magnitude == 0 for component in child.transform.translation)


def test_repeated_direct_child_requires_explicit_instances() -> None:
    """Reject repeated direct definitions rather than inventing arbitrary suffixes."""
    bracket = Box(length=1, width=2, height=3, units=u.mm, id="bracket")

    with pytest.raises(InvalidGeometryError, match="create explicit instances"):
        Assembly(id="machine", children=[bracket, bracket])


def test_explicit_sibling_tags_must_be_unique() -> None:
    """Reject ambiguous sibling-local location tags."""
    bracket = Box(length=1, width=2, height=3, units=u.mm, id="bracket")
    left = bracket.instance(id="left-record", tag="bracket", position=(-1 * u.mm, 0, 0))
    right = bracket.instance(id="right-record", tag="bracket", position=(1 * u.mm, 0, 0))

    with pytest.raises(InvalidGeometryError, match="duplicate sibling location tags"):
        Assembly(id="machine", children=[left, right])


def test_nested_occurrence_paths_and_world_transforms() -> None:
    """Distinguish reused nested contents by their complete root-based paths."""
    pump = Box(
        length=1,
        width=1,
        height=1,
        units=u.mm,
        id="pump-definition",
        metadata={"material_id": "steel", "service": "water"},
    )
    pump_instance = pump.instance(
        id="pump-record",
        tag="pump-1",
        position=(5 * u.mm, 0, 0),
        metadata={"service": "coolant"},
    )
    skid = Assembly(id="skid-definition", children=[pump_instance])
    skid_a = skid.instance(id="skid-a-record", tag="skid-a", position=(100 * u.mm, 0, 0))
    skid_b = skid.instance(id="skid-b-record", tag="skid-b", position=(200 * u.mm, 0, 0))
    plant = Assembly(id="plant", children=[skid_a, skid_b])

    occurrences = {item.path.location_tag: item for item in plant.occurrences()}

    assert set(occurrences) == {
        "plant/skid-a",
        "plant/skid-a/pump-1",
        "plant/skid-b",
        "plant/skid-b/pump-1",
    }
    pump_a = occurrences["plant/skid-a/pump-1"]
    pump_b = occurrences["plant/skid-b/pump-1"]
    assert pump_a.parent_path.location_tag == "plant/skid-a"
    assert (
        pytest.approx(_SKID_A_PUMP_X_MM) == pump_a.world_transform.translation[0].to(u.mm).magnitude
    )
    assert (
        pytest.approx(_SKID_B_PUMP_X_MM) == pump_b.world_transform.translation[0].to(u.mm).magnitude
    )
    assert pump_a.effective_metadata["material_id"] == "steel"
    assert pump_a.effective_metadata["service"] == "coolant"
