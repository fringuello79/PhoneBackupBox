# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import ctypes
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from phonebackupbox import motore
from phonebackupbox.aspetto import caratteri
from phonebackupbox.finestra import Finestra
from phonebackupbox.lingua import t

_visti = set()


def _imprevisto(tipo, errore, traccia):
    """Un errore non previsto non deve passare in silenzio, ma nemmeno ripetersi all'infinito."""
    sys.__excepthook__(tipo, errore, traccia)
    testo = f"{tipo.__name__}: {errore}"[:400]
    if testo not in _visti and len(_visti) < 5:
        _visti.add(testo)
        QMessageBox.critical(None, "PhoneBackupBox", t("Errore imprevisto. Se si ripete, segnalalo:\n\n{}", testo))


def _gia_aperto():
    """True se il programma è già in funzione: in quel caso porta avanti la sua finestra."""
    if sys.platform != "win32":
        return False
    nucleo, utente = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.windll.user32
    _gia_aperto.mutex = nucleo.CreateMutexW(None, False, "Local\\PhoneBackupBox-fringuello79")  # resta fino all'uscita
    if ctypes.get_last_error() != 183:  # ERROR_ALREADY_EXISTS
        return False
    finestra = utente.FindWindowW(None, "PhoneBackupBox")
    if finestra:
        utente.ShowWindow(finestra, 9)  # la riapre se era ridotta a icona
        utente.SetForegroundWindow(finestra)
    return True


def _prova(f):
    """Verifiche automatiche sul programma finito: finestra, collegamento con l'iPhone, certificati per la rete."""
    import requests
    assert not f.windowIcon().isNull()
    try:
        asyncio.run(motore.leggi_info())
    except Exception as e:  # senza iPhone deve dare uno dei due errori previsti
        if not isinstance(e, (motore.ex.ConnectionFailedToUsbmuxdError, motore.ex.NoDeviceConnectedError)):
            raise
    try:
        requests.head("https://github.com", timeout=20)
    except requests.exceptions.SSLError:
        raise
    except requests.RequestException:
        pass  # rete assente: non è un difetto del programma


def main():
    prova = "--prova" in sys.argv
    if not prova and _gia_aperto():
        return 0
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    caratteri(app)
    f = Finestra(cerca_subito=not prova)
    f.show()
    if prova:
        app.processEvents()
        _prova(f)
        return 0
    sys.excepthook = _imprevisto
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
