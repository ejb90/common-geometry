"""Immutable, backend-neutral geometry records."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Any, cast

from pydantic import Field, field_validator

from common_geometry.exceptions import InvalidGeometryError
from common_geometry.metadata import JsonValue, validate_metadata
from common_geometry.model.base import FrozenModel
from common_geometry.parameters.units import Quantity, as_point, units


class IdentifiedModel(FrozenModel):
    """Base model for portable records with stable, non-empty identifiers."""

    id: str

    @field_validator("id")
    @classmethod
    def _validate_id(cls, value: str) -> str:
        if not value:
            message = "identifier must not be empty"
            raise ValueError(message)
        return value


class Transform(FrozenModel):
    """A parent-relative translation; rotations and scales are deliberately staged."""

    translation: tuple[Quantity, ...]

    @classmethod
    def identity(cls) -> Transform:
        """Create a three-dimensional identity placement.

        Returns:
            A transform with zero translation.
        """
        return cls.translated((0, 0, 0))

    @classmethod
    def translated(cls, position: tuple[object, ...]) -> Transform:
        """Create a translation-only transform.

        Args:
            position: One-, two-, or three-dimensional displacement.

        Returns:
            A transform containing resolved length quantities.
        """
        return cls(translation=as_point(position))

    def compose(self, child: Transform) -> Transform:
        """Compose a child translation with this parent translation.

        Args:
            child: Parent-relative child transform.

        Returns:
            The child transform expressed in the parent's coordinate frame.
        """
        dimension = 3
        parent_values = (*self.translation, *(0 * units.m for _ in range(dimension)))[:dimension]
        child_values = (*child.translation, *(0 * units.m for _ in range(dimension)))[:dimension]
        return Transform(
            translation=tuple(a + b for a, b in zip(parent_values, child_values, strict=True))
        )


class Definition(IdentifiedModel):
    """A versioned geometry or operation definition.

    Pydantic validates field types and rejects unknown fields at the record boundary. The
    parameter and metadata mappings are copied and exposed as read-only views.
    """

    operation: str
    parameters: Mapping[str, Any] = Field(default_factory=dict)
    inputs: tuple[Definition, ...] = ()
    metadata: Mapping[str, Any] = Field(default_factory=dict)
    schema_version: int = Field(default=1, ge=1)

    @field_validator("parameters")
    @classmethod
    def _freeze_parameters(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        return MappingProxyType(dict(value))

    @field_validator("metadata")
    @classmethod
    def _freeze_metadata(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        typed_value = cast("Mapping[str, JsonValue]", value)
        return MappingProxyType(validate_metadata(typed_value))

    def instance(
        self,
        *,
        id: str,
        tag: str | None = None,
        position: tuple[object, ...] = (0, 0, 0),
        metadata: Mapping[str, JsonValue] | None = None,
    ) -> Instance:
        """Create an independently identified occurrence of this definition.

        The returned occurrence references this definition; it does not copy its geometry.

        Args:
            id: Stable occurrence identifier.
            tag: Sibling-local location tag. Defaults to ``id``.
            position: Parent-relative translation.
            metadata: Occurrence-specific JSON-compatible metadata.

        Returns:
            A reusable occurrence with an independent identity and placement.

        Examples:
            >>> from common_geometry import Sphere, units as u
            >>> ball = Sphere(radius=1 * u.cm, id="ball")
            >>> moved = ball.instance(id="moved", position=(2 * u.cm, 0, 0))
            >>> moved.definition is ball
            True
        """
        return Instance(
            id=id,
            tag=tag or id,
            definition=self,
            transform=Transform.translated(position),
            metadata=metadata or {},
        )


class Instance(IdentifiedModel):
    """A stable occurrence of a reusable definition."""

    tag: str
    definition: Definition | AssemblyDefinition
    transform: Transform
    metadata: Mapping[str, Any] = Field(default_factory=dict)

    @field_validator("metadata")
    @classmethod
    def _freeze_metadata(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        typed_value = cast("Mapping[str, JsonValue]", value)
        return MappingProxyType(validate_metadata(typed_value))

    @field_validator("tag")
    @classmethod
    def _validate_tag(cls, value: str) -> str:
        if not value:
            message = "instance location tags must not be empty"
            raise ValueError(message)
        if "/" in value:
            message = "instance location tags must not contain '/'"
            raise ValueError(message)
        return value


class OccurrencePath(FrozenModel):
    """An authoritative tuple of local tags locating an occurrence below a root assembly."""

    segments: tuple[str, ...]

    @field_validator("segments")
    @classmethod
    def _validate_segments(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if not value:
            message = "occurrence paths require at least one segment"
            raise ValueError(message)
        if any(not segment or "/" in segment for segment in value):
            message = "occurrence path segments must be non-empty and must not contain '/'"
            raise ValueError(message)
        return value

    @property
    def location_tag(self) -> str:
        """Render the path as a human-readable hierarchical location tag."""
        return "/".join(self.segments)

    def child(self, tag: str) -> OccurrencePath:
        """Append a local child tag.

        Args:
            tag: Sibling-local child tag.

        Returns:
            A new path containing ``tag``.
        """
        return OccurrencePath(segments=(*self.segments, tag))


class AssemblyDefinition(IdentifiedModel):
    """An ordered, non-fusing group of definitions and occurrences."""

    children: tuple[Instance, ...]
    metadata: Mapping[str, Any] = Field(default_factory=dict)
    schema_version: int = Field(default=1, ge=1)

    @field_validator("metadata")
    @classmethod
    def _freeze_metadata(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        typed_value = cast("Mapping[str, JsonValue]", value)
        return MappingProxyType(validate_metadata(typed_value))

    @classmethod
    def from_children(
        cls,
        *,
        id: str,
        children: Sequence[Definition | Instance | AssemblyDefinition],
        metadata: Mapping[str, JsonValue] | None = None,
    ) -> AssemblyDefinition:
        """Create an assembly while preserving child order.

        Args:
            id: Stable assembly definition identifier.
            children: Definitions, occurrences, or nested assemblies.
            metadata: JSON-compatible assembly metadata.

        Returns:
            An immutable assembly definition containing normalized occurrences.

        Raises:
            InvalidGeometryError: If direct children are repeated or sibling tags collide.
        """
        direct_ids = [child.id for child in children if not isinstance(child, Instance)]
        duplicates = sorted(
            child_id for child_id, count in Counter(direct_ids).items() if count > 1
        )
        if duplicates:
            joined = ", ".join(repr(item) for item in duplicates)
            message = (
                f"assembly {id!r} repeats direct children {joined}; create explicit "
                "instances with unique tags"
            )
            raise InvalidGeometryError(message)

        normalized = tuple(
            child
            if isinstance(child, Instance)
            else Instance(
                id=f"{id}:{child.id}",
                tag=child.id,
                definition=child,
                transform=Transform.identity(),
            )
            for child in children
        )
        tags = [child.tag for child in normalized]
        duplicate_tags = sorted(tag for tag, count in Counter(tags).items() if count > 1)
        if duplicate_tags:
            joined = ", ".join(repr(item) for item in duplicate_tags)
            message = f"assembly {id!r} has duplicate sibling location tags: {joined}"
            raise InvalidGeometryError(message)
        occurrence_ids = [child.id for child in normalized]
        duplicate_ids = sorted(
            child_id for child_id, count in Counter(occurrence_ids).items() if count > 1
        )
        if duplicate_ids:
            joined = ", ".join(repr(item) for item in duplicate_ids)
            message = f"assembly {id!r} has duplicate occurrence IDs: {joined}"
            raise InvalidGeometryError(message)
        return cls(id=id, children=normalized, metadata=metadata or {})

    def instance(
        self,
        *,
        id: str,
        tag: str | None = None,
        position: tuple[object, ...] = (0, 0, 0),
        metadata: Mapping[str, JsonValue] | None = None,
    ) -> Instance:
        """Create an independently placed occurrence of this assembly.

        Args:
            id: Stable occurrence identifier.
            tag: Sibling-local location tag. Defaults to ``id``.
            position: Parent-relative translation.
            metadata: Occurrence-specific JSON-compatible metadata.

        Returns:
            An occurrence referencing the complete assembly definition.
        """
        return Instance(
            id=id,
            tag=tag or id,
            definition=self,
            transform=Transform.translated(position),
            metadata=metadata or {},
        )

    def occurrences(self) -> tuple[OccurrenceContext, ...]:
        """Traverse all nested instances with paths and world placements.

        Returns:
            Depth-first occurrence contexts rooted at this assembly's identifier.
        """
        root_path = OccurrencePath(segments=(self.id,))
        contexts: list[OccurrenceContext] = []
        for child in self.children:
            _walk_occurrence(
                child,
                parent_path=root_path,
                parent_transform=Transform.identity(),
                contexts=contexts,
            )
        return tuple(contexts)


class OccurrenceContext(FrozenModel):
    """A placed instance viewed in the context of one root assembly traversal."""

    path: OccurrencePath
    parent_path: OccurrencePath
    instance: Instance
    world_transform: Transform
    effective_metadata: Mapping[str, Any] = Field(default_factory=dict)

    @field_validator("effective_metadata")
    @classmethod
    def _freeze_effective_metadata(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        return MappingProxyType(dict(value))


def _walk_occurrence(
    instance: Instance,
    *,
    parent_path: OccurrencePath,
    parent_transform: Transform,
    contexts: list[OccurrenceContext],
) -> None:
    path = parent_path.child(instance.tag)
    world_transform = parent_transform.compose(instance.transform)
    effective_metadata = {**instance.definition.metadata, **instance.metadata}
    contexts.append(
        OccurrenceContext(
            path=path,
            parent_path=parent_path,
            instance=instance,
            world_transform=world_transform,
            effective_metadata=effective_metadata,
        )
    )
    if isinstance(instance.definition, AssemblyDefinition):
        for child in instance.definition.children:
            _walk_occurrence(
                child,
                parent_path=path,
                parent_transform=world_transform,
                contexts=contexts,
            )


Instance.model_rebuild()
AssemblyDefinition.model_rebuild()
OccurrenceContext.model_rebuild()
