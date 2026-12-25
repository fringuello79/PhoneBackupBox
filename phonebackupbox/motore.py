# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Dialogo con l'iPhone (tramite la libreria libera pymobiledevice3, GPL-3.0)."""
import asyncio
import ctypes
import errno
import os
import plistlib
import posixpath
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

from pymobiledevice3 import exceptions as ex
from pymobiledevice3 import usbmux
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services import device_link as _collegamento
from pymobiledevice3.services.afc import AfcService
from pymobiledevice3.services.mobilebackup2 import Mobilebackup2Service

from . import foto
from .lingua import t

GB = 1024 ** 3
GIGA = 10 ** 9  # l'iPhone conta i GB in base dieci, Windows in base due


def spazio(grezzi):
    """(capienza, occupati, liberi) in byte dai numeri che l'iPhone comunica al computer; None se mancano.
    Lo spazio libero è AmountDataAvailable: sugli iOS recenti TotalDataAvailable è molto più alto di quello vero."""
    try:
        capienza = grezzi["TotalDiskCapacity"]
        liberi = grezzi.get("AmountDataAvailable", grezzi.get("TotalDataAvailable"))
        return capienza, capienza - liberi, liberi
    except (KeyError, TypeError, AttributeError):
        return None


class Avviso(Exception):
    """Errore già spiegato in parole semplici."""


async def collega():
    usb = [d for d in await usbmux.list_devices() if d.is_usb]
    if not usb:
        raise ex.NoDeviceConnectedError()
    if len(usb) > 1:
        raise Avviso(t("Ci sono più dispositivi Apple collegati: lasciane uno solo."))
    return await create_using_usbmux(usb[0].serial, connection_type="USB", pair_timeout=60)


async def presente():
    """Codice del primo iPhone collegato via cavo, oppure None. Non apre connessioni con il telefono."""
    try:
        return next((d.serial for d in await usbmux.list_devices() if d.is_usb), None)
    except (ex.PyMobileDevice3Exception, OSError):
        return None


async def leggi_info():
    """Dati del telefono collegato. Non resta in attesa per sempre se il telefono o il driver non rispondono."""
    return await asyncio.wait_for(_leggi_info(), 90)


async def _leggi_info():
    telefono = await collega()
    try:
        info = {"udid": telefono.udid, "nome": await telefono.get_value(key="DeviceName"),
                "ios": await telefono.get_value(key="ProductVersion"), "usati": None, "totale": None}
        try:
            info["totale"], info["usati"], _ = spazio(await telefono.get_value("com.apple.disk_usage"))
        except Exception:
            pass  # utile ma non indispensabile
        info["codificato"] = await Mobilebackup2Service(telefono).get_will_encrypt()
        return info
    finally:
        await telefono.close()


def a_meta(cartella_telefono):
    """Byte già scritti da un backup rimasto a metà, che il prossimo riscriverà. 0 se lì c'è un backup concluso, su cui
    il prossimo sarà incrementale, o se non c'è nulla."""
    c = Path(cartella_telefono)
    try:
        if not c.is_dir() or all((c / n).is_file() and (c / n).stat().st_size for n in
                                 ("Manifest.plist", "Manifest.db", "Status.plist")):
            return 0
    except OSError:
        return 0
    totale = 0
    for f in c.rglob("*"):
        try:
            if f.is_file():
                totale += f.stat().st_size
        except OSError:
            pass
    return totale


# Dopo un backup interrotto il telefono rifà il conto da capo e pretende di nuovo tutto lo spazio, senza contare che i
# file già arrivati verranno solo riscritti. Per questo allo spazio libero si aggiunge quello che occupano.
_riscrivibili = 0
_spazio_libero_originale = _collegamento.DeviceLink.get_free_disk_space


async def _spazio_libero(self, messaggio):
    if not _riscrivibili:
        return await _spazio_libero_originale(self, messaggio)
    libero = shutil.disk_usage(self.root_path).free + _riscrivibili
    self._reported_free_space = libero
    await self.status_response(0, status_dict=libero)


