# Data validation

Portable definitions, instances, assemblies, transforms, and manifests are frozen Pydantic
models. Their shared configuration:

- rejects unknown fields;
- validates default values;
- validates nested records;
- prevents attribute reassignment; and
- permits explicitly declared scientific scalar types such as Pint quantities.

Pydantic handles structural validation. Explicit domain validators still enforce geometric
rules such as positive radii, compatible dimensions, distinct line endpoints, and supported
curve inputs.

```python
from pydantic import ValidationError

from common_geometry.model import Definition

try:
    Definition(id="edge", operation="line", schema_version=0)
except ValidationError as error:
    print(error)
```

This separation keeps schema failures precise without pretending that runtime type checks
can replace CAD topology validation.
