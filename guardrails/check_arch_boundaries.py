#!/usr/bin/env python3
"""
Guardrail 1: Zero-dependency Python AST Architecture Boundary & Granularity Gate.
Checks:
  [ARCH-001] Cross-module private/internal import (e.g. shipping -> pricing.internal.*)
  [ARCH-002] Disallowed module dependency direction / cycle (against arch_rules.json)
  [ARCH-003] Overweight function/method (> max_func_lines) or excessive cross-module fan-out (> max_module_imports)
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
from dataclasses import dataclass

DEFAULT_RULES = {
    "allowed_deps": {
        "pricing": [],
        "inventory": [],
        "shipping": ["pricing"],
        "billing": ["pricing", "inventory", "shipping"],
    },
    "max_func_lines": 60,
    "max_file_lines": 220,
    "max_cross_module_imports": 3,
}


@dataclass
class Violation:
    code: str
    file: str
    line: int
    message: str


def load_rules(repo_root: pathlib.Path) -> dict:
    rules_path = repo_root / "arch_rules.json"
    if rules_path.exists():
        return json.loads(rules_path.read_text(encoding="utf-8"))
    return DEFAULT_RULES


def resolve_module_name(rel_path: pathlib.Path) -> str | None:
    parts = rel_path.parts
    if len(parts) >= 2:
        return parts[0]
    return None


def extract_import_targets(tree: ast.AST) -> list[tuple[int, str]]:
    targets: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                targets.append((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            for alias in node.names:
                full = f"{mod}.{alias.name}" if mod else alias.name
                targets.append((node.lineno, full))
    return targets


def check_target_dir(target_dir: pathlib.Path, rules: dict) -> tuple[list[Violation], dict]:
    allowed_deps: dict[str, list[str]] = rules["allowed_deps"]
    known_modules = set(allowed_deps.keys())
    max_func_lines: int = rules["max_func_lines"]
    max_cross_imports: int = rules["max_cross_module_imports"]

    violations: list[Violation] = []
    stats = {"files_scanned": 0, "total_lines": 0, "arch001": 0, "arch002": 0, "arch003": 0}

    for py_file in sorted(target_dir.rglob("*.py")):
        if py_file.name == "__init__.py":
            continue
        rel = py_file.relative_to(target_dir)
        owner_mod = resolve_module_name(rel)
        if owner_mod not in known_modules:
            continue

        src = py_file.read_text(encoding="utf-8")
        lines = src.splitlines()
        stats["files_scanned"] += 1
        stats["total_lines"] += len(lines)
        tree = ast.parse(src, filename=str(rel))

        imported_foreign_modules: set[str] = set()
        for lineno, full_target in extract_import_targets(tree):
            # Normalize leading root package prefix if present (e.g. modules.pricing.internal -> pricing.internal)
            parts = full_target.split(".")
            if parts and parts[0] in ("modules", "modules_before_chaos"):
                parts = parts[1:]
            if not parts:
                continue
            target_mod = parts[0]
            if target_mod not in known_modules or target_mod == owner_mod:
                continue

            imported_foreign_modules.add(target_mod)
            # ARCH-001: Cross-module import touching internal/ or private symbols
            touches_internal = "internal" in parts or any(p.startswith("_") for p in parts[1:])
            if touches_internal:
                violations.append(
                    Violation(
                        "ARCH-001",
                        str(rel).replace("\\", "/"),
                        lineno,
                        f"Module '{owner_mod}' illegally imports private/internal '{'.'.join(parts)}' (use '{target_mod}.api' only)",
                    )
                )
                stats["arch001"] += 1

            # ARCH-002: Violates declared unidirectional dependency graph
            if target_mod not in allowed_deps.get(owner_mod, []):
                violations.append(
                    Violation(
                        "ARCH-002",
                        str(rel).replace("\\", "/"),
                        lineno,
                        f"Disallowed dependency '{owner_mod}' -> '{target_mod}' (allowed: {allowed_deps.get(owner_mod, [])})",
                    )
                )
                stats["arch002"] += 1

        # ARCH-003a: Excessive cross-module fan-out
        if len(imported_foreign_modules) > max_cross_imports:
            violations.append(
                Violation(
                    "ARCH-003",
                    str(rel).replace("\\", "/"),
                    1,
                    f"File imports {len(imported_foreign_modules)} foreign modules ({sorted(imported_foreign_modules)}), max={max_cross_imports}",
                )
            )
            stats["arch003"] += 1

        # ARCH-003b: Function / method granularity check (doesn't punish well-factored classes!)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                end = getattr(node, "end_lineno", node.lineno)
                span = end - node.lineno + 1
                if span > max_func_lines:
                    violations.append(
                        Violation(
                            "ARCH-003",
                            str(rel).replace("\\", "/"),
                            node.lineno,
                            f"Function '{node.name}' is {span} lines (limit <= {max_func_lines}); split responsibility instead of stuffing one method",
                        )
                    )
                    stats["arch003"] += 1

    return violations, stats


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    target_arg = sys.argv[1] if len(sys.argv) > 1 else "modules"
    target_dir = (repo_root / target_arg).resolve()
    if not target_dir.exists():
        print(f"[ERROR] Target directory not found: {target_dir}")
        return 2

    rules = load_rules(repo_root)
    violations, stats = check_target_dir(target_dir, rules)

    print(f"=== ARCH BOUNDARY GATE :: {target_arg} ===")
    print(f"Scanned {stats['files_scanned']} files ({stats['total_lines']} lines)")
    if violations:
        for v in violations:
            print(f"  [{v.code}] {v.file}:{v.line} -> {v.message}")
        print(
            f"\nBLOCKED: {len(violations)} violation(s) "
            f"(ARCH-001 private-cross={stats['arch001']}, "
            f"ARCH-002 bad-direction={stats['arch002']}, "
            f"ARCH-003 bloat/fanout={stats['arch003']})"
        )
        return 1

    print("PASSED: 0 architecture boundary violations (clean module isolation).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
