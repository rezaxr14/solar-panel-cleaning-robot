"""Create the minimal, compile-ready Overleaf source archive."""
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parent
TEX = (ROOT / "main.tex").read_text(encoding="utf-8")
figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", TEX)
if len(figures) != len(set(figures)):
    raise SystemExit("Duplicate figure path in manuscript.")
required = ["main.tex", "references.bib", "main.bbl", "IEEEtran.cls", "IEEEtran.bst", "force_headroom_results_v25.tex", *figures]
missing = [name for name in required if not (ROOT / name).is_file()]
if missing:
    raise SystemExit(f"Missing Overleaf compile inputs: {missing}")
with zipfile.ZipFile(ROOT / "ICEE2027_Overleaf.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    for name in required:
        archive.write(ROOT / name, arcname=name)
print(f"Packaged {len(required)} source files, including {len(figures)} figures.")
