"""Rewrites dated note and history lines to the journal notation.

  - 2026-10-24 · seen it · sure — text   ->  - 2026-10-24 (seen it, sure): text
  - 2026-10-24 · news — text             ->  - 2026-10-24 (news): text
  - 2026-10-24 — text                    ->  - 2026-10-24: text

Only a line's leading notation changes: the text after it, and every other
line, stay as they are. `--inline` also matches inside code strings, where
lines are joined by a literal `\\n`. Prints a count per file and in total, and
lists dated lines left in the old shape that it could not read.
"""
import re
import sys
from pathlib import Path

DATE = r"\d{4}-\d{2}-\d{2}"
CERT = r"sure|think so|suspect|doubt it"


def patterns(inline: bool):
    start = r"(?:(?<=\\n)|^)" if inline else r"^"
    flags = re.M
    return [
        (re.compile(start + rf"- ({DATE}) · ([^·\n]+?) · ({CERT}) — ", flags), r"- \1 (\2, \3): "),
        (re.compile(start + rf"- ({DATE}) · news — ", flags), r"- \1 (news): "),
        (re.compile(start + rf"- ({DATE}) — ", flags), r"- \1: "),
    ]


def convert(text: str, inline: bool) -> tuple[str, int]:
    total = 0
    for pattern, replacement in patterns(inline):
        text, n = pattern.subn(replacement, text)
        total += n
    return text, total


def main() -> None:
    args = sys.argv[1:]
    inline = "--inline" in args
    dry = "--dry" in args
    roots = [Path(a) for a in args if not a.startswith("--")]
    leftover = re.compile(rf"^- {DATE} [·—]", re.M)
    total = files = 0
    left: list[str] = []
    for root in roots:
        paths = [root] if root.is_file() else sorted(p for p in root.rglob("*.md"))
        for path in paths:
            if any(part.startswith(".") and part not in (".", "..") for part in path.parts[-4:-1]) and ".agents" not in str(path):
                pass
            text = path.read_text(encoding="utf-8")
            new, n = convert(text, inline)
            for m in leftover.finditer(new):
                line = new[m.start(): new.find("\n", m.start())]
                left.append(f"{path}: {line[:120]}")
            if n:
                files += 1
                total += n
                if not dry:
                    path.write_text(new, encoding="utf-8")
                if inline or len(roots) == 1 and root.is_file():
                    print(f"{n:6} {path}")
    print(f"{'would change' if dry else 'changed'} {total} lines in {files} files")
    for line in left[:40]:
        print("LEFT", line)
    if len(left) > 40:
        print(f"LEFT ... {len(left) - 40} more")


if __name__ == "__main__":
    main()
