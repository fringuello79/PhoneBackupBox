# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import sys

from PySide6.QtWidgets import QApplication

from phonebackupbox import motore
from phonebackupbox.aspetto import caratteri
from phonebackupbox.finestra import Finestra


def main():
    prova = "--prova" in sys.argv  # usata dalle verifiche automatiche: apre la finestra e chiude
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    caratteri(app)
    f = Finestra(cerca_subito=not prova)
    f.show()
    if prova:
        app.processEvents()
        assert not f.windowIcon().isNull()
        try:
            asyncio.run(motore.leggi_info())
        except Exception as e:  # senza iPhone deve dare uno dei due errori previsti
            if not isinstance(e, (motore.ex.ConnectionFailedToUsbmuxdError, motore.ex.NoDeviceConnectedError)):
                raise
        return 0
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
