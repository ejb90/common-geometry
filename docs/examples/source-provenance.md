# Source provenance

Source metadata can identify a drawing, revision, sheet, original CAD feature, requirements,
and inspection plan. IDs and URIs are portable; Python object references and native CAD
handles are not.

```python
"""Attach structured source and revision provenance to a geometry recipe."""

from common_geometry import Box, Cylinder, Difference, Translate
from common_geometry import units as u

source = {
    "uri": "urn:example:drawing:BRACKET-042",
    "revision": "C",
    "sheet": 2,
    "feature": "mounting bracket",
    "authoring_system": "ExampleCAD 7.2",
    "retrieved_at": "2026-12-04T10:30:00Z",
}

body = Box(
    length=60,
    width=30,
    height=8,
    units=u.mm,
    id="bracket.body",
    metadata={
        "source": source,
        "requirements": ["REQ-104", "REQ-219"],
        "lifecycle:status": "released",
    },
)
hole = Cylinder(radius=4, height=12, units=u.mm, id="bracket.hole")
positioned_hole = Translate(
    hole,
    (20, 0, 0),
    units=u.mm,
    id="bracket.hole.positioned",
    metadata={"source:feature_id": "HOLE-3"},
)
bracket = Difference(
    body,
    positioned_hole,
    id="bracket",
    metadata={
        "source": source,
        "source:operation": "subtract HOLE-3",
        "quality:inspection_plan": "IP-BRACKET-042-C",
    },
)

print(f"Drawing:       {bracket.metadata['source']['uri']}")
print(f"Revision:      {bracket.metadata['source']['revision']}")
print(f"Requirements:  {', '.join(body.metadata['requirements'])}")
print(f"Feature ID:    {positioned_hole.metadata['source:feature_id']}")
```
