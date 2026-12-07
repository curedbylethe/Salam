"""Compile Zed queries and check captures against a generated Salam grammar."""
import os
from pathlib import Path
import re
import subprocess
import sys

EXTENSION = Path(__file__).resolve().parents[1]
LANGUAGE = EXTENSION / "languages" / "salam"
FIXTURE = Path(__file__).with_name("v075.salam").resolve()
CAPTURE = re.compile(
    r"^\s*pattern:\s+\d+, capture:\s+\d+ - ([\w.]+), "
    r"start: \((\d+), (\d+)\), end: \((\d+), (\d+)\)",
    re.MULTILINE,
)
EXPECTED = {
    "highlights": [
        ("comment", 1, "// v0.7.5: tuple and struct destructuring, and bilingual builtin types."),
        ("type", 2, "Distance"),
        ("type.builtin", 2, "i128"),
        ("function", 3, "afterAlias"),
        ("type.builtin", 3, "u128"),
        ("string", 6, '"distance"'),
        ("function", 15, "نمونه"),
        ("type.builtin", 15, "صحیح۱۲۸"),
        ("type.builtin", 15, "طبیعی۱۲۸"),
        ("string", 16, '"سلام"'),
        ("type", 19, "Badge"),
        ("tag", 20, "paragraph"),
        ("keyword", 25, "page"),
        ("attribute", 27, "color"),
        ("constant", 27, "#3366aa"),
    ],
    "outline": [
        ("name", 2, "Distance"),
        ("name", 3, "afterAlias"),
        ("name", 9, "Weight"),
        ("name", 10, "value"),
        ("name", 15, "نمونه"),
        ("name", 19, "Badge"),
    ],
    "brackets": [
        ("open", 3, "("),
        ("close", 3, ")"),
        ("open", 5, "{"),
        ("close", 5, "}"),
    ],
}


def main():
    grammar = Path(sys.argv[1] if len(sys.argv) > 1 else EXTENSION.parent / "tree-sitter-salam")
    tree_sitter = os.environ.get("TREE_SITTER", "tree-sitter")

    def run(*args):
        return subprocess.check_output([tree_sitter, *args], cwd=grammar, text=True)

    run("parse", "--quiet", str(FIXTURE), str(FIXTURE.with_name("sample.salam")))
    lines = FIXTURE.read_bytes().splitlines()
    for query in sorted(LANGUAGE.glob("*.scm")):
        result = run("query", "--captures", str(query), str(FIXTURE))
        captures = {
            (name, int(row), int(col), int(end_row), int(end_col))
            for name, row, col, end_row, end_col in CAPTURE.findall(result)
        }
        for name, line_number, value in EXPECTED[query.stem]:
            row = line_number - 1
            needle = value.encode()
            col = lines[row].index(needle)
            expected = (name, row, col, row, col + len(needle))
            if expected not in captures:
                raise SystemExit(f"{query.name}:{line_number}: missing @{name} for {value!r}")
        if query.stem == "outline":
            for item in [("item", 1, 0, 1, 20), ("item", 2, 0, 6, 3), ("item", 8, 0, 12, 3)]:
                if item not in captures:
                    raise SystemExit(f"{query.name}: wrong declaration range, expected {item}")
        print(f"{query.name}: checked {len(captures)} captures")


if __name__ == "__main__":
    main()
