# Pytest suite

Install the development dependencies and run the full suite:

```bash
uv sync --extra dev
uv run pytest
```

Run with branch coverage (also used by CI):

```bash
uv run pytest --cov=common_geometry --cov-report=term-missing
```

Coverage runs enforce a 95% combined statement and branch threshold. Plain pytest runs
remain available for focused debugging. Generate a browsable report with
`--cov-report=html`, or machine-readable reports with `--cov-report=xml` and
`--junitxml=junit.xml`.

## Test organization

- `unit/`: authoring and validation contracts, unit conversions, immutable records,
  occurrence traversal, material composition and chemistry, CLI behavior, and reports
  built from independent backend measurements.
- `integration/`: real build123d/OpenCASCADE evaluation, with analytical areas and volumes,
  bounding boxes, transforms, Boolean operations, sheets, topology correspondence,
  and physical inventory exports. These tests carry the `cad` marker.

Run either selection with pytest:

```bash
uv run pytest tests/unit
uv run pytest -m cad
```

Parameterize independent units, dimensions, invalid fields, and operation variants so
failures identify the specific contract that broke. Compare native geometry against
analytical expectations using `pytest.approx`; avoid depending on native entity ordering
or exact floating-point coordinates. Keep backend-specific tests marked `cad`.

Use `tmp_path` for output files and `monkeypatch` for optional dependency and native error
paths. Optional dependency failures should be tested explicitly rather than relying on
which packages happen to be installed. Do not fetch chemistry data or material libraries
from the network during tests.
