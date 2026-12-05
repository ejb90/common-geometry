# Circle-derived material assembly

This example uses one circular profile as the shared source for two different solids inside a
hollow box housing:

- the circle is clipped to a semicircle and revolved into a sphere;
- the original circle is extruded and rotated into a horizontal cylinder; and
- an outer and inner box are subtracted to make the housing.

Steel, acetal, and copper are represented by separate unit-aware `MaterialDefinition`
records. The resulting geometry references those records through `material_id` metadata.
The payload is a reusable nested assembly with explicit `sphere-left` and `cylinder-right`
location tags.

![Transparent box housing containing the orange sphere and copper-coloured horizontal cylinder](../assets/screenshots/material-location-assembly.png)

*OCP CAD Viewer rendering of the evaluated assembly. The housing is transparent so both
tagged payload occurrences remain visible.*

```python
--8<-- "examples/material_location_assembly.py"
```

Run it from the repository root:

```bash
uv run examples/material_location_assembly.py
```

Its occurrence traversal produces paths such as:

```text
demo-system/housing
demo-system/payload-definition
demo-system/payload-definition/sphere-left
demo-system/payload-definition/cylinder-right
```

The example explicitly attaches material metadata to operation results because metadata is
not silently inherited through extrusion, revolution, rotation, or Boolean operations.
