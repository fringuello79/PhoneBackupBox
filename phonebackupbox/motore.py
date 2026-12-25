# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Dialogo con l'iPhone (tramite la libreria libera pymobiledevice3, GPL-3.0)."""
import ctypes
import errno
import plistlib
import sys
from pathlib import Path

from pymobiledevice3 import exceptions as ex
from pymobiledevice3 import usbmux
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.afc import AfcService
from pymobiledevice3.services.mobilebackup2 import Mobilebackup2Service

from . import foto
from .lingua import t

GB = 1024 ** 3


class Avviso(Exception):
    """Errore già spiegato in parole semplici."""


async def collega():
    usb = [d for d in await usbmux.list_devices() if d.is_usb]
    if not usb:
        raise ex.NoDeviceConnectedError()
    if len(usb) > 1:
        raise Avviso(t("Ci sono più dispositivi Apple collegati: lasciane uno solo."))
    return await create_using_usbmux(usb[0].serial, connection_type="USB", pair_timeout=60)


async def leggi_info():
    telefono = await collega()
    try:
        info = {"nome": await telefono.get_value(key="DeviceName"),
                "ios": await telefono.get_value(key="ProductVersion"), "usati": None, "totale": None}
        try:
            d = await telefono.get_value("com.apple.disk_usage")
            info["totale"] = d["TotalDiskCapacity"]
            info["usati"] = d["TotalDataCapacity"] - d["TotalDataAvailable"]
        except Exception:
            pass  # utile ma non indispensabile
        async with Mobilebackup2Service(telefono) as servizio:
            info["codificato"] = await servizio.get_will_encrypt()
        return info
    finally:
        await telefono.close()


async def backup_completo(cartella, nuova_password, avanzamento, stato):
    telefono = await collega()
    try:
        if nuova_password:
            async with Mobilebackup2Service(telefono) as servizio:
                if not await servizio.get_will_encrypt():
                    stato(t("Attivo la codifica: se l'iPhone lo chiede, inserisci il codice..."))
                    await servizio.change_password(cartella, new=nuova_password)
                    if not await servizio.get_will_encrypt():
                        raise Avviso(t("La codifica non risulta attiva. Backup non avviato."))
        stato(t("Backup in corso: se l'iPhone lo chiede, inserisci il codice..."))
        async with Mobilebackup2Service(telefono) as servizio:
            # full=False: dopo il primo backup copia solo le novità
            await servizio.backup(full=False, backup_directory=cartella, progress_callback=avanzamento)
        stato(t("Controllo il backup..."))
        return controlla(Path(cartella) / telefono.udid)
    finally:
        await telefono.close()


def controlla(cartella):
    for nome in ("Manifest.db", "Manifest.plist", "Info.plist", "Status.plist"):
        f = cartella / nome
        if not f.is_file() or f.stat().st_size == 0:
            raise Avviso(t("Backup incompleto: manca {}. Riprova.", nome))
    if plistlib.loads((cartella / "Status.plist").read_bytes()).get("SnapshotState") != "finished":
        raise Avviso(t("L'iPhone non ha segnato il backup come concluso. Riprova."))
    return cartella, sum(f.stat().st_size for f in cartella.rglob("*") if f.is_file())


async def solo_foto(cartella, criterio, data_nel_nome, avanzamento, stato):
    telefono = await collega()
    try:
        stato(t("Leggo l'elenco di foto e video..."))
        async with AfcService(telefono) as afc:
            return await foto.copia(afc, telefono.udid, cartella, criterio, data_nel_nome, avanzamento)
    finally:
        await telefono.close()


def manca_driver(e):
    return isinstance(e, ex.ConnectionFailedToUsbmuxdError)


def spiega(e):
    if isinstance(e, Avviso):
        return str(e)
    if isinstance(e, foto.SpazioInsufficiente):
        return t("Spazio insufficiente sul disco: servono circa {:.1f} GB.", e.args[0] / GB)
    if isinstance(e, OSError) and e.errno == errno.ENOSPC:
        return t("Il disco è pieno.")
    casi = [
        (ex.ConnectionFailedToUsbmuxdError,
         t("Manca il driver Apple oppure è fermo. Installa «Dispositivi Apple» dal Microsoft Store, "
         "aprilo una volta con l'iPhone collegato e riprova.")),
        (ex.NoDeviceConnectedError,
         t("Nessun iPhone trovato. Sbloccalo e prova un altro cavo (che trasmetta dati) o un'altra porta USB.")),
        (ex.PasswordRequiredError, t("L'iPhone è bloccato: sbloccalo e riprova.")),
        (ex.UserDeniedPairingError, t("Autorizzazione negata. Scollega, ricollega e tocca «Autorizza» sull'iPhone.")),
        (ex.PairingError, t("Tocca «Autorizza» sull'iPhone, inserisci il codice e riprova.")),
        (ex.NotEnoughDiskSpaceError, t("Spazio insufficiente per completare il backup.")),
        (ex.InvalidBackupError,
         t("Il backup già presente in questa cartella è rovinato o incompleto. Scegli una cartella nuova e vuota: "
         "quello vecchio non viene toccato.")),
        (ex.ConnectionTerminatedError, t("Connessione interrotta. Controlla cavo e disco, poi riprova.")),
    ]
    return next((testo for tipo, testo in casi if isinstance(e, tipo)), f"{type(e).__name__}: {e}")


def tieni_sveglio(attivo):
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if attivo else 0x80000000)


def tipo_disco(cartella):
    if sys.platform != "win32":
        return ""
    buf = ctypes.create_unicode_buffer(64)
    radice = Path(cartella).anchor
    radice += "" if radice.endswith("\\") else "\\"
    ok = ctypes.windll.kernel32.GetVolumeInformationW(radice, None, 0, None, None, None, buf, 64)
    return buf.value.upper() if ok else ""
