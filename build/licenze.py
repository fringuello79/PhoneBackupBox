# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Raccoglie nella cartella indicata le licenze delle librerie messe nel programma (elenco in build/moduli.txt,
scritto dalla costruzione)."""
import importlib.metadata as md
import shutil
import sys
from pathlib import Path

dove = Path(sys.argv[1])
dove.mkdir(parents=True, exist_ok=True)
righe = ["Componenti di terze parti distribuiti con PhoneBackupBox.", "Il codice sorgente di ogni versione è su https://pypi.org",
         "Qt: https://download.qt.io - Python: https://www.python.org/downloads/source/", ""]
pacchetti = md.packages_distributions()
nomi = {n for m in (Path(__file__).parent / "moduli.txt").read_text("utf-8").split() for n in pacchetti.get(m, [])}
# PyInstaller: il suo avviatore è nel programma (GPL con eccezione che permette di distribuirlo)
nomi |= {"pyinstaller"}
for d in sorted((md.distribution(n) for n in nomi), key=lambda d: d.metadata["Name"].lower()):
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
