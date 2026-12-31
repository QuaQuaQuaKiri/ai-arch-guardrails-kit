#!/usr/bin/env python3
"""
Guardrail 2: Auto-generate compact REPO_MAP.md (module public API signatures & rules only).
Replaces stuffing entire multi-module source trees into LLM context.
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys


def estimate_tokens(text: str) -> int:
    # Conservative approximation: ~3.5 chars per token for mixed code/markdown
    return max(1, int(round(len(text) / 3.5)))


def format_arg(arg: ast.arg) -> str:
    if arg.annotation:
        return f"{arg.arg}: {ast.unparse(arg.annotation)}"
    return arg.arg


def extract_api_signatures(api_file: pathlib.Path) -> tuple[str, list[str]]:
    src = api_file.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(api_file))
    doc = (ast.get_docstring(tree) or "").splitlines()[0] if ast.get_docstring(tree) else "No summary."
    sigs: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            params = ", ".join(format_arg(a) for a in node.args.args)
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            sigs.append(f"def {node.name}({params}){ret}")
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            fields = []
            for item in node.body:
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    fields.append(f"{item.target.id}: {ast.unparse(item.annotation)}")
            sigs.append(f"class {node.name}({', '.join(fields)})" if fields else f"class {node.name}")
    return doc, sigs


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    target_arg = sys.argv[1] if len(sys.argv) > 1 else "modules"
    target_dir = (repo_root / target_arg).resolve()
    rules = json.loads((repo_root / "arch_rules.json").read_text(encoding="utf-8"))
    allowed_deps: dict[str, list[str]] = rules["allowed_deps"]

    raw_code_chars = 0
    raw_files = 0
    for py_file in sorted(target_dir.rglob("*.py")):
        raw_code_chars += len(py_file.read_text(encoding="utf-8"))
        raw_files += 1

    lines = [
        "# REPO_MAP.md (Auto-generated — DO NOT edit manually)",
        "",
        "> Feed ONLY this map + your target module directory to the AI.",
        "> Cross-module imports MUST go through `<module>/api.py`. Never import `internal/`.",
        "",
        "## Allowed Dependency Graph (Strict One-Way)",
    ]
    for mod, deps in allowed_deps.items():
        dep_str = ", ".join(f"`{d}.api`" for d in deps) if deps else "(leaf module — 0 business deps)"
        lines.append(f"- `{mod}` -> {dep_str}")

    lines.append("")
    lines.append("## Public Module Facades (`api.py`)")
    for mod in allowed_deps.keys():
        api_file = target_dir / mod / "api.py"
        if not api_file.exists():
            continue
        doc, sigs = extract_api_signatures(api_file)
        lines.append(f"\n### `{mod}` — {doc}")
        for s in sigs:
            lines.append(f"- `{s}`")

    map_text = "\n".join(lines) + "\n"
    out_file = repo_root / "REPO_MAP.md"
    out_file.write_text(map_text, encoding="utf-8")

    raw_tok = max(1, int(round(raw_code_chars / 3.5)))
    map_tok = estimate_tokens(map_text)
    reduction = (1.0 - map_tok / raw_tok) * 100.0
    print(f"[OK] Generated {out_file.name}")
    print(f"Full source ({raw_files} files): ~{raw_tok:,} tokens ({raw_code_chars:,} chars)")
    print(f"REPO_MAP.md (public contracts): ~{map_tok:,} tokens ({len(map_text):,} chars)")
    print(f"Context overhead reduction: -{reduction:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
