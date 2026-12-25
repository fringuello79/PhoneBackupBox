# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import hashlib

import pytest

from phonebackupbox import PROJECT_URL, aggiorna

DATI = b"installatore" * 1000
URL = PROJECT_URL + "/releases/download/v99.0.0/PhoneBackupBox-Setup.exe"


class Risposta:
    headers = {"Content-Length": str(len(DATI))}

    def __init__(self, dati=None):
        self.dati = dati

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def raise_for_status(self):
        pass

    def json(self):
        return self.dati

    def iter_content(self, n):
        yield from (DATI[i:i + 5000] for i in range(0, len(DATI), 5000))


def pubblica(monkeypatch, tag="v99.0.0", url=URL, digest="sha256:" + "a" * 64):
    r = {"tag_name": tag, "assets": [{"name": aggiorna.FILE, "browser_download_url": url, "digest": digest}]}
    monkeypatch.setattr(aggiorna.requests, "get", lambda *a, **k: Risposta(r))
    return aggiorna.cerca()


def test_cerca(monkeypatch):
    assert pubblica(monkeypatch)["versione"] == "99.0.0"
    assert pubblica(monkeypatch, tag="v0.0.1") is None
    assert pubblica(monkeypatch, tag="v" + aggiorna.__version__) is None
    assert pubblica(monkeypatch, tag="beta") is None
    assert pubblica(monkeypatch, url="https://altrove.example/x.exe") is None
    assert pubblica(monkeypatch, digest=None) is None


def test_senza_rete(monkeypatch):
    def giu(*a, **k):
        raise aggiorna.requests.ConnectionError()
    monkeypatch.setattr(aggiorna.requests, "get", giu)
    assert aggiorna.cerca() is None
    with pytest.raises(aggiorna.NonRiuscito):
        aggiorna.scarica({"url": URL, "sha256": ""}, lambda p: None)


def test_scarica_solo_se_integro(monkeypatch):
    monkeypatch.setattr(aggiorna.requests, "get", lambda *a, **k: Risposta())
    passi = []
    f = aggiorna.scarica({"url": URL, "sha256": hashlib.sha256(DATI).hexdigest()}, passi.append)
    assert f.read_bytes() == DATI and passi[-1] == 100
    with pytest.raises(aggiorna.NonRiuscito):
        aggiorna.scarica({"url": URL, "sha256": "0" * 64}, passi.append)
