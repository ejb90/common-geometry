"""Package-specific error taxonomy."""


class GeometryError(Exception):
    """Base class for geometry errors."""


class InvalidGeometryError(GeometryError, ValueError):
    """A recipe violates geometric or dimensional rules."""


class UnsupportedCapabilityError(GeometryError, NotImplementedError):
    """A selected adapter cannot evaluate an otherwise valid recipe."""


class BackendEvaluationError(GeometryError):
    """A backend kernel failed while evaluating a supported recipe."""


class IncompatibleUnitRegistryError(InvalidGeometryError):
    """Quantities originate from a registry that cannot be imported safely."""
