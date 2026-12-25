# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools>=4.50"]
# ///
"""Builds the fonts that cells are shown in, as byte strings in Rattle source.

    uv run tally/fonts.py INTER_TTF_DIR tally/src/faces.rt

They are Inter's, as the library's are, but every digit is as wide as the others, so that numbers in a
column line up. There are also two italics, which the library doesn't have.
"""
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

CHARACTERS = (
    [*range(0x20, 0x7F), *range(0xA0, 0x180)]
    # Romanian, Greek and Cyrillic, as in the library's own fonts.
    + [*range(0x218, 0x21C), *range(0x384, 0x3CF), *range(0x400, 0x460), 0x490, 0x491]
    + [*range(0x2010, 0x2016), 0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x2020, 0x2021, 0x2022, 0x2026, 0x2030]
    + [0x2039, 0x203A, 0x2044, 0x2070, *range(0x2074, 0x208A), 0x20A4, 0x20A9, 0x20AC, 0x20B4, 0x20B9, 0x20BD, 0x2116, 0x2122]
    + [0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x221A, 0x221E, 0x2248, 0x2260, 0x2264, 0x2265]
    + [0x2605, 0x2606, 0x25A0, 0x25A1, 0x25B2, 0x25B6, 0x25BC, 0x25CB, 0x25CF, 0x2713, 0x2717]
    + [0xFFFD]
)
FACES = [
    ("REGULAR", "Inter-Regular.ttf"),
    ("BOLD", "Inter-SemiBold.ttf"),
    ("ITALIC", "Inter-Italic.ttf"),
    ("BOLD_ITALIC", "Inter-SemiBoldItalic.ttf"),
]


def lookups(table, tag):
    found = {i for f in table.FeatureList.FeatureRecord if f.FeatureTag == tag for i in f.Feature.LookupListIndex}
    for index in sorted(found):
        for part in table.LookupList.Lookup[index].SubTable:
            yield part.ExtSubTable if part.LookupType in (7, 9) and hasattr(part, "ExtSubTable") else part


def pairs(font, names):
    """How much closer each pair of glyphs goes, from the font's `kern` feature."""
    found = {}
    for table in lookups(font["GPOS"].table, "kern"):
        if table.LookupType != 2:
            continue
        for left in (g for g in table.Coverage.glyphs if g in names):
            if table.Format == 1:
                for r in table.PairSet[table.Coverage.glyphs.index(left)].PairValueRecord:
                    if r.SecondGlyph in names and r.Value1:
                        found.setdefault((left, r.SecondGlyph), getattr(r.Value1, "XAdvance", 0))
            else:
                row = table.Class1Record[table.ClassDef1.classDefs.get(left, 0)].Class2Record
                for right in names:
                    value = row[table.ClassDef2.classDefs.get(right, 0)].Value1
                    if value and getattr(value, "XAdvance", 0):
                        found.setdefault((left, right), value.XAdvance)
    return {pair: amount for pair, amount in found.items() if abs(amount) >= font["head"].unitsPerEm / 200}


def build(path):
    # Without a new time stamp, the same fonts give the same file.
    font = TTFont(path, recalcTimestamp=False)
    even = {}
    for table in lookups(font["GSUB"].table, "tnum"):
        even.update(getattr(table, "mapping", {}))
    for table in font["cmap"].tables:
        if table.isUnicode():
            for digit in range(0x30, 0x3A):
                if digit in table.cmap:
                    table.cmap[digit] = even.get(table.cmap[digit], table.cmap[digit])
    cmap = font.getBestCmap()
    characters = [c for c in CHARACTERS if c in cmap]
    kerning = pairs(font, {cmap[c] for c in characters if c < 0x7F and not 0x30 <= c <= 0x39})

    options = subset.Options()
    options.hinting = False
    options.layout_features = []
    options.notdef_outline = True
    options.name_IDs = [0, 1, 2, 13, 14]
    options.drop_tables += ["GSUB", "GPOS", "GDEF", "STAT", "MVAR", "DSIG", "meta", "gasp"]
    cut = subset.Subsetter(options)
    cut.populate(unicodes=characters)
    cut.subset(font)

    table = KernTable_format_0()
    table.version, table.coverage, table.format, table.tupleIndex = 0, 1, 0, None
    table.apple = False
    table.kernTable = kerning
    font["kern"] = newTable("kern")
    font["kern"].version, font["kern"].kernTables = 0, [table]

    out = io.BytesIO()
    font.save(out)
    print(f"{Path(path).name}: {len(characters)} characters, {len(out.getvalue())} bytes", file=sys.stderr)
    return out.getvalue()


def quote(data):
    lines = ["".join(f"\\x{b:02x}" for b in data[start : start + 48]) for start in range(0, len(data), 48)]
    return 'b"' + "\\\n".join(lines) + '"'


def main():
    folder, output = map(Path, sys.argv[1:])
    text = [
        "//! The fonts of the cells. `fonts.py` writes this file.",
        "//!",
        "//! Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter): under the SIL Open Font License 1.1, see",
        "//! `fonts/OFL-Inter.txt`.",
        "",
    ]
    for name, file in FACES:
        text.append(f"pub static {name}: &'static [u8] = {quote(build(folder / file))};\n")
    output.write_text("\n".join(text))


if __name__ == "__main__":
    main()
