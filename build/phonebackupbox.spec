# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
# Mette nel programma solo ciò che serve al backup. Restano fuori codec video, driver di rete e server web, che
# pymobiledevice3 usa per altre funzioni.
from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata

base = Path(SPECPATH).parent
a = Analysis(
    [str(base / "build" / "avvio.py")], pathex=[str(base)],
    datas=[(str(base / "phonebackupbox" / f), "phonebackupbox") for f in ("icona.png", "logo.png", "freccia.png", "spunta.png")]
    + copy_metadata("pyimg4"),
    excludes=["IPython", "jedi", "av", "PIL", "numpy", "tkinter", "pytun_pmd3", "pmd_pytcp", "pmd_net_addr", "qh3",
              "uvicorn", "fastapi", "starlette", "pydantic", "asgiwebdav", "wsproto", "pytest"])
(base / "build" / "moduli.txt").write_text(
    "\n".join(sorted({n.split(".")[0] for n, *_ in a.pure} | {Path(n).parts[0].split(".")[0] for n, *_ in a.binaries})),
    "utf-8")
MANIFEST = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges>
    <requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application>
    <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility>
  <application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings>
    <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true/pm</dpiAware>
    <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2, PerMonitor</dpiAwareness>
    <longPathAware xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">true</longPathAware>
  </windowsSettings></application>
  <dependency><dependentAssembly><assemblyIdentity type="win32" name="Microsoft.Windows.Common-Controls"
    version="6.0.0.0" processorArchitecture="*" publicKeyToken="6595b64144ccf1df" language="*"/></dependentAssembly></dependency>
</assembly>"""
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="PhoneBackupBox", console=False, upx=False,
          manifest=MANIFEST, icon=str(base / "build" / "icona.ico"))
COLLECT(exe, a.binaries, a.datas, upx=False, name="PhoneBackupBox")
