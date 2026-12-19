"""Check that every module imports only the layers it may import.

Run it from the repository root:

    python tools/check_layers.py

It prints one line per violation and exits with status 1 when there is any.
The layering it enforces is described in docs/architecture.md.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

PACKAGE = "freight"

# Layer -> the layers its modules may import.
ALLOWED: dict[str, frozenset[str]] = {
    "domain": frozenset({"domain"}),
    "application": frozenset({"domain", "application"}),
    "adapters": frozenset({"domain", "application", "adapters", "wiring"}),
    "wiring": frozenset({"domain", "application", "adapters", "wiring"}),
}


def layer_of(module: str) -> str | None:
    """The layer a dotted module name belongs to, or None outside the package."""
    parts = module.split(".")
    if parts[0] != PACKAGE or len(parts) < 2:
        return None
    return parts[1] if parts[1] in ALLOWED else None


def module_name(path: Path, root: Path) -> str:
    relative = path.relative_to(root).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def imported_modules(tree: ast.Module) -> list[tuple[int, str]]:
    """The modules a file imports, with the line of each import."""
    found = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.append((node.lineno, node.module))
    return found


def violations(root: Path) -> list[str]:
    problems = []
    for path in sorted((root / PACKAGE).rglob("*.py")):
        name = module_name(path, root)
        layer = layer_of(name)
        if layer is None:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for line, imported in imported_modules(tree):
            target = layer_of(imported)
            if target is not None and target not in ALLOWED[layer]:
                problems.append(
                    f"{path.relative_to(root).as_posix()}:{line}: "
                    f"{layer} must not import {target} ({imported})"
                )
    return problems


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    root = Path(arguments[0]) if arguments else Path(__file__).resolve().parent.parent
    problems = violations(root)
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} layering violation(s)")
        return 1
    print("layering ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