_collegamento.DeviceLink.get_free_disk_space = _spazio_libero


async def backup_completo(cartella, nuova_password, avanzamento, stato):
    global _riscrivibili
    telefono = await collega()
    try:
        _riscrivibili = await asyncio.to_thread(a_meta, Path(cartella) / telefono.udid)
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
        return await asyncio.to_thread(controlla, Path(cartella) / telefono.udid)
    finally:
        _riscrivibili = 0
        await telefono.close()


async def cambia_password(vecchia, nuova):
    """Cambia la password del backup o, con `nuova` vuota, toglie la codifica."""
    telefono = await collega()
    try:
        # il telefono vuole una cartella d'appoggio, che resta vuota
        with tempfile.TemporaryDirectory(prefix="phonebackupbox-") as appoggio:
            async with Mobilebackup2Service(telefono) as servizio:
                try:
                    await servizio.change_password(appoggio, old=vecchia, new=nuova)
                except ex.PyMobileDevice3Exception as e:
                    if type(e) is not ex.PyMobileDevice3Exception:
                        raise
                    raise Avviso(t("Password attuale sbagliata, oppure richiesta annullata sull'iPhone.")) from e
                return await servizio.get_will_encrypt()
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


async def solo_foto(cartella, criterio, data_nel_nome, modificate, avanzamento, stato, esito=None, nota=None):
    telefono = await collega()
    try:
        stato(t("Leggo l'elenco di foto e video..."))
        async with AfcService(telefono) as afc:
            quante, attivo = await foto.libreria(afc)
            return await foto.copia(afc, telefono.udid, cartella, criterio, data_nel_nome, modificate,
                                    avanzamento, esito, lambda n: stato(t("Leggo l'elenco di foto e video: {}...", n)),
                                    (lambda file, byte: nota(file, byte, quante, attivo)) if nota else None)
    finally:
        await telefono.close()


def _lati_jpeg(dati):
    """(larghezza, altezza) di un JPEG, oppure None."""
    i = 2
    while dati[:2] == b"\xff\xd8" and i + 9 < len(dati) and dati[i] == 0xFF:
        segno, lungo = dati[i + 1], int.from_bytes(dati[i + 2:i + 4], "big")
        if 0xC0 <= segno <= 0xCF and segno not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(dati[i + 7:i + 9], "big"), int.from_bytes(dati[i + 5:i + 7], "big")
        i += 2 + lungo
    return None


async def _struttura(afc, righe):
    """Per i dettagli tecnici: dove il telefono tiene le copie leggere delle foto rimaste su iCloud. Raccoglie solo
    nomi di cartelle di sistema, tipi di file, pesi e misure; nessuna immagine viene salvata."""
    letti = 0

    async def campione(cartella, nomi=False):
        nonlocal letti
        voci, pezzi = await foto._voci(afc, cartella), []
        for nome in voci[:8]:
            file, tipo = posixpath.join(cartella, nome), posixpath.splitext(nome)[1].lower() or "(senza estensione)"
            etichetta = nome if nomi else tipo
            try:
                st = await afc.stat(file)
                if st.get("st_ifmt") == "S_IFDIR":
                    pezzi.append(f"{etichetta}/ [{len(await foto._voci(afc, file))} voci]")
                    continue
                extra = ""
                if tipo in (".jpg", ".jpeg") and st["st_size"] < (4 << 20) and letti < 4:
                    letti += 1
                    contenuto = await afc.get_file_contents(file)
                    data = "sì" if re.search(rb"\d{4}:\d\d:\d\d \d\d:\d\d:\d\d", contenuto) else "no"
                    extra = f" {_lati_jpeg(contenuto)} data nel file: {data}"
                pezzi.append(f"{etichetta}={st['st_size']}{extra}")
            except (ex.AfcException, OSError, ValueError, KeyError):
                pezzi.append(f"{etichetta}=?")
        righe.append(f"{cartella}: {len(voci)} voci: " + "; ".join(pezzi))
        return voci

    await campione("/PhotoData/CPL", True)
    await campione("/PhotoData/CPL/storage", True)
    deposito = "/PhotoData/CPL/storage/filecache"
    for gruppo in (await campione(deposito, True))[:2]:
        await campione(posixpath.join(deposito, gruppo))
    await campione("/PhotoData/Thumbnails", True)
    miniature = "/PhotoData/Thumbnails/V2/PhotoData/CPLAssets"
    for gruppo in (await foto._voci(afc, miniature))[:1]:
        for elemento in (await foto._voci(afc, posixpath.join(miniature, gruppo)))[:1]:
            await campione(posixpath.join(miniature, gruppo, elemento), True)


