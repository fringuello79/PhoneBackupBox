# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import shutil
import threading
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QLocale, QObject, QSettings, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication, QIcon
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame,
                               QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QPushButton, QScrollArea,
                               QStackedWidget, QVBoxLayout, QWidget)

from . import DONATE_URL, DRIVER_URL, PRIVACY_URL, PROJECT_URL, RELEASES_URL, __version__, aggiorna, lingua, motore
from .aspetto import STILE, Barra, Dono, Principale, Scelta, Scheda, Spia, Testata
from .foto import CARTELLA_RIDOTTE, CRITERI, Esito, solo_su_icloud
from .lingua import t

ICONA = str(Path(__file__).with_name("icona.png"))
GB, GIGA = motore.GB, motore.GIGA


class Lavoro(QObject):
    """Esegue un'operazione in un thread a parte, così la finestra non si blocca."""
    fine = Signal(object)
    errore = Signal(object)
    annullato = Signal()
    avanza = Signal(object)
    stato = Signal(str)
    nota = Signal(object)

    def __init__(self):
        super().__init__()
        self._loop = self._compito = None

    def avvia(self, crea, sveglio=True):
        threading.Thread(target=self._gira, args=(crea, sveglio), daemon=True).start()

    def _gira(self, crea, sveglio):
        async def principale():
            self._loop, self._compito = asyncio.get_running_loop(), asyncio.current_task()
            return await crea()

        if sveglio:  # il PC non va in sospensione durante una copia
            motore.tieni_sveglio(True)
        segnale, valore = self.fine, None
        try:
            valore = asyncio.run(principale())
        except asyncio.CancelledError:
            segnale = self.annullato
        except Exception as e:
            segnale, valore = self.errore, e
        finally:
            if sveglio:
                motore.tieni_sveglio(False)
        segnale.emit() if segnale is self.annullato else segnale.emit(valore)

    def interrompi(self):
        if self._loop and not self._loop.is_closed():
            self._loop.call_soon_threadsafe(self._compito.cancel)


class DialogoPassword(QDialog):
    """Imposta la password del backup; con `attiva`, la cambia o la toglie."""

    def __init__(self, genitore, attiva=False):
        super().__init__(genitore)
        self.setWindowTitle(t("Password del backup"))
        self.attiva = attiva
        v = QVBoxLayout(self)
        testo = QLabel(t("La password resta impostata sull'iPhone e vale anche per i backup futuri, compresi quelli "
                         "fatti con iTunes. Scrivila e conservala: senza, il backup non si può ripristinare."))
        testo.setWordWrap(True)
        testo.setMinimumWidth(430)
        v.addWidget(testo)
        self.vecchia, self.nuova, self.ripeti = QLineEdit(), QLineEdit(), QLineEdit()
        modulo = QFormLayout()
        if attiva:
            modulo.addRow(t("Password attuale"), self.vecchia)
        modulo.addRow(t("Nuova password") if attiva else t("Password"), self.nuova)
        modulo.addRow(t("Ripetila"), self.ripeti)
        v.addLayout(modulo)
        self.togli = QCheckBox(t("Togli la password: i prossimi backup non saranno criptati"))
        self.togli.toggled.connect(lambda si: (self.nuova.setEnabled(not si), self.ripeti.setEnabled(not si)))
        self.togli.setVisible(attiva)
        v.addWidget(self.togli)
        self.mostra = QCheckBox(t("Mostra quello che scrivo"))
        self.mostra.toggled.connect(self._mostra)
        v.addWidget(self.mostra)
        self._mostra(False)
        self.avviso = QLabel()
        v.addWidget(self.avviso)
        bottoni = QDialogButtonBox()
        bottoni.addButton(t("Continua"), QDialogButtonBox.ButtonRole.AcceptRole)
        bottoni.addButton(t("Annulla"), QDialogButtonBox.ButtonRole.RejectRole)
        bottoni.accepted.connect(self.conferma)
        bottoni.rejected.connect(self.reject)
        v.addWidget(bottoni)

    def _mostra(self, si):
        for campo in (self.vecchia, self.nuova, self.ripeti):
            campo.setEchoMode(QLineEdit.EchoMode.Normal if si else QLineEdit.EchoMode.Password)

    def conferma(self):
        if self.attiva and not self.vecchia.text():
            self.avviso.setText(t("Scrivi la password attuale."))
        elif self.togli.isChecked():
            self.accept()
        elif not self.nuova.text():
            self.avviso.setText(t("Scrivi una password."))
        elif self.nuova.text() != self.ripeti.text():
            self.avviso.setText(t("Le due password non coincidono."))
        else:
            self.accept()


