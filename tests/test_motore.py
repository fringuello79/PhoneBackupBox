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


# ---------- ripresa dopo standby o cavo staccato ----------
def ripresa(tmp_path, monkeypatch, copie, telefono=lambda: "X", **k):
    """`copie`: cosa fa ogni tentativo. Restituisce (esito, numero di tentativi)."""
    fatte = []

    async def finto_presente():
        return telefono()

    def crea(avanza):
        fatte.append(1)
        return copie[len(fatte) - 1](avanza)

    monkeypatch.setattr(motore, "presente", finto_presente)
    opzioni = {"passo": 0.01, "pazienza": 20, **k}
    try:
        esito = asyncio.run(motore.con_ripresa(crea, tmp_path, lambda *a: None, lambda s: None, **opzioni))
    except Exception as e:
        esito = e
    return esito, len(fatte)


async def cade(avanza):
    avanza(10)
    raise motore.ex.ConnectionTerminatedError()


async def bloccato(avanza):
    raise motore.ex.PasswordRequiredError()


async def riesce(avanza):
    avanza(100)
    return "ok"


async def ferma(avanza):
    avanza(10)
    await asyncio.sleep(60)


def test_riparte_dopo_caduta_e_telefono_bloccato(tmp_path, monkeypatch):
    assert ripresa(tmp_path, monkeypatch, [cade, bloccato, bloccato, cade, riesce]) == ("ok", 5)


def test_errore_iniziale_mostrato_subito(tmp_path, monkeypatch):
    esito, n = ripresa(tmp_path, monkeypatch, [bloccato])
    assert isinstance(esito, motore.ex.PasswordRequiredError) and n == 1


def test_errore_vero_non_riprova(tmp_path, monkeypatch):
    async def rotto(avanza):
        avanza(10)
        raise motore.ex.InvalidBackupError("x")
    esito, n = ripresa(tmp_path, monkeypatch, [rotto])
    assert isinstance(esito, motore.ex.InvalidBackupError) and n == 1


def test_si_arrende(tmp_path, monkeypatch):
    esito, n = ripresa(tmp_path, monkeypatch, [cade] * 9, telefono=lambda: None)
    assert isinstance(esito, motore.ex.ConnectionTerminatedError) and n == 1
    assert ripresa(tmp_path, monkeypatch, [cade] * 9, tentativi=3)[1] == 3


def test_copia_ferma_dopo_lo_standby(tmp_path, monkeypatch):
    """L'orologio salta avanti di un'ora e il collegamento resta appeso senza dare errori."""
    vero, letture = motore.time.time, []

    class Orologio:
        @staticmethod
        def time():
            letture.append(1)
            return vero() + (3600 if len(letture) > 4 else 0)

    monkeypatch.setattr(motore, "time", Orologio)
    assert ripresa(tmp_path, monkeypatch, [ferma, riesce], attesa=0.05) == ("ok", 2)


def test_interrompi_durante_l_attesa(tmp_path, monkeypatch):
    async def nessuno():
        return None

    async def prova():
        c = asyncio.ensure_future(motore.con_ripresa(cade, tmp_path, lambda *a: None, lambda s: None, passo=0.01))
        await asyncio.sleep(0.1)
        c.cancel()
        with pytest.raises(asyncio.CancelledError):
            await c
    monkeypatch.setattr(motore, "presente", nessuno)
    asyncio.run(prova())


# ---------- messaggi e casi limite ----------
def test_messaggi_comprensibili():
    e = motore.ex
    assert "Dettagli" in motore.spiega(e.PyMobileDevice3Exception("x")) or "Details" in motore.spiega(
        e.PyMobileDevice3Exception("x"))
    for errore in (e.AfcException("x", 28), PermissionError(13, "x"), e.PasscodeRequiredError("x", "id", "26.2"),
                   e.NotPairedError(),
                   e.InvalidBackupError("x"), e.PairingDialogResponsePendingError()):
        assert type(errore).__name__ not in motore.spiega(errore)


def test_quando_riprovare_da_soli(tmp_path):
    e = motore.ex
    assert motore.sbloccabile(e.PasswordRequiredError()) and motore.sbloccabile(e.PairingDialogResponsePendingError())
    assert not motore.sbloccabile(e.UserDeniedPairingError()) and not motore.sbloccabile(e.NoDeviceConnectedError())
    assert not motore._passeggero(e.AfcException("x", 4), tmp_path / "manca")
    assert motore._passeggero(OSError("x"), tmp_path / "manca") and not motore._passeggero(OSError("x"), tmp_path)


def test_cartella_sparita():
    assert motore.trova_backup("/cartella/che/non/esiste") == []


def test_spazio_vero_non_quello_gonfiato():
    """Numeri di un iPhone da 256 GB quasi pieno con iOS 27: TotalDataAvailable dice 184 GB liberi, ma sono 6."""
    grezzi = {"AmountDataAvailable": 6454239232, "TotalDataAvailable": 183861874688,
              "TotalDataCapacity": 228579872768, "TotalDiskCapacity": 256000000000}
    capienza, occupati, liberi = motore.spazio(grezzi)
    assert (round(capienza / motore.GIGA), round(occupati / motore.GIGA), round(liberi / motore.GIGA)) == (256, 250, 6)
    del grezzi["AmountDataAvailable"]
    assert motore.spazio(grezzi)[2] == 183861874688 and motore.spazio({}) is None


def test_rifiuto_per_spazio_dice_i_numeri():
    testo = ("Device refused the backup: it needs more than 343597383680 bytes free at D:\\x, host reported "
             "321057192345 (22540191336 more needed) (MBErrorDomain/105). The device counts every hardlink")
    errore = motore.ex.NotEnoughDiskSpaceError(testo)
    assert motore.spazio_chiesto(errore) == (343597383680, 321057192345)
    detto = motore.spiega(errore)
    assert "321" in detto and "299" in detto and "Device refused" not in detto


def test_rifiuto_per_spazio_senza_numeri():
    errore = motore.ex.NotEnoughDiskSpaceError("Device refused the backup: {'ErrorCode': 105}.")
    assert motore.spazio_chiesto(errore) is None
    assert "GB" not in motore.spiega(errore) and "105" not in motore.spiega(errore)


def test_a_meta_conta_solo_i_backup_non_conclusi(tmp_path):
    assert motore.a_meta(tmp_path / "manca") == 0
    c = tmp_path / "udid"
    (c / "ab").mkdir(parents=True)
    (c / "ab" / "abcd").write_bytes(b"x" * 1000)
    (c / "Status.plist").write_bytes(b"s" * 10)
    (c / "Manifest.plist").touch()
    assert motore.a_meta(c) == 1010
    (c / "Manifest.plist").write_bytes(b"m")
    (c / "Manifest.db").write_bytes(b"d")
    assert motore.a_meta(c) == 0


def test_spazio_libero_aggiunge_i_file_da_riscrivere(tmp_path, monkeypatch):
    import shutil

    class Finto:
        root_path = tmp_path
        detto = None

        async def status_response(self, codice, testo=None, status_dict=None):
            self.detto = (codice, status_dict)

    libero = shutil.disk_usage(tmp_path).free
    monkeypatch.setattr(motore.shutil, "disk_usage", lambda p: type("U", (), {"free": libero})())
    monkeypatch.setattr(motore, "_riscrivibili", 5000)
    f = Finto()
    asyncio.run(motore._spazio_libero(f, None))
    assert f.detto == (0, libero + 5000) and f._reported_free_space == libero + 5000
