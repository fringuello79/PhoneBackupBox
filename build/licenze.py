# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Raccoglie nella cartella indicata le licenze di tutte le librerie installate, da distribuire col programma."""
import importlib.metadata as md
import shutil
import sys
from pathlib import Path

dove = Path(sys.argv[1])
dove.mkdir(parents=True, exist_ok=True)
righe = ["Componenti di terze parti distribuiti con PhoneBackupBox.", "Il codice sorgente di ogni versione è su https://pypi.org",
         "Qt: https://download.qt.io - Python: https://www.python.org/downloads/source/", ""]
for d in sorted(md.distributions(), key=lambda d: d.metadata["Name"].lower()):
    m = d.metadata
    licenza = m.get("License-Expression") or "; ".join(
        c.split("::")[-1].strip() for c in m.get_all("Classifier", []) if c.startswith("License ::")
    ) or (m.get("License") or "vedi file").splitlines()[0][:80]
    righe.append(f"{m['Name']} {m['Version']} - {licenza}")
    for f in d.files or []:
        if any(p in f.name.lower() for p in ("license", "licence", "copying", "notice")) and f.suffix not in (".py", ".pyc"):
            origine = Path(d.locate_file(f))
            if origine.is_file():
                shutil.copy(origine, dove / f"{m['Name']}-{f.name}")
(dove / "ELENCO.txt").write_text("\n".join(righe) + "\n", "utf-8")
for extra in (Path(__file__).parent / "licenze").glob("*.txt"):
    shutil.copy(extra, dove)
for py in (Path(sys.base_prefix) / "LICENSE.txt", Path(sys.base_prefix) / "LICENSE"):
    if py.is_file():
        shutil.copy(py, dove / "Python-LICENSE.txt")
