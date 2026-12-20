import argparse
from pathlib import Path
import re
import sys


def visible(lines):
    fence = None
    for line in lines:
        opening = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if opening and opening[1][0] == fence[0] and len(opening[1]) >= len(fence) and not opening[2].strip():
                fence = None
            yield ''
        elif opening:
            fence = opening[1]
            yield ''
        else:
            yield line


def cells(line):
    if not line.strip().startswith("|"):
        return []
    return re.split(r"(?<!\\)\|", line.strip())[1:-1 if line.strip().endswith("|") else None]


def count(markdown, heading, column, prefix, claim):
    lines = list(visible(markdown.splitlines()))
    headings = [(i, m[1], m[2]) for i,line in enumerate(lines)
                if (m := re.fullmatch(r" {0,3}(#{1,6})[ \t]+(.+?)\s*", line))]
    selected = [(i, depth) for i, depth, title in headings if title == heading]
    if len(selected) != 1:
        raise ValueError("expected exactly one matching heading")
    start, depth = selected[0]
    end = next((i for i, level, _ in headings if i > start and len(level) <= len(depth)), len(lines))
    tables = []
    for i in range(start + 1, end - 1):
        header, delimiter = cells(lines[i]), cells(lines[i+1])
        names = [part.strip() for part in header]
        if column in names and len(delimiter) == len(header) and all(re.fullmatch(r":?-{3,}:?", part.strip()) for part in delimiter):
            if names.count(column) != 1:
                raise ValueError("selected table column is ambiguous")
            tables.append((i+2, names.index(column), len(names)))
    if len(tables) != 1:
        raise ValueError("expected exactly one matching pipe table")
    pos, idx, width = tables[0]
    keys = []
    for line in lines[pos:end]:
        row = cells(line)
        if not row:
            break
        if len(row) != width:
            raise ValueError("inconsistent table row width")
        key = row[idx].strip().strip(chr(96))
        if key.startswith(prefix):
            keys.append(key)
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate matching key")
    pattern = re.compile(r"(?<![\w.,])(\d+)[ \t]+" + re.escape(claim) + r"(?![\w-])")
    claims = pattern.findall("\n".join(lines[:start]))
    if len(claims) != 1:
        raise ValueError("expected exactly one numeric claim before the heading")
    return int(claims[0]), len(keys)


def main():
    parser = argparse.ArgumentParser(description="Compare a Markdown summary count with its documented table.")
    parser.add_argument("markdown", type=Path)
    for name in ("heading", "column", "prefix", "claim"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        if not args.prefix or not args.claim:
            raise ValueError("prefix and claim cannot be empty")
        claimed, found = count(args.markdown.read_text(encoding="utf-8-sig"), args.heading, args.column, args.prefix, args.claim)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    print(f"Claimed {claimed}; found {found} matching table rows.")
    return int(claimed != found)


if __name__ == "__main__":
    sys.exit(main())
