#!/usr/bin/env python3
## The Veritas - builds the Sword Forge page: puts the pattern list from swords.py into the page template.
##
## Run:  python3 build_forge.py      (runs swords.py first, then writes sword_forge.html)
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(HERE, "swords.py")], check=True)
data = json.load(open(os.path.join(HERE, "swords.json")))
text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
page = open(os.path.join(HERE, "sword_forge_template.html")).read().replace("/*SWORDS_JSON*/", text)
open(os.path.join(HERE, "sword_forge.html"), "w").write(page)
print("sword_forge.html:", len(page), "bytes")
