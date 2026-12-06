# Quality gates

The repository treats formatting, lint, both type checkers, tests, and strict documentation
builds as required gates.

Example pages embed their standalone programs in fenced code blocks. When changing an
example under `examples/`, update the matching code block under `docs/examples/` to keep
its contents identical (allowing only the indentation required by a tab).

Use content tabs for related variants of the same example, such as material definitions,
composition bases, compression conventions, or output formats. Give each tab a short label
that states the choice, and explain how its behavior differs. Keep common context outside
the tabs. Prefer complete runnable variants with their own imports and a command to run
them, so readers can copy a single tab independently.

MkDocs enables `pymdownx.tabbed` with the Material alternate style. Indent each tab's prose,
commands, and fenced code blocks by four spaces:

````markdown
=== "Variant A"

    Explain this variant.

    ```python
    # Complete runnable example.
    ```

=== "Variant B"

    Explain the alternative.
````

Run each changed standalone example and check that its embedded copy matches. For tabbed
pages, also inspect the built HTML to verify the expected tab labels and code panels. Keep
unrelated workflows on separate pages rather than placing them in one large tab group.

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
