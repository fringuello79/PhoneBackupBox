# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import shutil
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QLocale, QObject, QSettings, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame,
                               QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QScrollArea,
                               QStackedWidget, QVBoxLayout, QWidget)

from . import DONATE_URL, DRIVER_URL, PRIVACY_URL, PROJECT_URL, RELEASES_URL, __version__, aggiorna, lingua, motore
from .aspetto import STILE, Barra, Principale, Scelta, Scheda, Spia, Testata
from .foto import CRITERI
from .lingua import t

ICONA = str(Path(__file__).with_name("icona.png"))
GB = motore.GB


class Lavoro(QObject):
    """Esegue un'operazione in un thread a parte, così la finestra non si blocca."""
    fine = Signal(object)
    errore = Signal(object)
    annullato = Signal()
    avanza = Signal(object)
    stato = Signal(str)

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
        self.controllo = self.verifica = self.nuova = None
        self.silenzioso = False
        self._costruisci()
        self.visto = None
        self.guardia = QTimer(self)
        self.guardia.timeout.connect(self.guarda)
        if cerca_subito:
            QTimer.singleShot(200, lambda: self.cerca(silenzioso=True))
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
            testata.setFixedHeight(76)
        alto.setContentsMargins(0, 14, 20, 0)
        alto.addStretch()
        self.b_lingua = QPushButton("English" if lingua.attuale == "it" else "Italiano")
        self.b_lingua.clicked.connect(
            lambda: self.cambia_lingua("en" if lingua.attuale == "it" else "it"))
        info = QPushButton(t("Informazioni"))
        info.clicked.connect(self.informazioni)
        for b in (self.b_lingua, info):
            b.setObjectName("testata")
            alto.addWidget(b, 0, Qt.AlignmentFlag.AlignTop)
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
        v.setContentsMargins(16, 6, 16, 0)
        v.setSpacing(2)

        scheda = Scheda()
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
        self.b_cerca = QPushButton(t("Cerca"))
        self.b_cerca.clicked.connect(lambda: self.cerca())
        s.addWidget(self.b_driver)
        s.addWidget(self.b_cerca)
        v.addWidget(scheda)

        scheda = Scheda()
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
                b.setFixedHeight(68)
            scelte.addWidget(b, 1)
        v.addLayout(scelte)

        self.pagine = QStackedWidget()
        p1, p2 = QWidget(), QWidget()
        l1, l2 = QVBoxLayout(p1), QVBoxLayout(p2)
        for l in (l1, l2):
            l.setContentsMargins(2, 2, 2, 2)
            l.setSpacing(5)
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
        l2.addWidget(self._etichetta(
            t("Dal telefono non viene cancellato nulla. I file rimasti solo su iCloud non si possono copiare da qui."),
            "nota"))
        self.pagine.addWidget(p1)
        self.pagine.addWidget(p2)
        v.addWidget(self.pagine)

        scheda = Scheda()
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
        v.setContentsMargins(18, 4, 18, 10)
        v.setSpacing(3)
        self.barra = Barra()
        self.barra.setRange(0, 1000)
        v.addWidget(self.barra)
        self.stato = self._etichetta(t("Pronto."), "stato")
        self.stato.setMinimumHeight(24)
        self.stato.setContentsMargins(7, 0, 7, 0)
        v.addWidget(self.stato)
        self.b_avvia = Principale(t("Avvia"))
        if compatta:
            self.b_avvia.setFixedHeight(52)
        self.b_avvia.clicked.connect(self.avvia)
        v.addWidget(self.b_avvia)

        piede = QHBoxLayout()
        piede.setContentsMargins(6, 0, 6, 0)
        caffe = QPushButton(t("☕ Offrimi un caffè"))
        caffe.setObjectName("caffe")
        caffe.setToolTip(t("Donazione volontaria con PayPal. Il programma resta gratuito e completo."))
        caffe.clicked.connect(lambda: self.apri(DONATE_URL))
        piede.addWidget(caffe)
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
        (self.b_foto if self.ricordi.value("modo", 0, int) else self.b_tutto).setChecked(True)
        fondo.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        fondo.setFocus()  # nessun pulsante evidenziato all'apertura
        self.setFixedWidth(690)
        self.setMinimumHeight(420)
        serve = testata.height() + sopra.sizeHint().height() + sotto.sizeHint().height() + 6
        schermo = self.screen().availableGeometry()
        self.resize(690, min(serve, schermo.height() - 44))  # 44: barra del titolo
        self.move(schermo.x() + (schermo.width() - 690) // 2,
                  schermo.y() + max(0, (schermo.height() - 44 - self.height()) // 2))

    # ---------- azioni ----------
    def apri(self, url):
        QDesktopServices.openUrl(QUrl(url))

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

    def cambia_lingua(self, codice):
        lingua.attuale = codice
        self.ricordi.setValue("lingua", codice)
        self._costruisci()
        self.occupa(False)
        if self.info:
            self.trovato(self.info)

    def chiedi(self, domanda):
        d = QMessageBox(QMessageBox.Icon.Question, "PhoneBackupBox", domanda, parent=self)
        si = d.addButton(t("Sì"), QMessageBox.ButtonRole.YesRole)
        d.addButton(t("No"), QMessageBox.ButtonRole.NoRole)
        d.exec()
        return d.clickedButton() is si

    def ripristina(self):
        d = QMessageBox(QMessageBox.Icon.Information, "PhoneBackupBox", t(
            "Il ripristino si fa con l'app ufficiale «Dispositivi Apple» (o iTunes):\n\n"
            "1. Premi «Prepara»: copio il backup dove l'app lo trova. L'originale resta dov'è.\n"
            "2. Sull'iPhone disattiva «Dov'è» e controlla che iOS non sia più vecchio di quello del backup.\n"
            "3. Apri Dispositivi Apple, scegli l'iPhone e premi «Ripristina backup».\n\n"
            "Attenzione: il ripristino sostituisce quello che c'è sul telefono."), parent=self)
        prepara = d.addButton(t("Prepara"), QMessageBox.ButtonRole.AcceptRole)
        d.addButton(t("Chiudi"), QMessageBox.ButtonRole.RejectRole)
        d.exec()
        if d.clickedButton() is prepara:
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
        self.lancia(lambda l: motore.prepara_ripristino(trovati[0], l.avanza.emit), self.preparato, True)

    def preparato(self, dove):
        self.barra.setValue(1000)
        self.stato.setText(t("Backup pronto per il ripristino."))
        self.avviso(t("Fatto. Ora apri Dispositivi Apple, scegli l'iPhone e premi «Ripristina backup»."))

    def gestisci_password(self):
        d = DialogoPassword(self, attiva=True)
        if not d.exec():
            return
        vecchia, nuova = d.vecchia.text(), "" if d.togli.isChecked() else d.nuova.text()
        # il telefono vuole una cartella d'appoggio, che resta vuota
        appoggio = tempfile.mkdtemp(prefix="phonebackupbox-")
        self.stato.setText(t("Se l'iPhone lo chiede, inserisci il codice..."))
        self.lancia(lambda l: motore.cambia_password(appoggio, vecchia, nuova), self.password_cambiata, False)

    def password_cambiata(self, attiva):
        self.info["codificato"] = attiva
        self.trovato(self.info)
        self.avviso(t("Password cambiata. Vale dal prossimo backup: quelli già fatti conservano la vecchia.") if attiva
                    else t("Password tolta. I backup già fatti conservano la loro."))

    def occupa(self, si, interrompibile=False):
        for w in (self.b_cerca, self.b_scegli, self.b_lingua, self.b_tutto, self.b_foto, self.criterio, self.data_nome,
                  self.modificate, self.b_password, self.b_ripristina, self.b_aggiorna):
            w.setEnabled(not si)
        self.codifica.setEnabled(not si and not (self.info and self.info["codificato"]))
        self.b_avvia.setEnabled(not si or interrompibile)
        self.b_avvia.ferma = interrompibile
        self.b_avvia.setText(t("Interrompi") if interrompibile else t("Avvia"))
        self.barra.attiva(si)
        self.spia.imposta(bool(self.info))

    def lancia(self, crea, fine, interrompibile):
        self.occupa(True, interrompibile)
        l = self.lavoro = Lavoro()
        l.fine.connect(lambda x: self._chiuso(lambda: fine(x)))
        l.errore.connect(lambda e: self._chiuso(lambda: self.errore(e)))
        l.annullato.connect(lambda: self._chiuso(self._annullato))
        l.avanza.connect(self.avanza)
        l.stato.connect(self.stato.setText)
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
        if self.lavoro or seriale == self.visto:
            return
        gia_noto = self.visto is None and self.info  # trovato dalla ricerca iniziale
        self.visto = seriale
        if seriale and gia_noto:
            return
        if seriale:
            self.cerca(silenzioso=True)
        elif self.info:
            self.info = None
            self.b_password.hide()
            self.nome.setText(t("Collega l'iPhone"))
            self.dettagli.setText(t("Usa il cavo e sblocca il telefono: lo riconosco da solo."))
            self.stato.setText(t("Pronto."))
            self.occupa(False)

    def _chiuso(self, poi):
        self.lavoro = None
        self.occupa(False)
        poi()

    def _annullato(self):
        self.barra.setValue(0)
        self.stato.setText(t("Interrotto: la copia non è completa. Premi Avvia per riprendere.") if self.b_foto.isChecked()
                           else t("Interrotto: la copia non è completa. Premi Avvia per ripeterla."))

    def cerca_aggiornamento(self):
        v = self.verifica = Lavoro()
        v.fine.connect(self._trovato_aggiornamento)
        v.avvia(lambda: asyncio.to_thread(aggiorna.cerca), sveglio=False)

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
        self.lancia(lambda l: asyncio.to_thread(aggiorna.scarica, self.nuova, l.avanza.emit), self.installa, False)

    def installa(self, file):
        try:
            aggiorna.installa(file)
        except OSError:
            return self.errore(aggiorna.NonRiuscito(t("Non riesco ad aprire l'aggiornamento. Riprova più tardi.")))
        self.close()

    def errore(self, e):
        if isinstance(e, aggiorna.NonRiuscito):
            self.barra.setValue(0)
            self.stato.setText(t("Non completato."))
            return self.avviso(str(e))
        self.barra.setValue(0)
        testo = motore.spiega(e)
        if self.info is None:
            self.nome.setText(t("iPhone non collegato"))
            self.dettagli.setText(testo)
            self.b_driver.setVisible(motore.manca_driver(e))
            self.stato.setText(t("Pronto."))
            return
        self.stato.setText(t("Non completato."))
        if not self.silenzioso:
            QMessageBox.warning(self, "PhoneBackupBox", testo)

    def cerca(self, silenzioso=False):
        self.silenzioso = silenzioso
        self.info = None
        self.nome.setText(t("Cerco l'iPhone..."))
        self.dettagli.setText(t("Se il telefono lo chiede, tocca «Autorizza» e inserisci il codice."))
        self.lancia(lambda l: motore.leggi_info(), self.trovato, False)

    def trovato(self, info):
        self.info, self.silenzioso = info, False
        self.b_driver.hide()
        self.nome.setText(info["nome"])
        testo = f"iOS {info['ios']}"
        if info["usati"]:
            testo += " · " + t("{:.0f} GB occupati", info["usati"] / GB)
        ultimo = self.ricordi.value("ultimo/" + info["udid"], "", str)
        testo += "\n" + (t("Ultima copia: {}", ultimo) if ultimo else t("Nessuna copia fatta finora con PhoneBackupBox"))
        self.b_password.setVisible(info["codificato"])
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
        else:
            self.barra.setValue(int(dati * 10))

    def avviso(self, testo):
        QMessageBox.information(self, "PhoneBackupBox", testo)

    def finito(self, testo, cartella):
        """Segna la data della copia e propone di aprire la cartella."""
        self.ricordi.setValue("ultimo/" + self.info["udid"], f"{datetime.now():%d/%m/%Y %H:%M}")
        self.trovato(self.info)
        self.barra.setValue(1000)
        self.stato.setText(testo.split("\n")[0])
        if self.chiedi(testo + "\n\n" + t("Apro la cartella?")):
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(cartella)))

    def avvia(self):
        if self.lavoro:
            if self.chiedi(t("Interrompo la copia in corso?")) and self.lavoro:
                self.stato.setText(t("Interrompo..."))
                self.lavoro.interrompi()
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
        modificate = self.modificate.isChecked()
        self.ricordi.setValue("modificate", modificate)
        self.ricordi.setValue("modo", int(solo_foto))
        self.ricordi.setValue("criterio", criterio)
        self.ricordi.setValue("data_nome", data_nome)
        password = None
        if not solo_foto:
            liberi, usati = shutil.disk_usage(cartella).free, info["usati"]
            if usati and liberi < usati and not self.chiedi(t(
                    "Liberi sul disco: {:.0f} GB. Occupati sull'iPhone: {:.0f} GB.\n\n"
                    "Il backup potrebbe non starci, a meno che non sia l'aggiornamento di uno già fatto. Continuo?",
                    liberi / GB, usati / GB)):
                return None
            if self.codifica.isChecked() and not info["codificato"]:
                d = DialogoPassword(self)
                if not d.exec():
                    return None
                password = d.nuova.text()
        self.barra.setValue(0)
        self.inizio, self.fatti = time.monotonic(), 0
        if solo_foto:
            self.lancia(lambda l: motore.con_ripresa(
                lambda av: motore.solo_foto(cartella, criterio, data_nome, modificate, av, l.stato.emit),
                cartella, lambda *a: l.avanza.emit(a), l.stato.emit), self.foto_finite, True)
        else:
            self.lancia(lambda l: motore.con_ripresa(
                lambda av: motore.backup_completo(cartella, password, av, l.stato.emit),
                cartella, l.avanza.emit, l.stato.emit, tentativi=4),
                        lambda x: self.backup_finito(x, bool(password)), True)

    def backup_finito(self, esito, codificato):
        dove, byte = esito
        self.info["codificato"] = self.info["codificato"] or codificato
        self.finito(t("Backup completato: {:.1f} GB in {}", byte / GB, dove), dove)

    def foto_finite(self, e):
        if not e.copiati and not e.gia_presenti and not e.errori:
            self.stato.setText(t("Pronto."))
            return self.avviso(t("Sul telefono non ci sono foto o video da copiare: gli originali potrebbero essere "
                                 "solo su iCloud."))
        testo = t("Copiati {} file nuovi ({:.1f} GB). Già presenti: {}.", e.copiati, e.byte / GB, e.gia_presenti)
        if e.errori:
            testo += " " + t("Non letti: {}.", len(e.errori)) + "\n\n" + "\n".join(e.errori[:8])
        self.finito(testo, e.cartella)

    def closeEvent(self, evento):
        if self.lavoro and self.info is not None:
            self.avvia()  # chiede se interrompere
            evento.ignore()
        else:
            evento.accept()
