# Quality gates

The repository treats formatting, lint, both type checkers, tests, and strict documentation
builds as required gates.

```bash
uv sync --extra dev --extra docs
uv run ruff format --check .
uv run ruff check .
uv run mypy src
uv run ty check --error-on-warning
uv run pytest
uv run --extra docs mkdocs build --strict
uv build
```

Ruff enables its complete rule set. The configuration contains only explicit formatter
conflicts and narrow exceptions required by the specified `Line`/`Sphere` noun-style API,
the public `id=` keyword, pytest assertions, and printing in executable examples.
