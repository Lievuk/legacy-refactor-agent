"""Repo scanner — walks the tree and identifies candidate files."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Candidate:
    path: Path
    pattern: str
    line: int
    snippet: str


def scan_python(root: Path) -> list[Candidate]:
    out: list[Candidate] = []
    for p in root.rglob("*.py"):
        if any(part.startswith(".") or part == "__pycache__" for part in p.parts):
            continue
        try:
            tree = ast.parse(p.read_text())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and not node.returns and not _has_arg_types(node):
                snippet = ast.unparse(node).splitlines()[0]
                out.append(Candidate(p, "untyped_signature", node.lineno, snippet))
    return out


def _has_arg_types(node: ast.FunctionDef) -> bool:
    return any(arg.annotation is not None for arg in node.args.args)
