# Complex polygonal part

This example constructs a more involved mechanical part from an irregular seven-sided
polygon:

1. Extrude the polygon into a plate.
2. Fuse a raised cylindrical boss into the plate.
3. Subtract two translated through-holes.
4. Rotate the complete result about the z-axis.
5. Assign titanium material, drawing, manufacturing, inspection, and revision metadata.
6. Place it in an assembly with the location tag `polygon-plate`.

![Isometric rendering of the irregular polygon plate with raised boss and two through-holes](../assets/screenshots/complex-polygon-part.png)

*OCP CAD Viewer rendering of the evaluated `fixture/polygon-plate` occurrence.*

```python
--8<-- "examples/complex_polygon_part.py"
```

Run it from the repository root:

```bash
uv run examples/complex_polygon_part.py
```

The evaluated topology is available under the complete occurrence path
`fixture/polygon-plate`.
