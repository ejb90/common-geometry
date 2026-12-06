"""Validation, copying, placement composition, and traversal contracts."""

from __future__ import annotations

from typing import cast

import pytest
from pydantic import ValidationError

from common_geometry import Assembly, Sphere
from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import Definition, Instance, OccurrencePath, Transform


@pytest.mark.parametrize("identifier", [""])
def test_empty_definition_id(identifier: str) -> None:
    """Reject an empty stable identifier at the record boundary."""
    with pytest.raises(ValidationError, match="identifier must not be empty"):
        Definition(id=identifier, operation="custom")


@pytest.mark.parametrize("tag", ["", "a/b"])
def test_invalid_instance_tag(tag: str) -> None:
    """Disallow empty tags and path separators in occurrence segments."""
    source = Sphere(radius=1, units=u.mm, id="source")
    with pytest.raises(ValidationError, match="location tags"):
        Instance(id="instance", tag=tag, definition=source, transform=Transform.identity())


@pytest.mark.parametrize("segments", [(), ("",), ("a/b",), ("root", "")])
def test_invalid_occurrence_paths(segments: tuple[str, ...]) -> None:
    """Validate root and nested path segments."""
    with pytest.raises(ValidationError, match="occurrence path"):
        OccurrencePath(segments=segments)


def test_path_child_preserves_parent() -> None:
    """Append a child without mutating the authoritative parent path."""
    parent = OccurrencePath(segments=("plant", "module"))
    child = parent.child("part")
    assert parent.location_tag == "plant/module"
    assert child.segments == ("plant", "module", "part")


@pytest.mark.parametrize("parent_dimension", [1, 2, 3])
@pytest.mark.parametrize("child_dimension", [1, 2, 3])
def test_transform_composition(parent_dimension: int, child_dimension: int) -> None:
    """Pad missing coordinates and add compatible translations in world space."""
    parent = Transform.translated((1 * u.cm,) * parent_dimension)
    child = Transform.translated((2 * u.mm,) * child_dimension)
    combined = parent.compose(child)
    expected = [
        (10 if i < parent_dimension else 0) + (2 if i < child_dimension else 0) for i in range(3)
    ]
    assert [value.to(u.mm).magnitude for value in combined.translation] == pytest.approx(expected)
    assert len(parent.translation) == parent_dimension
    assert len(child.translation) == child_dimension


def test_duplicate_occurrence_ids_with_distinct_tags() -> None:
    """Reject duplicate occurrence IDs even when local tags differ."""
    source = Sphere(radius=1, units=u.mm, id="sphere")
    with pytest.raises(InvalidGeometryError, match="duplicate occurrence IDs"):
        Assembly(
            id="root",
            children=[source.instance(id="same", tag="a"), source.instance(id="same", tag="b")],
        )


def test_normalized_id_collision() -> None:
    """Detect an explicit ID colliding with an implicit occurrence ID."""
    source = Sphere(radius=1, units=u.mm, id="sphere")
    with pytest.raises(InvalidGeometryError, match="duplicate occurrence IDs"):
        Assembly(id="root", children=[source, source.instance(id="root:sphere", tag="other")])


def test_depth_first_order_and_metadata_scope() -> None:
    """Traverse empty groups and leaves in order with local metadata overrides."""
    source = Sphere(radius=1, units=u.mm, id="sphere", metadata={"name": "source", "keep": True})
    inner = Assembly(
        id="inner", children=[source.instance(id="leaf", metadata={"name": "override"})]
    )
    root = Assembly(
        id="root",
        children=[Assembly(id="empty", children=[]), inner, source],
        metadata={"root-only": True},
    )
    contexts = root.occurrences()
    assert [item.path.location_tag for item in contexts] == [
        "root/empty",
        "root/inner",
        "root/inner/leaf",
        "root/sphere",
    ]
    assert contexts[2].effective_metadata == {"name": "override", "keep": True}
    assert "root-only" not in contexts[2].effective_metadata
    assert contexts[2].instance.definition is source


def test_definition_copies_parameters_and_freezes_fields() -> None:
    """Detach top-level mappings and reject record field reassignment."""
    parameters = {"count": 1}
    record = Definition(id="custom", operation="custom", parameters=parameters)
    parameters["count"] = 2
    assert record.parameters["count"] == 1
    with pytest.raises(TypeError):
        cast("dict[str, object]", record.parameters)["count"] = 3
    with pytest.raises(ValidationError, match="frozen"):
        record.id = "changed"
