# Hierarchical locations

Every assembly child is represented as an `Instance`. An instance has two distinct names:

- `id` is the stable record identity;
- `tag` is its human-readable, sibling-local location designation.

The same assembly definition can be reused below different parents. A complete location is
therefore derived while traversing from a root assembly rather than stored on the reusable
definition.

```python
from common_geometry import Assembly, Box, units as u

pump = Box(length=10, width=10, height=10, units=u.mm, id="pump-definition")
pump_1 = pump.instance(id="pump-record", tag="pump-1", position=(5 * u.mm, 0, 0))
skid = Assembly(id="skid-definition", children=[pump_1])

skid_a = skid.instance(id="skid-a-record", tag="skid-a")
skid_b = skid.instance(id="skid-b-record", tag="skid-b", position=(100 * u.mm, 0, 0))
plant = Assembly(id="plant", children=[skid_a, skid_b])

for occurrence in plant.occurrences():
    print(occurrence.path.location_tag)
```

The traversal produces:

```text
plant/skid-a
plant/skid-a/pump-1
plant/skid-b
plant/skid-b/pump-1
```

Each `OccurrenceContext` also contains:

- the immediate `parent_path`;
- the referenced `instance`;
- the composed `world_transform`; and
- `effective_metadata`, with occurrence metadata overriding definition metadata.

## Direct-child normalization

A unique direct definition is convenient shorthand:

```python
assembly = Assembly(id="machine", children=[pump])
```

It is normalized to an identity-placement instance with tag `pump-definition` and a
deterministic record ID derived from its parent and definition:

```text
Instance(id="machine:pump-definition", tag="pump-definition", ...)
```

Repeated direct definitions are ambiguous and fail immediately:

```python
Assembly(id="machine", children=[pump, pump])  # raises InvalidGeometryError
```

Give repeated occurrences explicit engineering tags instead:

```python
left = pump.instance(id="left-record", tag="left-pump")
right = pump.instance(id="right-record", tag="right-pump")
machine = Assembly(id="machine", children=[left, right])
```

Sibling tags and occurrence IDs must be unique. `/` is reserved as the rendered path
separator and cannot appear inside a local tag.

## Location fields in exported manifests

The [built-object manifest](../examples/object-manifest.md) exports each part's local tag
and its complete hierarchy explicitly. For the pump in the first skid, JSON contains:

```json
{
  "tag": "pump-1",
  "tag_hierarchy": ["plant", "skid-a", "pump-1"],
  "path": "plant/skid-a/pump-1",
  "parent_path": "plant/skid-a",
  "depth": 2
}
```

`tag_hierarchy` begins with the root assembly ID and includes the object's own tag last.
The second skid's pump has the same local `tag` and a different hierarchy:
`["plant", "skid-b", "pump-1"]`. CSV JSON-encodes this list in a cell, and DataFrames retain
it as a list.
