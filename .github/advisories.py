#!/usr/bin/env python3
"""Check the advisories of a package index (README.md, "Security problems"):
  python3 .github/advisories.py DIR
Each is a file of its own, named after its id, with the fields `limen audit`
reads, about a package that the index has."""
import pathlib, re, sys, tomllib

VERSION = r"[vV]?\d{1,9}(\.\d{1,9}){0,2}(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?"
RANGE = re.compile(rf"({VERSION})?\.\.([<=]{VERSION})?|{VERSION}")
root = pathlib.Path(sys.argv[1])
packages = {p["name"] for f in root.glob("*.toml") for p in tomllib.loads(f.read_text())["package"]}
bad = []


def check(file):
    try:
        text = tomllib.loads(file.read_text())
    except ValueError as e:
        return [str(e)]
    found = text.get("advisory")
    if set(text) != {"advisory"} or not isinstance(found, list) or len(found) != 1:
        return ["a file holds one [[advisory]] and nothing else"]
    a = found[0]
    out = [f"`{k}` is missing, or not a text" for k in ["id", "package", "severity", "title"] if not (isinstance(a.get(k), str) and a[k])]
    if out:
        return out
    if not re.fullmatch(r"LIMEN-\d{4}-\d{4,}", a["id"]) or file.name != a["id"] + ".toml":
        out.append("`id` is LIMEN-YEAR-NUMBER, and the file is named after it")
    if a["package"] not in packages:
        out.append(f"the index has no package `{a['package']}`")
    if a["severity"] not in ["critical", "high", "medium", "low"]:
        out.append("`severity` is critical, high, medium or low")
    if "url" in a and not (isinstance(a["url"], str) and a["url"].startswith("https://")):
        out.append("`url` starts with https://")
    affected = a.get("affected")
    if not isinstance(affected, list) or not affected:
        out.append("`affected` is a list of ranges of versions")
    else:
        out += [f"`{r}` is no range of versions" for r in affected if not (isinstance(r, str) and RANGE.fullmatch(r))]
    if any(ord(c) < 32 or ord(c) == 127 for k in ["title", "url"] for c in a.get(k, "")):
        out.append("`title` and `url` are one line of plain text")
    return out


files = sorted(p for p in (root / "advisories").glob("**/*") if p.is_file()) if (root / "advisories").is_dir() else []
for f in files:
    if f.parent != root / "advisories" or f.suffix != ".toml":
        bad.append(f"{f}: only advisories/ID.toml goes here")
    else:
        bad += [f"{f}: {m}" for m in check(f)]
print("\n".join(bad) if bad else f"{len(files)} advisories")
sys.exit(1 if bad else 0)
