"""Shared configuration for portable Pydantic models."""

from pydantic import BaseModel, ConfigDict


class FrozenModel(BaseModel):
    """Base class for strict, immutable declarative records.

    Models reject unknown fields, validate defaults, and permit explicitly declared native
    scalar types such as Pint quantities. Nested mutable containers are frozen separately by
    field validators where the public contract requires deep immutability.
    """

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        validate_default=True,
    )