class Finestra(QMainWindow):
    def __init__(self, cerca_subito=True):
        super().__init__()
        self.setWindowTitle("PhoneBackupBox")
        self.setWindowIcon(QIcon(ICONA))
        self.setStyleSheet(STILE)
        self.ricordi = QSettings("fringuello79", "PhoneBackupBox")
        lingua.attuale = self.ricordi.value("lingua", "", str) or (
            "it" if QLocale.system().language() == QLocale.Language.Italian else "en")
        self.info = self.lavoro = None
        self.controllo = self.verifica = self.nuova = self.percento = None
        self.attesa_sblocco = self.interrompibile = self.fermando = self.uscita = False
        self._costruisci()
        self.visto = None
        self.guardia = QTimer(self)
        self.guardia.timeout.connect(self.guarda)
        if cerca_subito:
            QTimer.singleShot(200, self.cerca)
            self.guardia.start(2500)
            if aggiorna.possibile():
                QTimer.singleShot(1500, self.cerca_aggiornamento)

    # ---------- aspetto ----------
    def _etichetta(self, testo, nome, a_capo=True):
        e = QLabel(testo)
        e.setObjectName(nome)
        e.setWordWrap(a_capo)
        e.setTextFormat(Qt.TextFormat.PlainText)  # i testi arrivano anche dal telefono
        return e

    def _costruisci(self):
        # portatili e schermi ingranditi: stessa finestra, più raccolta
        compatta = self.screen().availableGeometry().height() < 800
        fondo = QWidget()
        fondo.setObjectName("fondo")
        self.setCentralWidget(fondo)
        esterno = QVBoxLayout(fondo)
        esterno.setContentsMargins(0, 0, 0, 0)
        esterno.setSpacing(0)
        testata = Testata("PhoneBackupBox", t("Il tuo iPhone al sicuro, sul disco che scegli tu"))
        alto = QHBoxLayout(testata)
        if compatta:
            testata.setFixedHeight(88)
        alto.setContentsMargins(0, 8 if compatta else 10, 14, 0)
        alto.addStretch()
        destra, riga = QVBoxLayout(), QHBoxLayout()
        destra.setSpacing(4 if compatta else 6)
        riga.setContentsMargins(0, 0, 4, 0)
        riga.addStretch()
        self.b_lingua = QPushButton("English" if lingua.attuale == "it" else "Italiano")
        self.b_lingua.clicked.connect(
            lambda: self.cambia_lingua("en" if lingua.attuale == "it" else "it"))
        info = QPushButton(t("Informazioni"))
        info.clicked.connect(self.informazioni)
        for b in (self.b_lingua, info):
            b.setObjectName("testata")
            riga.addWidget(b)
        destra.addLayout(riga)
        self.b_dono = Dono(t("Offrimi un caffè o una recensione"))
        if compatta:
            self.b_dono.setFixedHeight(38)
        self.b_dono.clicked.connect(self.dono)
        destra.addWidget(self.b_dono, 0, Qt.AlignmentFlag.AlignRight)
        destra.addStretch()
        alto.addLayout(destra)
        esterno.addWidget(testata)
        # sugli schermi bassi scorrono solo le scelte: avanzamento e Avvia restano sempre in vista
        scorri = QScrollArea()
        scorri.setWidgetResizable(True)
        scorri.setFrameShape(QFrame.Shape.NoFrame)
        scorri.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scorri.viewport().setAutoFillBackground(False)
        sopra, sotto = QWidget(), QWidget()
        sopra.setObjectName("vuoto")
        scorri.setWidget(sopra)
        esterno.addWidget(scorri, 1)
        esterno.addWidget(sotto)
        v = QVBoxLayout(sopra)
        v.setContentsMargins(16, 2 if compatta else 6, 16, 0)
        v.setSpacing(0 if compatta else 2)

        scheda = Scheda(compatta)
        s = QHBoxLayout(scheda)
        s.setContentsMargins(12, 2 if compatta else 7, 14, 2 if compatta else 7)
        s.setSpacing(12)
        self.spia = Spia()
        s.addWidget(self.spia)
        testi = QVBoxLayout()
        testi.setSpacing(1)
        self.nome = self._etichetta(t("Collega l'iPhone"), "nome")
        self.dettagli = self._etichetta(t("Usa il cavo e sblocca il telefono: lo riconosco da solo."), "sotto")
        self.dettagli.setMinimumHeight(40)
        self.dettagli.setAlignment(Qt.AlignmentFlag.AlignTop)
        testi.addWidget(self.nome)
        testi.addWidget(self.dettagli)
        s.addLayout(testi, 1)
        self.b_driver = QPushButton(t("Scarica driver Apple"))
        self.b_driver.clicked.connect(lambda: self.apri(DRIVER_URL))
        self.b_driver.hide()
        self.b_memoria = QPushButton(t("Info memoria"))
        self.b_memoria.setToolTip(t("Quanto spazio risulta occupato sul telefono, quante foto ci sono e perché."))
        self.b_memoria.clicked.connect(self.memoria)
        self.b_memoria.hide()
        self.b_cerca = QPushButton(t("Cerca"))
        self.b_cerca.clicked.connect(lambda: self.cerca())
        s.addWidget(self.b_driver)
        s.addWidget(self.b_memoria)
        s.addWidget(self.b_cerca)
        v.addWidget(scheda)

        scheda = Scheda(compatta)
        fuori, v = v, QVBoxLayout(scheda)
        v.setContentsMargins(14, 5 if compatta else 8, 14, 4 if compatta else 8)
        v.setSpacing(3 if compatta else 5)
        fuori.addWidget(scheda)
        v.addWidget(self._etichetta("1. " + t("Cosa salvare"), "sezione"))
        scelte = QHBoxLayout()
        scelte.setSpacing(4)
        self.b_tutto = Scelta(t("Backup completo\nDati, messaggi, app e foto"), "tutto")
        self.b_foto = Scelta(t("Solo foto e video\nCopiati in cartelle ordinate"), "foto")
        for i, b in enumerate((self.b_tutto, self.b_foto)):
            b.toggled.connect(lambda si, i=i: si and self.pagine.setCurrentIndex(i))
            if compatta:
                b.setFixedHeight(62)
            scelte.addWidget(b, 1)
        v.addLayout(scelte)

        self.pagine = QStackedWidget()
        p1, p2 = QWidget(), QWidget()
        l1, l2 = QVBoxLayout(p1), QVBoxLayout(p2)
        for l in (l1, l2):
            l.setContentsMargins(2, 2, 2, 2)
            l.setSpacing(3 if compatta else 5)
        self.codifica = QCheckBox(t("Proteggi il backup con una password (lo cripta)"))
        self.codifica.setToolTip(t("Solo un backup criptato contiene anche password salvate, dati Salute e Wi-Fi."))
        self.b_password = QPushButton(t("Cambia o togli..."))
        self.b_password.clicked.connect(self.gestisci_password)
        self.b_password.hide()
        riga = QHBoxLayout()
        riga.addWidget(self.codifica, 1)
        riga.addWidget(self.b_password)
        l1.addLayout(riga)
        l1.addWidget(self._etichetta(
            t("Con Foto di iCloud attivo, le foto già su iCloud non entrano nel backup: salvale con «Solo foto e video»."),
            "nota"))
        self.b_ripristina = QPushButton(t("Come si ripristina..."))
        self.b_ripristina.clicked.connect(self.ripristina)
        l1.addStretch()
        riga = QHBoxLayout()
        riga.addWidget(QLabel(t("Ordina per")))
        self.criterio = QComboBox()
        for chiave, testo in CRITERI.items():
            self.criterio.addItem(t(testo), chiave)
        riga.addWidget(self.criterio, 1)
        l2.addLayout(riga)
        self.data_nome = QCheckBox(t("Metti data e ora di scatto davanti al nome del file"))
        l2.addWidget(self.data_nome)
        self.modificate = QCheckBox(t("Copia anche le versioni modificate nell'app Foto"))
        l2.addWidget(self.modificate)
        self.ridotte = QCheckBox(t("Copia anche le versioni ridotte delle foto rimaste su iCloud (in prova)"))
        self.ridotte.setToolTip(t("Sono le copie più piccole che il telefono tiene per mostrarti le foto: qualità più "
                                  "bassa degli originali. Finiscono in una cartella a parte."))
        l2.addWidget(self.ridotte)
        l2.addWidget(self._etichetta(
            t("Dal telefono non viene cancellato nulla. I file rimasti solo su iCloud non si possono copiare da qui."),
            "nota"))
        self.pagine.addWidget(p1)
        self.pagine.addWidget(p2)
        v.addWidget(self.pagine)

        scheda = Scheda(compatta)
        v = QVBoxLayout(scheda)
        v.setContentsMargins(14, 5 if compatta else 8, 14, 7 if compatta else 11)
        v.setSpacing(3 if compatta else 5)
        fuori.addWidget(scheda)
        fuori.addStretch()
        v.addWidget(self._etichetta("2. " + t("Dove salvare"), "sezione"))
        dove = QHBoxLayout()
        self.cartella = QLineEdit(self.ricordi.value("cartella", "", str))
        self.cartella.setReadOnly(True)
        self.cartella.setPlaceholderText(t("Scegli una cartella sul disco esterno"))
        self.b_scegli = QPushButton(t("Scegli..."))
        self.b_scegli.clicked.connect(self.scegli)
        self.b_apri = QPushButton(t("Apri"))
        self.b_apri.clicked.connect(self.apri_cartella)
        dove.addWidget(self.cartella, 1)
        dove.addWidget(self.b_scegli)
        dove.addWidget(self.b_apri)
        v.addLayout(dove)

        v = QVBoxLayout(sotto)
        v.setContentsMargins(18, 2 if compatta else 4, 18, 6 if compatta else 10)
        v.setSpacing(1 if compatta else 3)
        # avviso che compare dopo l'analisi delle foto
        self.nota = QFrame()
        self.nota.setObjectName("avviso")
        riga = QHBoxLayout(self.nota)
        riga.setContentsMargins(11, 6, 8, 6)
        self.testo_nota = self._etichetta("", "testoavviso")
        riga.addWidget(self.testo_nota, 1)
        self.b_recupera = QPushButton(t("Come recuperarle"))
        self.b_recupera.clicked.connect(self.recupero)
        riga.addWidget(self.b_recupera)
        self.nota.hide()
        bordo = QHBoxLayout()
        bordo.setContentsMargins(6, 0, 6, 3)
        bordo.addWidget(self.nota)
        v.addLayout(bordo)
        self.barra = Barra()
        self.barra.setRange(0, 1000)
        v.addWidget(self.barra)
        self.stato = self._etichetta(t("Pronto."), "stato")
        self.stato.setMinimumHeight(20 if compatta else 24)
        self.stato.setContentsMargins(7, 0, 7, 0)
        v.addWidget(self.stato)
        self.b_avvia = Principale(t("Avvia"))
        if compatta:
            self.b_avvia.setFixedHeight(48)
        self.b_avvia.clicked.connect(self.avvia)
        v.addWidget(self.b_avvia)

        piede = QHBoxLayout()
        piede.setContentsMargins(6, 0, 6, 0)
        piede.addWidget(self.b_ripristina)
        piede.addStretch()
        self.b_aggiorna = QPushButton()
        self.b_aggiorna.setObjectName("aggiorna")
        self.b_aggiorna.clicked.connect(self.aggiorna)
        self.mostra_aggiornamento()
        piede.addWidget(self.b_aggiorna)
        piede.addWidget(self._etichetta(t("versione {}", __version__), "nota", False))
        v.addLayout(piede)

        i = self.criterio.findData(self.ricordi.value("criterio", "mese", str))
        self.criterio.setCurrentIndex(max(i, 0))
        self.data_nome.setChecked(self.ricordi.value("data_nome", False, bool))
        self.modificate.setChecked(self.ricordi.value("modificate", True, bool))
        self.ridotte.setChecked(self.ricordi.value("ridotte", False, bool))
        (self.b_foto if self.ricordi.value("modo", 0, int) else self.b_tutto).setChecked(True)
        fondo.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        fondo.setFocus()  # nessun pulsante evidenziato all'apertura
        self.setFixedWidth(690)
        self.setMinimumHeight(420)
        self.scorri = scorri
        scorri.verticalScrollBar().rangeChanged.connect(lambda *_: QTimer.singleShot(0, self._adatta))
        serve = testata.height() + sopra.layout().totalHeightForWidth(690) + sotto.sizeHint().height() + 6
        schermo = self.screen().availableGeometry()
        self.resize(690, min(serve, schermo.height() - 44))  # 44: barra del titolo
        if not self.isVisible():  # al cambio di lingua resta dov'è
            self.move(schermo.x() + (schermo.width() - 690) // 2,
                      schermo.y() + max(0, (schermo.height() - 44 - self.height()) // 2))

    def _adatta(self):
        """Se un testo più lungo allunga il contenuto, la finestra cresce di quanto manca (mai oltre lo schermo)."""
        manca = self.scorri.verticalScrollBar().maximum()
        schermo = self.screen().availableGeometry()
        alta = min(self.height() + manca, schermo.height() - 44)  # 44: barra del titolo
        if manca > 0 and alta > self.height():
            self.resize(690, alta)
            if self.frameGeometry().bottom() > schermo.bottom():
                self.move(self.x(), max(schermo.y(), schermo.bottom() - self.frameGeometry().height()))

    # ---------- azioni ----------
    def apri(self, url):
        QDesktopServices.openUrl(QUrl(url))

    def dono(self):
        """Menu del pulsante col cuore: donazione oppure recensione."""
        menu = QMenu(self)
        menu.addAction(t("Offrimi un caffè con PayPal (donazione volontaria)"), lambda: self.apri(DONATE_URL))
        famiglia = motore.famiglia_store()
        if famiglia:
            menu.addAction(t("Lascia una recensione sul Microsoft Store"),
                           lambda: self.apri("ms-windows-store://review/?PFN=" + famiglia))
        else:
            menu.addAction(t("Lascia una stella su GitHub"), lambda: self.apri(PROJECT_URL))
        menu.exec(self.b_dono.mapToGlobal(self.b_dono.rect().bottomLeft()))

    def mostra_nota(self, dati):
        """Finita l'analisi delle foto: dice quante ce ne sono davvero nel telefono e quante solo su iCloud."""
        file, byte, quante, attivo = dati
        mancano = solo_su_icloud(quante, file, attivo)
        if mancano:
            self.testo_nota.setText(t(
                "Nel telefono ci sono solo {} file originali ({:.1f} GB), e li copio tutti. Le altre foto e video, "
                "circa {}, non sono nel telefono: stanno su iCloud e dal cavo non si possono copiare.",
                file, byte / GIGA, mancano))
        else:
            self.testo_nota.setText(t("Nel telefono ci sono {} foto e video ({:.1f} GB): li copio tutti.",
                                      file, byte / GIGA))
        self.b_recupera.setVisible(bool(mancano))
        self.nota.show()

    def recupero(self):
        if self._mostra(QMessageBox.Icon.Information, t(
                "Come salvare anche le foto che stanno solo su iCloud\n\n"
                "Con «Foto di iCloud» l'iPhone tiene nel telefono solo una parte delle foto. Le altre le lascia su "
                "iCloud e nel telefono ne mostra solo la miniatura. Dal cavo si copia quello che c'è davvero nel "
                "telefono. Per avere tutto ci sono tre strade, tutte ufficiali di Apple:\n\n"
                "1. Farle scaricare al telefono. Sull'iPhone: Impostazioni > il tuo nome > iCloud > Foto > «Scarica "
                "e conserva originali». Serve tanto spazio libero quanto pesano le foto, e può volerci molto. "
                "Quando ha finito, premi di nuovo Avvia qui.\n\n"
                "2. Scaricarle sul computer con «iCloud per Windows», gratis sul Microsoft Store. Accedi, attiva "
                "Foto, poi tasto destro sulla cartella «Foto di iCloud» > «Mantieni sempre su questo dispositivo». "
                "Alla fine copia la cartella sul disco esterno.\n\n"
                "3. Chiedere ad Apple una copia completa. Sul sito privacy.apple.com scegli «Richiedi una copia "
                "dei tuoi dati» e poi «Foto di iCloud». In qualche giorno Apple prepara i file da scaricare.\n\n"
                "Se ti basta una qualità più bassa c'è anche una quarta strada, in prova: spunta «Copia anche le "
                "versioni ridotte delle foto rimaste su iCloud» e premi Avvia. Sono già nel telefono.\n\n"
                "PhoneBackupBox non entra nel tuo account iCloud e non ti chiede mai la password Apple."),
                (t("Apri privacy.apple.com"), QMessageBox.ButtonRole.ActionRole),
                (t("Chiudi"), QMessageBox.ButtonRole.RejectRole)) == 0:
            self.apri("https://privacy.apple.com")

    def memoria(self):
        self.stato.setText(t("Analizzo la memoria del telefono..."))
        self.lancia(lambda l: motore.memoria(l.stato.emit), self.memoria_letta, True, annullato=t("Interrotto."))

    def memoria_letta(self, d):
        self.stato.setText(t("iPhone collegato."))
        g, aree, numeri = d["grezzi"], d["aree"], motore.spazio(d["grezzi"])
        righe = [t("Memoria di «{}»", d["nome"]), ""]
        if numeri:
            righe += [t("Capienza del telefono: {:.0f} GB", numeri[0] / GIGA),
                      t("Occupati: circa {:.0f} GB · Liberi: circa {:.0f} GB", numeri[1] / GIGA, numeri[2] / GIGA),
                      t("Cosa occupa lo spazio lo vedi sull'iPhone: Impostazioni > Generali > Spazio iPhone."), ""]
        file, byte = (sum(a[i] for nome, a in aree.items() if nome != "modificate") for i in (0, 1))
        if d["libreria"]:
            righe.append(t("Foto e video nella tua libreria: circa {}", d["libreria"]))
        righe.append(t("Originali presenti nel telefono: {} file, {:.1f} GB", file, byte / GIGA))
        for area, nome in (("rullino", t("scattati o salvati su questo telefono")),
                           ("icloud", t("scaricati da iCloud")), ("modificate", t("versioni modificate, in più"))):
            if area in aree:
                righe.append("   · " + t("{}: {} file, {:.1f} GB", nome, aree[area][0], aree[area][1] / GIGA))
        mancano = solo_su_icloud(d["libreria"], file, d["icloud_attivo"])
        if mancano:
            righe += ["", t(
                "Su questo iPhone è attivo «Foto di iCloud». Gli originali di circa {} foto e video non sono nel "
                "telefono: stanno su iCloud, e nel telefono c'è solo una versione ridotta per guardarli. Dal cavo "
                "si possono copiare solo gli originali presenti.", mancano)]
        elif d["icloud_attivo"]:
            righe += ["", t("Su questo iPhone è attivo «Foto di iCloud», ma gli originali risultano quasi tutti "
                            "nel telefono.")]
        else:
            righe += ["", t("«Foto di iCloud» non risulta attivo: le foto dovrebbero essere tutte nel telefono.")]
        tecnici = "\n".join([f"PhoneBackupBox {__version__} · {d['modello']} · iOS {d['ios']}",
                             *(f"{k}: {v}" for k, v in sorted(g.items())),
                             *(f"{k}: {v[0]} file, {v[1]} byte" for k, v in sorted(aree.items())),
                             f"libreria: {d['libreria']} · iCloud attivo: {d['icloud_attivo']}", *d["struttura"]])
        scelta = self._mostra(QMessageBox.Icon.Information, "\n".join(righe),
                              (t("Come recuperare le foto di iCloud"), QMessageBox.ButtonRole.ActionRole),
                              (t("Copia dettagli tecnici"), QMessageBox.ButtonRole.ActionRole),
                              (t("Chiudi"), QMessageBox.ButtonRole.RejectRole))
        if scelta == 0:
            self.recupero()
        elif scelta == 1:
            QGuiApplication.clipboard().setText(tecnici)
            self.stato.setText(t("Dettagli copiati: puoi incollarli dove vuoi."))

    def apri_cartella(self):
        if Path(self.cartella.text() or "?").is_dir():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.cartella.text()))

    def scegli(self):
        c = QFileDialog.getExistingDirectory(self, t("Scegli la cartella"), self.cartella.text())
        if c:
            self.cartella.setText(str(Path(c)))
            self.ricordi.setValue("cartella", self.cartella.text())

    def informazioni(self):
        QMessageBox.about(self, t("Informazioni su PhoneBackupBox"), "<br><br>".join((
            f"<b>PhoneBackupBox {__version__}</b><br>© 2026 fringuello79",
            t("Software libero con licenza GPL-3.0 o successiva, senza alcuna garanzia.")
            + f"<br><a href='{PROJECT_URL}'>{t('Codice sorgente e licenze')}</a>"
            f" · <a href='{PRIVACY_URL}'>{t('Privacy')}</a>"
            + ("" if motore.dallo_store() else f" · <a href='{RELEASES_URL}'>{t('Versioni nuove')}</a>"),
            t("Usa le librerie libere pymobiledevice3 (GPL-3.0) e Qt/PySide6 (LGPL-3.0)."),
            t("Progetto indipendente, non affiliato ad Apple Inc. né approvato da essa. "
              "iPhone, iPad, iCloud e iTunes sono marchi di Apple Inc."))))

    def _ricorda(self):
        """Salva le scelte fatte, per ritrovarle alla prossima apertura."""
        self.ricordi.setValue("modo", int(self.b_foto.isChecked()))
        self.ricordi.setValue("criterio", self.criterio.currentData())
        self.ricordi.setValue("data_nome", self.data_nome.isChecked())
        self.ricordi.setValue("modificate", self.modificate.isChecked())
        self.ricordi.setValue("ridotte", self.ridotte.isChecked())

    def cambia_lingua(self, codice):
        self._ricorda()
        protetto = self.codifica.isChecked()
        lingua.attuale = codice
        self.ricordi.setValue("lingua", codice)
        self._costruisci()
        self.codifica.setChecked(protetto)
        self.occupa(False)
        if self.info:
            self.trovato(self.info)
        else:
            self.cerca()

    def _mostra(self, icona, testo, *bottoni):
        """Messaggio a testo semplice: può contenere nomi che arrivano dal telefono. Dice quale pulsante è stato scelto."""
        d = QMessageBox(icona, "PhoneBackupBox", testo, parent=self)
        d.setTextFormat(Qt.TextFormat.PlainText)
        creati = [d.addButton(nome, ruolo) for nome, ruolo in bottoni]
        d.exec()
        return creati.index(d.clickedButton()) if d.clickedButton() in creati else -1

    def chiedi(self, domanda):
        return self._mostra(QMessageBox.Icon.Question, domanda, (t("Sì"), QMessageBox.ButtonRole.YesRole),
                            (t("No"), QMessageBox.ButtonRole.NoRole)) == 0

    def avviso(self, testo):
        self._mostra(QMessageBox.Icon.Information, testo)

    def ripristina(self):
        scelta = self._mostra(QMessageBox.Icon.Information, t(
            "Il ripristino si fa con l'app ufficiale «Dispositivi Apple» (o iTunes):\n\n"
            "1. Premi «Prepara»: copio il backup dove l'app lo trova. L'originale resta dov'è.\n"
            "2. Sull'iPhone disattiva «Dov'è» e controlla che iOS non sia più vecchio di quello del backup.\n"
            "3. Apri Dispositivi Apple, scegli l'iPhone e premi «Ripristina backup».\n\n"
            "Attenzione: il ripristino sostituisce quello che c'è sul telefono."),
            (t("Prepara"), QMessageBox.ButtonRole.AcceptRole), (t("Chiudi"), QMessageBox.ButtonRole.RejectRole))
        if scelta == 0:
            self.prepara()

    def prepara(self):
        partenza = self.cartella.text()
        trovati = motore.trova_backup(partenza) if Path(partenza or "?").is_dir() else []
        if len(trovati) != 1:
            scelta = QFileDialog.getExistingDirectory(self, t("Scegli il backup (la cartella dal nome lungo)"), partenza)
            if not scelta:
                return
            trovati = motore.trova_backup(scelta)
        if len(trovati) != 1:
            return self.avviso(t("In questa cartella non c'è un backup completo."))
        self.stato.setText(t("Preparo il backup per il ripristino..."))
        self.percento = "ripristino"
        self.lancia(lambda l: motore.prepara_ripristino(trovati[0], l.avanza.emit), self.preparato, True,
                    annullato=t("Interrotto: il backup non è stato preparato."))

    def preparato(self, dove):
        self.barra.setValue(1000)
        self.stato.setText(t("Backup pronto per il ripristino."))
        self.avviso(t("Fatto: il backup è in\n{}\n\nOra apri Dispositivi Apple, scegli l'iPhone e premi "
                      "«Ripristina backup».", dove))

    def gestisci_password(self):
        d = DialogoPassword(self, attiva=True)
        if not d.exec():
            return
        vecchia, nuova = d.vecchia.text(), "" if d.togli.isChecked() else d.nuova.text()
        self.stato.setText(t("Se l'iPhone lo chiede, inserisci il codice..."))
        self.lancia(lambda l: motore.cambia_password(vecchia, nuova), self.password_cambiata, False)

    def password_cambiata(self, attiva):
        self.info["codificato"] = attiva
        self.trovato(self.info)
        self.avviso(t("Password cambiata. Vale dal prossimo backup: quelli già fatti conservano la vecchia.") if attiva
                    else t("Password tolta. I backup già fatti conservano la loro."))

    def occupa(self, si, interrompibile=False):
        for w in (self.b_cerca, self.b_scegli, self.b_lingua, self.b_tutto, self.b_foto, self.criterio, self.data_nome,
                  self.modificate, self.ridotte, self.b_password, self.b_ripristina, self.b_aggiorna, self.b_memoria):
            w.setEnabled(not si)
        self.codifica.setEnabled(not si and not (self.info and self.info["codificato"]))
        self.b_avvia.setEnabled(not si or interrompibile)
        self.b_avvia.ferma = interrompibile
        self.b_avvia.setText(t("Interrompi") if interrompibile else t("Avvia"))
        self.barra.attiva(si)
        self.spia.imposta(bool(self.info))

    def lancia(self, crea, fine, interrompibile, errore=None, annullato=None):
        self.interrompibile, self.fermando = interrompibile, False
        self.occupa(True, interrompibile)
        l = self.lavoro = Lavoro()
        l.fine.connect(lambda x: self._chiuso(lambda: fine(x)))
        l.errore.connect(lambda e: self._chiuso(lambda: (errore or self.errore)(e)))
        l.annullato.connect(lambda: self._chiuso(lambda: self._annullato(annullato)))
        l.avanza.connect(self.avanza)
        l.stato.connect(self.stato.setText)
        l.nota.connect(self.mostra_nota)
        l.avvia(lambda: crea(l))

    def guarda(self):
        """Ogni pochi secondi controlla se un iPhone è stato collegato o staccato."""
        if self.lavoro or self.controllo:
            return
        c = self.controllo = Lavoro()
        c.fine.connect(self._visto)
        c.errore.connect(lambda e: self._visto(None))
        c.avvia(motore.presente, sveglio=False)

    def _visto(self, seriale):
        self.controllo = None
        if self.lavoro:
            return
        if seriale == self.visto:
            if seriale and self.info is None and self.attesa_sblocco:
                self._riprova()
            return
        gia_noto = self.visto is None and self.info  # trovato dalla ricerca iniziale
        self.visto = seriale
        if seriale and gia_noto:
            return
        if seriale:
            self.cerca()
        elif self.info:
            self.info = None
            self.b_password.hide()
            self.b_memoria.hide()
            self.nota.hide()
            self.codifica.setChecked(False)
            self.codifica.setText(t("Proteggi il backup con una password (lo cripta)"))
            self.nome.setText(t("Collega l'iPhone"))
            self.dettagli.setText(t("Usa il cavo e sblocca il telefono: lo riconosco da solo."))
            self.stato.setText(t("Pronto."))
            self.occupa(False)

    def _riprova(self):
        """Il telefono c'è ma è bloccato o aspetta «Autorizza»: riprova senza toccare la finestra."""
        c = self.controllo = Lavoro()
        c.fine.connect(lambda info: self._riprovato(info, None))
        c.errore.connect(lambda e: self._riprovato(None, e))
        c.avvia(motore.leggi_info, sveglio=False)

    def _riprovato(self, info, e):
        self.controllo = None
        if self.lavoro or self.info is not None:
            return
        self.trovato(info) if info else self.non_collegato(e)

    def _chiuso(self, poi):
        self.lavoro = self.percento = None
        self.occupa(False)
        poi()
        if self.uscita:
            self.close()

    def _annullato(self, testo=None):
        self.barra.setValue(0)
        self.stato.setText(testo or t("Interrotto: la copia non è completa. Premi Avvia per riprendere."))

    def cerca_aggiornamento(self):
        v = self.verifica = Lavoro()
        v.fine.connect(self._trovato_aggiornamento)
        v.avvia(lambda: asyncio.to_thread(lambda: (aggiorna.pulisci(), aggiorna.cerca())[1]), sveglio=False)

    def _trovato_aggiornamento(self, nuova):
        self.nuova = nuova
        self.mostra_aggiornamento()

    def mostra_aggiornamento(self):
        self.b_aggiorna.setVisible(bool(self.nuova))
        if self.nuova:
            self.b_aggiorna.setText(t("Aggiorna alla {}", self.nuova["versione"]))

    def aggiorna(self):
        if self.lavoro or not self.chiedi(t(
                "Installo la versione {}? Il programma si chiude e si riapre da solo. I tuoi backup non vengono toccati.",
                self.nuova["versione"])) or self.lavoro:
            return
        self.stato.setText(t("Scarico l'aggiornamento..."))
        self.percento = "aggiornamento"
        self.lancia(lambda l: asyncio.to_thread(aggiorna.scarica, self.nuova, l.avanza.emit), self.installa, False)

    def installa(self, file):
        try:
            aggiorna.installa(file)
        except OSError:
            return self.errore(aggiorna.NonRiuscito(t("Non riesco ad aprire l'aggiornamento. Riprova più tardi.")))
        self.close()

    def errore(self, e):
        """Un'operazione non è riuscita: lo dice con un messaggio."""
        self.barra.setValue(0)
        self.stato.setText(t("Non completato."))
        self._mostra(QMessageBox.Icon.Warning, str(e) if isinstance(e, aggiorna.NonRiuscito) else motore.spiega(e))

    def non_collegato(self, e):
        """La ricerca dell'iPhone non è riuscita: lo spiega nel riquadro in alto, senza finestre."""
        self.info = None
        self.nome.setText(t("iPhone non collegato"))
        self.dettagli.setText(motore.spiega(e))
        self.b_driver.setVisible(motore.manca_driver(e))
        self.b_memoria.hide()
        self.stato.setText(t("Pronto."))
        self.attesa_sblocco = motore.sbloccabile(e)
        self.spia.imposta(False)

    def cerca(self):
        self.info, self.attesa_sblocco = None, False
        self.nome.setText(t("Cerco l'iPhone..."))
        self.dettagli.setText(t("Se il telefono lo chiede, tocca «Autorizza» e inserisci il codice."))
        self.lancia(lambda l: motore.leggi_info(), self.trovato, False, errore=self.non_collegato)

    def trovato(self, info):
        self.info, self.attesa_sblocco = info, False
        self.b_driver.hide()
        self.nome.setText(info["nome"])
        testo = f"iOS {info['ios']}"
        if info["usati"]:
            testo += " · " + t("circa {:.0f} GB occupati su {:.0f}", info["usati"] / GIGA, info["totale"] / GIGA)
        ultimo = self.ricordi.value("ultimo/" + info["udid"], "", str)
        testo += "\n" + (t("Ultima copia: {}", ultimo) if ultimo else t("Nessuna copia fatta finora con PhoneBackupBox"))
        self.b_password.setVisible(info["codificato"])
        self.b_memoria.show()
        if info["codificato"]:
            self.codifica.setChecked(True)
            self.codifica.setText(t("Backup criptato con la password già impostata sull'iPhone"))
        else:
            self.codifica.setText(t("Proteggi il backup con una password (lo cripta)"))
        self.dettagli.setText(testo)
        self.occupa(False)
        self.stato.setText(t("iPhone collegato."))

    def avanza(self, dati):
        if isinstance(dati, tuple):
            fatti, totale, n, quanti = dati
            if fatti < self.fatti:  # ripartita dopo un'interruzione: la stima ricomincia
                self.inizio = time.monotonic()
            self.fatti = fatti
            self.barra.setValue(int(1000 * fatti / totale) if totale else 1000)
            trascorsi = time.monotonic() - self.inizio
            testo = t("File {} di {} · {:.1f} di {:.1f} GB", n, quanti, fatti / GB, totale / GB)
            if trascorsi > 8 and fatti:
                resta = trascorsi * (totale - fatti) / fatti
                testo += " · " + (t("circa {:.0f} min", resta / 60) if resta > 90 else t("quasi finito"))
            self.stato.setText(testo)
        elif dati > 0:  # percentuale; all'inizio l'iPhone può mandare valori negativi
            self.barra.setValue(int(min(dati, 100) * 10))
            testo = {"backup": t("Backup in corso: {:.0f}%", dati),
                     "ripristino": t("Preparo il backup per il ripristino: {:.0f}%", dati),
                     "aggiornamento": t("Scarico l'aggiornamento: {:.0f}%", dati)}.get(self.percento)
            if testo:
                self.stato.setText(testo)

    def finito(self, testo, cartella):
        """Segna la data della copia e propone di aprire la cartella."""
        self.ricordi.setValue("ultimo/" + self.info["udid"], f"{datetime.now():%d/%m/%Y %H:%M}")
        self.trovato(self.info)
        self.barra.setValue(1000)
        self.stato.setText(testo.split("\n")[0])
        if self.chiedi(testo + "\n\n" + t("Apro la cartella?")):
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(cartella)))

    def _interrompi(self):
        """Chiede conferma e ferma l'operazione in corso. True se l'ha fermata."""
        if self.chiedi(t("Interrompo la copia in corso?")) and self.lavoro:
            self.fermando = True
            self.stato.setText(t("Interrompo..."))
            self.lavoro.interrompi()
            return True
        return False

    def avvia(self):
        if self.lavoro:
            self._interrompi()
            return
        cartella, info = self.cartella.text(), self.info
        if not info:
            return self.avviso(t("Prima collega l'iPhone e sbloccalo."))
        if not cartella or not Path(cartella).is_dir():
            return self.avviso(t("Scegli una cartella su un disco collegato."))
        if motore.tipo_disco(cartella) in ("FAT", "FAT32"):
            return self.avviso(t("Il disco è in FAT32 e non accetta file oltre 4 GB, come i video lunghi. "
                               "Usa un disco NTFS o exFAT."))
        solo_foto, criterio, data_nome = self.b_foto.isChecked(), self.criterio.currentData(), self.data_nome.isChecked()
        modificate, ridotte = self.modificate.isChecked(), self.ridotte.isChecked()
        self._ricorda()
        password = None
        if not solo_foto:
            liberi, usati = shutil.disk_usage(cartella).free, info["usati"]
            if usati and liberi < usati and not self.chiedi(t(
                    "Liberi sul disco: {:.0f} GB. Occupati sull'iPhone: {:.0f} GB.\n\n"
                    "Il backup potrebbe non starci, a meno che non sia l'aggiornamento di uno già fatto. Continuo?",
                    liberi / GB, usati / GIGA)):
                return None
            if self.codifica.isChecked() and not info["codificato"]:
                d = DialogoPassword(self)
                if not d.exec():
                    return None
                password = d.nuova.text()
        self.barra.setValue(0)
        self.nota.hide()
        self.inizio, self.fatti = time.monotonic(), 0
        if solo_foto:
            conto = Esito()  # resta lo stesso se la copia riparte dopo un'interruzione
            self.lancia(lambda l: motore.con_ripresa(
                lambda av: motore.solo_foto(cartella, criterio, data_nome, modificate, av, l.stato.emit, conto,
                                            lambda *dati: l.nota.emit(dati), ridotte),
                cartella, lambda *a: l.avanza.emit(a), l.stato.emit), self.foto_finite, True)
        else:
            self.percento = "backup"
            # attesa più lunga: l'iPhone prepara il backup anche per minuti senza mandare nulla
            self.lancia(lambda l: motore.con_ripresa(
                lambda av: motore.backup_completo(cartella, password, av, l.stato.emit),
                cartella, l.avanza.emit, l.stato.emit, tentativi=4, attesa=300),
                        lambda x: self.backup_finito(x, bool(password)), True,
                        annullato=t("Interrotto: la copia non è completa. Premi Avvia per ripeterla."))

    def backup_finito(self, esito, codificato):
        dove, byte = esito
        self.info["codificato"] = self.info["codificato"] or codificato
        self.finito(t("Backup completato: {:.1f} GB in {}", byte / GB, dove), dove)

    def foto_finite(self, e):
        if not e.copiati and not e.gia_presenti and not e.errori:
            self.stato.setText(t("Pronto."))
            return self.avviso(t("Sul telefono non ci sono foto o video da copiare: gli originali potrebbero essere "
                                 "solo su iCloud. Premi «Come recuperarle» per sapere come averli."))
        testo = t("Copiati {} file nuovi ({:.1f} GB). Già presenti: {}.", e.copiati, e.byte / GB, e.gia_presenti)
        if e.ridotte:
            testo += "\n" + t("Di questi, {} sono versioni ridotte di foto rimaste su iCloud: le trovi nella cartella "
                              "«{}».", e.ridotte, CARTELLA_RIDOTTE)
        if e.errori:
            testo += " " + t("Non letti: {}.", len(e.errori)) + "\n\n" + "\n".join(e.errori[:8])
        self.finito(testo, e.cartella)

    def closeEvent(self, evento):
        # una copia in corso va prima fermata; se non si ferma, il secondo tentativo chiude comunque
        if self.lavoro and self.interrompibile and not self.fermando:
            self.uscita = self._interrompi()
            evento.ignore()
        else:
            evento.accept()
