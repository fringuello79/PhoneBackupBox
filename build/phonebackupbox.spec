# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
# Mette nel programma solo ciò che serve al backup. Restano fuori codec video, driver di rete e server web, che
# pymobiledevice3 usa per altre funzioni.
from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata

base = Path(SPECPATH).parent
a = Analysis(
    [str(base / "build" / "avvio.py")], pathex=[str(base)],
    datas=[(str(base / "phonebackupbox" / f), "phonebackupbox") for f in ("icona.png", "freccia.png")]
    + copy_metadata("pyimg4"),
    excludes=["IPython", "jedi", "av", "PIL", "numpy", "tkinter", "pytun_pmd3", "pmd_pytcp", "pmd_net_addr", "qh3",
              "uvicorn", "fastapi", "starlette", "pydantic", "asgiwebdav", "wsproto", "pytest"])
(base / "build" / "moduli.txt").write_text(
    "\n".join(sorted({n.split(".")[0] for n, *_ in a.pure} | {Path(n).parts[0].split(".")[0] for n, *_ in a.binaries})),
    "utf-8")
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="PhoneBackupBox", console=False, upx=False,
          icon=str(base / "build" / "icona.ico"))
COLLECT(exe, a.binaries, a.datas, upx=False, name="PhoneBackupBox")