async def memoria(stato):
    """Quanto c'è davvero nel telefono: i numeri che comunica al computer e le foto e i video presenti."""
    telefono = await collega()
    try:
        dati = {"nome": await telefono.get_value(key="DeviceName"), "ios": await telefono.get_value(key="ProductVersion"),
                "modello": await telefono.get_value(key="ProductType"), "grezzi": {}, "aree": {}, "struttura": []}
        try:
            grezzi = await telefono.get_value("com.apple.disk_usage")
            dati["grezzi"] = {k: v for k, v in grezzi.items() if isinstance(v, int) and not isinstance(v, bool)}
        except Exception:
            pass  # i numeri del disco sono utili ma non indispensabili
        stato(t("Leggo l'elenco di foto e video..."))
        async with AfcService(telefono) as afc:
            dati["libreria"], dati["icloud_attivo"] = await foto.libreria(afc)
            presenti = await foto.elenca(afc, True, lambda n: stato(t("Leggo l'elenco di foto e video: {}...", n)))
            for file, st, _nome, _album in presenti:
                area = "modificate" if "/Mutations/" in file else "icloud" if "/CPLAssets/" in file else "rullino"
                quanti, byte = dati["aree"].get(area, (0, 0))
                dati["aree"][area] = (quanti + 1, byte + st["st_size"])
            await _struttura(afc, dati["struttura"])
        return dati
    finally:
        await telefono.close()


def _passeggero(e, cartella):
    """True se l'errore può dipendere da standby, cavo staccato o telefono bloccato, e quindi vale la pena aspettare."""
    if isinstance(e, (ex.MuxException, ex.ConnectionTerminatedError, ex.NoDeviceConnectedError, ex.DeviceNotFoundError,
                      ex.PasswordRequiredError, ConnectionError, TimeoutError)):
        return True
    if isinstance(e, ex.AfcException) or not isinstance(e, OSError):
        return False
    # disco esterno sparito o non ancora pronto (codici di Windows: periferica non pronta, non collegata...)
    return getattr(e, "winerror", None) in (21, 31, 55, 433, 1167) or not Path(cartella).is_dir()


async def _sorveglia(operazione, segnali, passo, salto, attesa):
    """Esegue `operazione`. Se il computer è andato in standby e poi la copia resta ferma, la chiude con un errore."""
    compito = asyncio.ensure_future(operazione)
    prima, risveglio = time.time(), None
    try:
        while not (await asyncio.wait({compito}, timeout=passo))[0]:
            ora = time.time()
            if ora - prima > salto:
                risveglio = ora
            prima = ora
            if risveglio and segnali["ultimo"] > risveglio:
                risveglio = None  # la copia è andata avanti da sola
            if risveglio and ora - risveglio > attesa:
                raise ex.ConnectionTerminatedError()
        return compito.result()
    finally:
        if not compito.done():
            compito.cancel()
            await asyncio.gather(compito, return_exceptions=True)


