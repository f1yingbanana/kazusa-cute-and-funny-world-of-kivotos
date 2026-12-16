"""Replaces every em dash in a world's pages with a plain spaced hyphen.

  word—word        -> word - word
  word — word      -> word - word
  "I—"             -> "I -"          (a closing quote or bracket stays tight)
  imbeciles—!      -> imbeciles -!   (so does punctuation)
  schemes—*Kihehe* -> schemes - *Kihehe*
  word—<newline>   -> word -
  <newline>—word   -> the dash moves to the end of the line above, so the line
                      doesn't turn into a list item

The owner (2026-12-02) found em dashes un-roleplay-like and too many to judge
one by one, so every one becomes " - ". Run after each rewrite batch:

  python3 -I dashes.py <world> [--dry]

Covers `shared/` and `workspaces/` Markdown, skipping `.agents/` (skills Kazusa
copies in). Prints the count; re-running changes nothing.
"""
import re
import sys
from pathlib import Path

CLOSERS = "\"”’)]"
DASH = re.compile(r"[ \t]*—+[ \t]*")


def replace_line(line: str) -> str:
    def one(m: re.Match) -> str:
        after = line[m.end():]
        # Before a closing quote or bracket: "I—" -> "I -".
        if after[:1] and after[0] in CLOSERS and (len(after) == 1 or not after[1].isalnum()):
            return " -"
        # Cut off before punctuation: "You imbeciles—!" -> "You imbeciles -!".
        if after[:1] and after[0] in "!?.,;:…":
            return " -"
        return " - "

    out = DASH.sub(one, line)
    return out.rstrip(" ") if line.rstrip().endswith("—") else out


def convert(text: str) -> tuple[str, int]:
    count = text.count("—")
    if not count:
        return text, 0
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        lead = re.match(r"^([ \t]*)—+[ \t]*", line)
        if lead and out and out[-1].strip():
            # A wrapped line must not start with "- ": move the dash up.
            out[-1] = out[-1].rstrip() + " -"
            line = lead.group(1) + line[lead.end():]
        out.append(replace_line(line))
    return "\n".join(out), count


def main() -> None:
    args = sys.argv[1:]
    dry = "--dry" in args
    total = files = 0
    for root in (Path(a) for a in args if not a.startswith("--")):
        for part in ("shared", "workspaces"):
            for path in sorted((root / part).rglob("*.md")):
                if ".agents" in path.parts:
                    continue
                text = path.read_text(encoding="utf-8")
                new, n = convert(text)
                if n:
                    files += 1
                    total += n
                    if not dry:
                        path.write_text(new, encoding="utf-8")
    print(f"{'would replace' if dry else 'replaced'} {total} em dashes in {files} files")


if __name__ == "__main__":
    main()
