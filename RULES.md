# RULES.md — Python Project Guardrails (LLM + Human)

**Purpose:** Keep this codebase fast, safe, and consistent. Follow these rules when proposing changes, writing code, or suggesting refactors.

## 0) North Star

- **Don't break the current codebase.** Prefer additive changes and learning branches.
- **Bias to safety + performance:** bounded concurrency, dry-runs, and reversible deletes.
- **Make the tooling do the work.** If a rule can be automated, automate it.

---

## 1) Project Setup (with `uv`)

- Always work "installed" so imports/types match production:

```bash
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
```

- `pyproject.toml` uses **src layout**:

  ```
  src/
    ai_clean_cpu/
      __init__.py
      ...
  ```

- Never edit `sys.path` in runtime code. Use proper imports (`ai_clean_cpu.*`).

---

## 2) Toolchain (single source of truth)

- **Formatter:** Black (not Ruff-formatter).
- **Linter:** Ruff (lint + import sorting).
- **Types:** MyPy (strict by default; gradual for legacy/test code).
- **Hooks:** pre-commit runs Black, Ruff, MyPy locally.
- **Tests:** pytest (+ pytest-asyncio), coverage, Hypothesis (where useful).

> LLMs must **not** propose different formatters or conflicting lint rules.

---

## 3) Pre-commit (must run locally)

`.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.9
    hooks:
      - id: ruff
        args: [--fix]
  - repo: https://github.com/psf/black
    rev: 24.8.0
    hooks:
      - id: black
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.11.2
    hooks:
      - id: mypy
        additional_dependencies: [types-colorama]
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: check-merge-conflict
      - id: end-of-file-fixer
      - id: trailing-whitespace
```

**Rule:** No PR unless `pre-commit run -a` is clean.

---

## 4) Pyproject policy (authoritative)

- **Ruff** (opinionated but calm):

```toml
[tool.ruff]
target-version = "py312"
line-length = 88
select = ["E","W","F","I","B","C4","UP","ARG","SIM","TCH","PTH","ASYNC"]
ignore = ["E501","B008","SIM114"]  # SIM114 is a style preference; keep if noise
[tool.ruff.per-file-ignores]
"src/ai_clean_cpu/__init__.py" = ["F401"]
```

- **MyPy** (strict by default; gradual carveouts):

```toml
[tool.mypy]
python_version = "3.12"
mypy_path = "src"
explicit_package_bases = true
namespace_packages = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
disallow_untyped_decorators = true
no_implicit_optional = true
warn_return_any = true
warn_unused_ignores = true
warn_redundant_casts = true
warn_no_return = true
warn_unreachable = true
strict_equality = true
ignore_missing_imports = true  # turn off later per-library

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false

[[tool.mypy.overrides]]
module = "scripts.*"
disallow_untyped_defs = false

[[tool.mypy.overrides]]
module = "ai_clean_cpu.utils.*"
disallow_untyped_defs = false
```

- **Build**:

```toml
[tool.hatch.build.targets.wheel]
packages = ["src/ai_clean_cpu"]
```

**LLM rule:** If suggesting new deps, add to `[project.optional-dependencies].dev` when dev-only.

---

## 5) Imports & Resources

- Use absolute imports under `ai_clean_cpu.*`.
- **Never** rely on working directory for imports.
- **Package data** (e.g., `commands.json`) must be read via `importlib.resources`:

```python
import json, importlib.resources as ir
with ir.files("ai_clean_cpu.core.interface.chat_interface").joinpath("commands.json").open("r", encoding="utf-8") as f:
    cfg = json.load(f)
```

**LLM rule:** If you touch resource loading, switch to `importlib.resources` and ensure the file is included in the wheel (Hatch include or package MANIFEST).

---

## 6) CLI vs. Core (Presentation Boundary)

- **CLI** (Click/Rich) handles I/O, styling, exit codes.
- **Assistant/Analyzer** returns **data or plain strings**, not `print()`.
- If you need pretty output, build it in CLI using Rich.

**LLM rule:** Do not mix Rich/Colorama inside business logic. Keep UI code at the edges.

---

## 7) Async & Concurrency

- One **async boundary** per command (CLI). Inside, use async all the way.
- Prefer **`asyncio.TaskGroup`** (3.11+) for structured concurrency.
- Bound the work: **Semaphore** / `asyncio-throttle` for filesystem/network.
- On cancel: cancel children, `gather(..., return_exceptions=True)`, then close loop.
- No CPU-bound work on event loop; use `ProcessPoolExecutor` if needed.

