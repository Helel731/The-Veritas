## The Veritas - gathers the colours of the Creatures of Myth into the palette.
## It reads the Codex tab's backup (codex/myth_creatures.md), takes every
## creature's "Colours:" line, and writes reference/palette/myth_colours.py,
## which palette.py folds into the swatch page under "Creatures of myth".
## Run it again whenever the Creatures of Myth tab changes.
import os, re

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
src = os.path.join(root, "codex", "myth_creatures.md")
out = os.path.join(root, "reference", "palette", "myth_colours.py")

groups = []          # [(family, [(name, hex), ...]), ...]
family, creature = None, None
last, extra = "", 0
for line in open(src, encoding="utf-8"):
    line = line.rstrip()
    if line.startswith("## ") and not line.startswith("## How"):
        family = line[3:].strip()
        groups.append((family, []))
    elif line.startswith("#### "):
        creature = line[5:].strip()
        creature = re.sub(r"\s*\(great one\)", "", creature)
    elif "**Colours:**" in line and groups:
        for name, hexes in re.findall(r"([^;:]+?)\s+((?:#[0-9A-Fa-f]{6}(?:\s+and\s+)?)+)", line.split("**Colours:**", 1)[1]):
            label = name.strip().strip(",").strip()
            # A colour listed after a comma or "to" belongs to the colour named before it.
            if label in ("", "to"):
                extra += 1
                label = f"{last} ({extra + 1})"
            else:
                last, extra = label, 0
            for i, h in enumerate(re.findall(r"#[0-9A-Fa-f]{6}", hexes)):
                groups[-1][1].append((f"{creature}: {label}" + (" (second)" if i else ""), h.upper()))

with open(out, "w", encoding="utf-8") as f:
    f.write("## The Veritas - the colours of the Creatures of Myth, written by generators/myth_palette.py.\n")
    f.write("## Don't edit by hand: change the Codex tab, refresh codex/myth_creatures.md and run the generator.\n")
    f.write("MYTH = [\n")
    for fam, cols in groups:
        f.write(f" ({fam!r}, {cols!r}),\n")
    f.write("]\n")
print(sum(len(c) for _, c in groups), "colours in", len(groups), "families")
