# Semantic and occurrence metadata

Metadata can describe solver boundaries, mesh intent, analysis regions, manufacturing
identity, inspection state, and project context. Definition metadata describes reusable
intent; occurrence metadata describes one particular manufactured or placed instance.

```python
"""Add solver, boundary, region, and occurrence metadata."""

from common_geometry import Assembly, Extrude, Line, Sheet
from common_geometry import units as u

bottom = Line(
    (0, 0),
    (40, 0),
    units=u.mm,
    id="panel.bottom",
    metadata={
        "solver:boundary": {"type": "fixed", "name": "support"},
        "mesh:target_size_mm": 1.0,
    },
)
right = Line(
    (40, 0),
    (40, 20),
    units=u.mm,
    id="panel.right",
    metadata={"solver:boundary": {"type": "pressure", "value_pa": 250000.0}},
)
top = Line(
    (40, 20),
    (0, 20),
    units=u.mm,
    id="panel.top",
    metadata={"solver:boundary": {"type": "symmetry"}},
)
left = Line(
    (0, 20),
    (0, 0),
    units=u.mm,
    id="panel.left",
    metadata={"solver:boundary": {"type": "wall", "roughness_mm": 0.01}},
)

profile = Sheet(
    boundary=[bottom, right, top, left],
    id="panel.profile",
    metadata={
        "region:name": "load-bearing panel",
        "material_id": "material:steel-s355",
        "source:uri": "urn:example:drawing:PANEL-010",
    },
)
panel = Extrude(
    profile,
    distance=3 * u.mm,
    id="panel",
    metadata={"analysis:region": "structural", "material_id": "material:steel-s355"},
)
test_article = panel.instance(
    id="panel.article-07",
    position=(0, 0, 0),
    metadata={
        "manufacturing:serial": "ARTICLE-07",
        "manufacturing:batch": "BATCH-2026-11",
        "inspection:status": "accepted",
    },
)
model = Assembly(
    id="test-model",
    children=[test_article],
    metadata={"project:code": "DEMO-42", "analysis:case": "proof-load"},
)

print(f"Fixed boundary: {bottom.metadata['solver:boundary']}")
print(f"Panel material: {panel.metadata['material_id']}")
print(f"Serial number:  {test_article.metadata['manufacturing:serial']}")
print(f"Analysis case:  {model.metadata['analysis:case']}")
```
