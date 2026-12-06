# Validation and capability errors

Invalid dimensions and malformed operations fail while authoring. Valid recipes using an
unsupported backend operation fail explicitly instead of being approximated.

```python
"""Handle authoring validation and unsupported backend capabilities."""

from common_geometry import Box, Difference
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.exceptions import InvalidGeometryError, UnsupportedCapabilityError
from common_geometry.model import Definition

try:
    Box(length=-1, width=2, height=3, units=u.mm, id="invalid")
except InvalidGeometryError as error:
    print(f"Authoring error: {error}")

valid_box = Box(length=1, width=2, height=3, units=u.mm, id="box")
try:
    Difference(valid_box, id="missing-tool")
except InvalidGeometryError as error:
    print(f"Operation error: {error}")

unsupported = Definition(id="future-fillet", operation="fillet")
try:
    Build123dBackend().evaluate(unsupported)
except UnsupportedCapabilityError as error:
    print(f"Capability error: {error}")
```
