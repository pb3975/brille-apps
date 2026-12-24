#!/usr/bin/env python3
"""Puts every .rt file of brille/crates/ into one document for Folio, unchanged, each below its name. Run it from the root of the repository."""
import subprocess
from pathlib import Path
brille = Path("brille")
files = sorted(subprocess.run(["git", "ls-files", "crates/*.rt"], cwd=brille, capture_output=True, text=True, check=True).stdout.split())
parts = ["# The source of Brille\n"] + [f"\n## {f[len('crates/'):]}\n\n```\n{(brille / f).read_text().rstrip()}\n```\n" for f in files]
out = Path("build/film/source")
out.mkdir(parents=True, exist_ok=True)
(out / "The source of Brille.md").write_text("".join(parts))
print(len(files), "files")
