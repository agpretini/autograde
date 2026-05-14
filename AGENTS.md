# AGENTS

## Project

This is a small Python project. Keep changes simple, readable, and focused on the requested behavior.

## Dependency Management

Use `uv` for all dependency management tasks.

Common commands:

```bash
uv sync
uv add <package>
uv add --dev <package>
```

Do not use `pip`, `poetry`, or `conda` to manage this project's dependencies.

## Testing

Use `pytest` for tests.

Run the test suite with:

```bash
uv run pytest
```

Add or update tests when changing behavior. Keep tests close to the behavior they verify. Focus on behavioral tests rather than implemetation.

## Development Guidelines

- Prefer standard library solutions unless a dependency is clearly useful.
- Keep modules small and easy to understand.
- Separate core logic from CLI or UI code.
- Avoid unrelated refactors.
- Do not commit generated files, virtual environments, caches, or local editor settings.
