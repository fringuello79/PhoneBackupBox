# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Aggiornamento della versione scaricata da GitHub. Quella del Microsoft Store la aggiorna lo Store."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

from . import PROJECT_URL, __version__, motore
from .lingua import t

ULTIMA = PROJECT_URL.replace("https://github.com/", "https://api.github.com/repos/") + "/releases/latest"
FILE = "PhoneBackupBox-Setup.exe"


class NonRiuscito(Exception):
    pass


def possibile():
    return sys.platform == "win32" and getattr(sys, "frozen", False) and not motore.dallo_store()


def pulisci():
    """Toglie gli installatori scaricati per gli aggiornamenti precedenti."""
    for vecchio in Path(tempfile.gettempdir()).glob("phonebackupbox-agg-*"):
        shutil.rmtree(vecchio, ignore_errors=True)


def _numeri(versione):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", versione)
    return tuple(map(int, m.groups())) if m else None


def cerca():
    """Dati della versione più recente, oppure None se non c'è nulla di nuovo o manca la rete."""
    try:
        r = requests.get(ULTIMA, timeout=10, headers={"User-Agent": "PhoneBackupBox"})
        r.raise_for_status()
        dati = r.json()
        nuova = _numeri(dati["tag_name"])
        file = next(a for a in dati["assets"] if a["name"] == FILE)
        impronta = re.fullmatch(r"sha256:([0-9a-f]{64})", file.get("digest") or "")
    except (requests.RequestException, ValueError, KeyError, TypeError, StopIteration):
        return None
    if not nuova or nuova <= _numeri(__version__) or not impronta \
            or not file["browser_download_url"].startswith(PROJECT_URL + "/releases/download/"):
        return None
    return {"versione": ".".join(map(str, nuova)), "url": file["browser_download_url"], "sha256": impronta[1]}


def scarica(info, avanzamento):
    """Scarica l'installatore e controlla che sia identico a quello pubblicato."""
    destinazione = Path(tempfile.mkdtemp(prefix="phonebackupbox-agg-")) / FILE
    conto, fatti = hashlib.sha256(), 0
    try:
        with requests.get(info["url"], stream=True, timeout=30) as r, open(destinazione, "wb") as f:
            r.raise_for_status()
            totale = int(r.headers.get("Content-Length") or 0)
            for pezzo in r.iter_content(1 << 18):
                f.write(pezzo)
                conto.update(pezzo)
                fatti += len(pezzo)
                if totale:
                    avanzamento(min(100.0, 100 * fatti / totale))
    except (requests.RequestException, OSError) as e:
        raise NonRiuscito(t("Aggiornamento non scaricato. Controlla la connessione e riprova.")) from e
    if conto.hexdigest() != info["sha256"]:
        destinazione.unlink(missing_ok=True)
        raise NonRiuscito(t("Il file scaricato non è integro: non lo installo. Riprova più tardi."))
    return destinazione


def installa(file):
    """Avvia l'installatore, che aspetta la chiusura del programma, lo sostituisce e lo riapre."""
    ambiente = {k: v for k, v in os.environ.items() if not k.startswith(("_PYI", "_MEI"))}
    subprocess.Popen([str(file), "/S", "/RIAPRI"], cwd=file.parent, env=ambiente, close_fds=True)
