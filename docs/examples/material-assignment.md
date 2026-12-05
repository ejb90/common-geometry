# Material assignment

Physical material properties carry units and provenance in a `MaterialDefinition`. Geometry
references that record by stable `material_id`, keeping the recipe JSON-compatible and
avoiding duplicated property values.

```python
--8<-- "examples/material_assignment.py"
```

!!! important

    Do not put Pint quantities directly in `metadata`. Store them in a material record and
    place only the material ID in geometry metadata.
