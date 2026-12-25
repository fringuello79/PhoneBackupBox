# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import plistlib

import pytest

from phonebackupbox import motore


def finto(dove, stato="finished"):
    (dove / "ab").mkdir(parents=True)
    for n in ("Manifest.db", "Manifest.plist", "Info.plist", "ab/abcd"):
        (dove / n).write_bytes(b"dati")
    (dove / "Status.plist").write_bytes(plistlib.dumps({"SnapshotState": stato}))
    return dove


def test_ripristino_non_sostituisce(tmp_path, monkeypatch):
    b = finto(tmp_path / "disco" / "0000-UDID")
    monkeypatch.setattr(motore, "cartella_apple", lambda: tmp_path / "apple")
    assert motore.trova_backup(tmp_path / "disco") == [b] == motore.trova_backup(b)
    dove = asyncio.run(motore.prepara_ripristino(b, lambda p: None))
    assert (dove / "ab" / "abcd").read_bytes() == b"dati" and b.is_dir()
    assert [p.name for p in dove.parent.iterdir()] == ["0000-UDID"]
    with pytest.raises(motore.Avviso):
        asyncio.run(motore.prepara_ripristino(b, lambda p: None))


def test_backup_non_concluso(tmp_path):
    with pytest.raises(motore.Avviso):
        motore.controlla(finto(tmp_path / "x", "uploading"))


def test_senza_iphone_nessun_blocco():
    assert asyncio.run(motore.presente()) is None