async def con_ripresa(crea, cartella, avanzamento, stato, tentativi=10, passo=3, salto=60, attesa=120, pazienza=300):
    """Esegue `crea(avanzamento)` e, se il collegamento cade a copia iniziata (per esempio per lo standby), aspetta che
    iPhone e disco tornino e la rilancia. `pazienza` è il numero di controlli, uno ogni `passo` secondi."""
    segnali = {"ultimo": 0.0}

    def avanza(*a):
        segnali["ultimo"] = time.time()
        avanzamento(*a)

    controlli = pazienza
    while True:
        segnali["ultimo"] = 0.0
        try:
            return await _sorveglia(crea(avanza), segnali, passo, salto, attesa)
        except Exception as e:
            partita = segnali["ultimo"] > 0
            if partita:
                tentativi -= 1
                controlli = pazienza
            # senza progressi al primo colpo è un problema da mostrare subito, non un'interruzione
            if not _passeggero(e, cartella) or tentativi <= 0 or (not partita and controlli == pazienza):
                raise
            errore = e
        stato(t("Collegamento interrotto. Sblocca l'iPhone e lascialo collegato: riparto da solo..."))
        while True:
            controlli -= 1
            if controlli <= 0:
                raise errore
            await asyncio.sleep(passo)
            if Path(cartella).is_dir() and await presente():
                break


def sbloccabile(e):
    """True se basta che la persona sblocchi il telefono o tocchi «Autorizza»: conviene riprovare da soli."""
    return isinstance(e, (ex.PasswordRequiredError, ex.PasscodeRequiredError, ex.PairingDialogResponsePendingError))


def trova_backup(cartella):
    """Backup completi presenti nella cartella scelta (o la cartella stessa, se è un backup)."""
    base = Path(cartella)
    try:
        dentro = sorted(p for p in base.iterdir() if p.is_dir())
    except OSError:
        dentro = []
    return [c for c in [base, *dentro] if (c / "Manifest.db").is_file()]


def cartella_apple():
    """Dove Dispositivi Apple e iTunes cercano i backup."""
    nuova = Path.home() / "Apple" / "MobileSync" / "Backup"
    vecchia = Path(os.environ.get("APPDATA", Path.home())) / "Apple Computer" / "MobileSync" / "Backup"
    if vecchia.is_dir() and not nuova.is_dir():
        if dallo_store():  # da qui la cartella di iTunes non si può scrivere: Windows la devia
            raise Avviso(t("Per il ripristino serve l'app «Dispositivi Apple» del Microsoft Store: installala, "
                           "aprila una volta con l'iPhone collegato e riprova."))
        return vecchia
    return nuova


async def prepara_ripristino(backup, avanzamento):
    """Copia un backup dove lo vedono Dispositivi Apple e iTunes, senza mai sostituirne uno già presente."""
    await asyncio.to_thread(controlla, backup)
    destinazione = cartella_apple() / backup.name
    if destinazione.exists():
        if destinazione.resolve() == backup.resolve():
            return destinazione
        raise Avviso(t("In «Dispositivi Apple» c'è già un backup di questo iPhone e non lo sostituisco. "
                       "Se non ti serve, rinomina o sposta questa cartella e riprova:\n{}", destinazione))
    file = [f for f in backup.rglob("*") if f.is_file()]
    totale = sum(f.stat().st_size for f in file)
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(destinazione.parent).free < totale + GB:
        raise foto.SpazioInsufficiente(totale + GB)
    provvisoria = destinazione.with_name(destinazione.name + ".in-corso")
    shutil.rmtree(provvisoria, ignore_errors=True)
    fatti = 0
    try:
        for f in file:
            arrivo = provvisoria / f.relative_to(backup)
            arrivo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, arrivo)
            fatti += f.stat().st_size
            avanzamento(100 * fatti / max(totale, 1))
            await asyncio.sleep(0)  # permette di interrompere
        provvisoria.rename(destinazione)
    finally:
        shutil.rmtree(provvisoria, ignore_errors=True)
    return destinazione


def dallo_store():
    """True se il programma è installato dal Microsoft Store."""
    if sys.platform != "win32":
        return False
    lunghezza = ctypes.c_uint32(0)
    return ctypes.windll.kernel32.GetCurrentPackageFullName(ctypes.byref(lunghezza), None) != 15700


def famiglia_store():
    """Nome del pacchetto del Microsoft Store, se il programma viene da lì; altrimenti None."""
    if sys.platform != "win32":
        return None
    nucleo, lunga = ctypes.windll.kernel32, ctypes.c_uint32(0)
    if nucleo.GetCurrentPackageFamilyName(ctypes.byref(lunga), None) != 122:  # 122: serve più spazio, quindi c'è
        return None
    nome = ctypes.create_unicode_buffer(lunga.value)
    return nome.value if nucleo.GetCurrentPackageFamilyName(ctypes.byref(lunga), nome) == 0 else None