**LLM rule:** Any new async code must show: concurrency cap, cancellation path, and cleanup.

---

## 8) Deletion Safety

- Provide `--dry-run` and `--trash` (use `send2trash`) before hard delete.
- Normalize + resolve paths; consider allow-listing roots (e.g., `$HOME`).
- Be explicit with symlink policy (skip by default or handle separately).
- Print a clear summary before destructive actions.

**LLM rule:** Never merge hard-delete-only flows. Must include a safe mode.

---

## 9) Validation & Types

- Validate at **boundaries** with **Pydantic** (inputs, config, env).
- In hot loops, use `dataclass(slots=True)` / `TypedDict` to avoid overhead.
- Every public function has full type hints; use `-> None` where appropriate.
- When MyPy asks, add local annotations for counters/dicts.

**LLM rule:** Do not propose Pydantic inside tight loops.

---

## 10) Logging & Observability

- Use `loguru`/`logging` with levels. Minimal logs in hot paths.
- No noisy DEBUG in production defaults.
- Add lightweight timing/profiling toggles (e.g., `--profile`) when helpful.

---

## 11) Testing

- `pytest -q`, `pytest-asyncio`, `pytest-cov` for coverage.
- Use `CliRunner` for CLI tests; avoid real deletes in tests.
- Use tmp dirs + monkeypatch for FS tests.
- Introduce Hypothesis for path/filters where edge cases explode.

**LLM rule:** Any new feature proposal includes at least one test outline.

---

## 12) JSON/Automation Mode

- Add `--json` to commands that produce reports.
- In JSON mode, return machine-readable structures; no ANSI/styling.

**LLM rule:** If proposing a new report, include JSON shape first, then TTY pretty printer.

---

## 13) Performance Guidelines

- Prefer streaming/generators over loading large lists.
- Avoid repeated `stat()` on same path; cache with a bounded `lru_cache(maxsize=...)`.
- Lazy import heavy deps inside command handlers (not at module top) to keep `--help` snappy.

---

## 14) Style & Nits

- Respect Black. If Ruff suggests a pure style nit (e.g., SIM114) and it hurts readability, add `# noqa: SIM114` on that line or keep it ignored globally.
- No giant god-modules. Split by concern (cli / services / adapters / domain / utils).

---

## 15) Makefile / Justfile (happy path)

Simple verbs for muscle memory:

```makefile
.PHONY: fmt lint type test check
fmt:  ; black .
lint: ; ruff check . --fix
type: ; mypy .
test: ; pytest -q
check: fmt lint type test
```

---

## 16) Allowed Tooling Add-Ons (optional but helpful)

- **send2trash** – safe delete to OS recycle bin.
- **pytest-cov** – coverage reporting.
- **pytest-asyncio** – async tests.
- **hypothesis** – property-based tests.
- **rich-argparse** – nicer help if you add argparse tools.
- **typer** – if we ever want modern CLI ergonomics (Click-compatible).
- **py-spy** or **scalene** – sampling profilers for runtime hotspots.
- **bandit** – security lint for obvious footguns.

> LLMs may suggest these but must include install lines and minimal usage notes.

---

## 17) Commit/PR Discipline

- Title says **what**; description says **why**.
- Include: impact on performance/safety, user-visible changes, test notes.
- No PR if hooks fail.
- Keep "learning branch" PRs additive.

---

## 18) Things an LLM **must not** do

- Change formatter choice (no switching away from Black).
- Add `sys.path` hacks or relative import tricks.
- Introduce unbounded concurrency.
- Add heavy validation inside tight loops.
- Print from inside business logic (unless specifically asked for now).
- Ship destructive operations without `--dry-run` or confirmation.

---

## 19) Quick Boot Checklist (LLM/Human)

1. `uv venv && source .venv/bin/activate`
2. `uv pip install -e ".[dev]"`
3. `pre-commit install`
4. `make check` → must be green
5. Run `cleanup --help` → instant and clean
6. Add tests for any new feature

---

If you want, I can also drop a `CONTRIBUTING-LLM.md` that's just this file plus a short "LLM prompt preamble" (so any agent you spin up automatically loads these rules before touching code).
