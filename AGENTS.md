# Agent Guide

This repository is a data pipeline. Five Python scripts download NYC housing
violation data, join it to building coordinates, and write one JSON file.

## Repository Structure

- `scripts/`: The pipeline steps, numbered in the order they run.
- `output/`: Generated data. Do not edit or regenerate it by hand.
- `Makefile`: Setup, checks, and the pipeline itself.
- `pyproject.toml`: Dependencies and tool settings.

## Setup

- Use `uv` for everything. Run `make install` to set up the project.
- Run `make check` before you commit. It runs lint, a format check, and the
  `ty` type checker.
- Use `make lint`, `make format` and `make type-check` to run one at a time.
- The pre-commit hooks also run on commit. Install them with `make install`.

## Rules

- Keep each script runnable on its own with `uv run python scripts/<name>.py`.
- Do not change what the pipeline produces (columns, queries, file formats)
  unless the task asks for it.
- Never run the pipeline just to test a change. The downloads are large and the
  scripts overwrite files in `output/`.
- Write Google-style docstrings for every function, with Args, Returns and
  Examples.
- Use type hints in the short form (`list`, `X | None`).
- Prefer a per-line `# noqa: RULE  # reason` over a risky rewrite.
- Never read, print or commit `.env` files.