def manca_driver(e):
    return isinstance(e, ex.ConnectionFailedToUsbmuxdError)


def spazio_chiesto(e):
    """(chiesti, visti) in byte: quanto spazio libero pretende il telefono sul disco scelto e quanto ne ha trovato.
    Li ricava dal testo con cui la libreria riporta il rifiuto; None se il testo non li contiene."""
    m = re.search(r"more than (\d+) bytes free.*?host reported (\d+)", str(e), re.S)
    return (int(m[1]), int(m[2])) if m else None


def _rifiuto_per_spazio(e):
    perche = t("Il conto lo fa il telefono e può superare lo spazio occupato che mostra, perché i file doppi "
               "li conta ogni volta per intero.")
    numeri = spazio_chiesto(e)
    if not numeri:
        return t("L'iPhone ha rifiutato il backup: secondo il suo conto sul disco scelto non c'è abbastanza spazio. "
                 "Libera spazio o scegli un disco più capiente.") + "\n\n" + perche
    chiesti, visti = numeri
    return t("L'iPhone ha rifiutato il backup: secondo il suo conto servono almeno {} GB liberi sul disco scelto, "
             "e quelli utilizzabili sono {}. Libera spazio o scegli un disco più capiente.",
             chiesti // GB + 1, visti // GB) + "\n\n" + perche


def spiega(e):
    if isinstance(e, Avviso):
        return str(e)
    if isinstance(e, ex.NotEnoughDiskSpaceError):
        return _rifiuto_per_spazio(e)
    if isinstance(e, foto.SpazioInsufficiente):
        return t("Spazio insufficiente sul disco: servono circa {:.1f} GB.", e.args[0] / GB)
    if isinstance(e, ex.AfcException):
        return t("Non riesco a leggere i file dell'iPhone. Sbloccalo, lascialo collegato e riprova.")
    if isinstance(e, OSError) and e.errno == errno.ENOSPC:
        return t("Il disco è pieno.")
    if isinstance(e, TimeoutError) and not isinstance(e, ex.PyMobileDevice3Exception):
        return t("L'iPhone non risponde. Scollegalo, ricollegalo, sbloccalo e riprova.")
    if isinstance(e, PermissionError):
        return t("Non posso scrivere in questa cartella. Scegline un'altra e riprova.")
    if type(e) is ex.PyMobileDevice3Exception:  # l'iPhone ha risposto con un errore suo
        return t("L'iPhone ha rifiutato o interrotto l'operazione. Tienilo sbloccato e riprova.\n\nDettagli: {}",
                 str(e)[:300])
    casi = [
        (ex.ConnectionFailedToUsbmuxdError,
         t("Manca il driver Apple oppure è fermo. Installa «Dispositivi Apple» dal Microsoft Store, "
         "aprilo una volta con l'iPhone collegato e riprova.")),
        (ex.NoDeviceConnectedError,
         t("Nessun iPhone trovato. Sbloccalo e prova un altro cavo (che trasmetta dati) o un'altra porta USB.")),
        ((ex.PasswordRequiredError, ex.PasscodeRequiredError), t("L'iPhone è bloccato: sbloccalo e riprova.")),
        (ex.UserDeniedPairingError, t("Autorizzazione negata. Scollega, ricollega e tocca «Autorizza» sull'iPhone.")),
        ((ex.PairingError, ex.NotPairedError, ex.NotTrustedError, ex.FatalPairingError),
         t("Tocca «Autorizza» sull'iPhone, inserisci il codice e riprova.")),
        (ex.InvalidBackupError,
         t("L'iPhone non accetta il backup presente in questa cartella. Riprova: di solito al secondo tentativo "
           "lo ricostruisce da solo. Se succede ancora, scegli una cartella nuova e vuota.")),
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
