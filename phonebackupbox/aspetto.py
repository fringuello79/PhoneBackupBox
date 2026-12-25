# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Aspetto della finestra: colori, caratteri e gli elementi disegnati a mano (testata, schede, pulsanti, barra)."""
from pathlib import Path

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, QSize, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import (QBrush, QColor, QFont, QFontDatabase, QFontMetricsF, QLinearGradient, QPainter, QPainterPath,
                           QPen, QPixmap)
from PySide6.QtWidgets import QAbstractButton, QFrame, QProgressBar, QSizePolicy, QWidget

QUI = Path(__file__).parent
TESTO, TENUE, VERDE = "#12222a", "#42555d", "#0b6f65"

STILE = """
* { font-size: 14px; color: #12222a; }
QMainWindow, QDialog, QMessageBox { background: #f1f6f5; }
QToolTip { background: #12222a; color: white; border: none; padding: 5px; }
#fondo { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f5f9f8, stop:1 #e4edeb); }
#vuoto, QScrollArea { background: transparent; }
#sotto, #nota, #stato { color: #42555d; }
#nota { font-size: 13px; }
#stato { font-weight: 600; color: #21363e; }
#avviso { background: #fff6d6; border: 1px solid #e3c463; border-radius: 9px; }
#testoavviso { color: #3a2e05; font-size: 13px; }
#sezione { font-size: 15px; font-weight: 700; color: #0b5f57; }
#nome { font-size: 17px; font-weight: 700; }
QPushButton { border: 1px solid #b9cac6; border-bottom-color: #9db3ae; border-radius: 9px; padding: 7px 14px;
  font-weight: 600; color: #1b3038;
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:0.48 #f8fbfa, stop:0.52 #edf3f2, stop:1 #e3ecea); }
QPushButton:hover { border-color: #0f857a; color: #0b5f57;
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:0.5 #f1fbf9, stop:1 #dcf1ed); }
QPushButton:pressed { background: #d3e8e4; }
QPushButton:focus { border: 2px solid #0f857a; padding: 6px 13px; }
QPushButton:disabled { color: #8b9ba0; border-color: #d3dddb; background: #edf2f1; }
QPushButton#testata { color: white; border: 1px solid rgba(255,255,255,90); font-size: 13px; padding: 5px 12px;
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,70), stop:0.5 rgba(255,255,255,34), stop:0.52 rgba(255,255,255,16), stop:1 rgba(255,255,255,26)); }
QPushButton#testata:hover { background: rgba(255,255,255,80); }
QPushButton#testata:focus { border: 2px solid white; padding: 4px 11px; }
QPushButton#testata:disabled { color: rgba(255,255,255,130); }
QPushButton#aggiorna { color: white; border: 1px solid #0a5a52;
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2bb3a4, stop:0.48 #14897d, stop:0.52 #0f7a6f, stop:1 #0b665d); }
QMenu { background: white; border: 1px solid #b3c5c1; padding: 5px; }
QMenu::item { padding: 9px 20px; border-radius: 6px; }
QMenu::item:selected { background: #d5ece8; color: #12222a; }
QLineEdit, QComboBox { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f1f5f4, stop:0.16 #ffffff, stop:1 #ffffff);
  border: 1px solid #b3c5c1; border-radius: 9px; padding: 7px 10px; selection-background-color: #0f857a; }
QLineEdit:focus, QComboBox:focus { border: 2px solid #0f857a; padding: 6px 9px; }
QComboBox { min-height: 20px; }
QComboBox::drop-down { border: none; width: 28px; }
QComboBox::down-arrow { image: url("@/freccia.png"); width: 12px; height: 8px; }
QComboBox QAbstractItemView { background: white; border: 1px solid #b3c5c1; padding: 4px; outline: none;
  selection-background-color: #d5ece8; selection-color: #12222a; }
QCheckBox { spacing: 9px; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 5px; border: 1px solid #93aaa5;
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e9f0ee, stop:0.3 #ffffff, stop:1 #ffffff); }
QCheckBox::indicator:hover { border-color: #0f857a; }
QCheckBox::indicator:focus { border: 2px solid #0f857a; width: 16px; height: 16px; }
QCheckBox::indicator:checked { border-color: #0a5a52; image: url("@/spunta.png");
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2bb3a4, stop:0.48 #14897d, stop:0.52 #0f7a6f, stop:1 #0b665d); }
QCheckBox::indicator:checked:disabled { background: #9dbdb8; border-color: #8fb0ab; }
QCheckBox:disabled { color: #6f8086; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #a9bdb9; border-radius: 3px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
""".replace("@", QUI.as_posix())


def caratteri(app):
    """Il carattere di Windows, quello che lo schermo rende meglio, con i contorni allineati ai punti."""
    presenti = set(QFontDatabase.families())
    nome = next((n for n in ("Segoe UI Variable Text", "Segoe UI", "Inter", "Noto Sans") if n in presenti), None)
    f = QFont(nome) if nome else app.font()
    f.setPixelSize(14)
    f.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    f.setStyleStrategy(QFont.StyleStrategy.PreferAntialias | QFont.StyleStrategy.PreferQuality)
    app.setFont(f)


def _sfuma(alto, basso, *colori):
    g = QLinearGradient(0, alto, 0, basso)
    for posto, colore in colori:
        g.setColorAt(posto, QColor(colore) if isinstance(colore, str) else QColor(*colore))
    return QBrush(g)


def _tondo(r, raggio):
    f = QPainterPath()
    f.addRoundedRect(r, raggio, raggio)
    return f


def _ombra(p, r, raggio, quanta=9, forza=13, giu=2):
    """Ombra morbida fatta di bordi sovrapposti: non sfoca il testo, a differenza degli effetti di Qt."""
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(quanta, 0, -1):
        p.setBrush(QColor(8, 50, 46, max(1, round(forza * (1 - i / (quanta + 1)) ** 2))))
        p.drawRoundedRect(r.adjusted(-i, -i + giu, i, i + giu), raggio + i, raggio + i)


def _lucido(p, r, raggio, colori, bordo, riflesso=70):
    """Superficie lucida: sfumatura, riflesso curvo nella metà alta e filo di luce sul bordo."""
    forma = _tondo(r, raggio)
    p.fillPath(forma, _sfuma(r.top(), r.bottom(), *colori))
    p.save()
    p.setClipPath(forma)
    m = r.top() + r.height() * 0.46
    curva = QPainterPath(r.topLeft())
    curva.lineTo(r.topRight())
    curva.lineTo(r.right(), m)
    curva.quadTo(r.center().x(), m + r.height() * 0.13, r.left(), m)
    curva.closeSubpath()
    p.fillPath(curva, _sfuma(r.top(), m, (0, (255, 255, 255, riflesso)), (1, (255, 255, 255, riflesso // 4))))
    p.restore()
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(_sfuma(r.top(), r.bottom(), (0, (255, 255, 255, 150)), (0.3, (255, 255, 255, 20)),
                         (1, (255, 255, 255, 0))), 1))
    p.drawPath(_tondo(r.adjusted(1.5, 1.5, -1.5, -1.5), raggio - 1.5))
    p.setPen(QPen(QColor(bordo), 1))
    p.drawPath(_tondo(r.adjusted(0.5, 0.5, -0.5, -0.5), raggio))


def _carattere(w, grandezza, peso=QFont.Weight.Normal):
    f = QFont(w.font())
    f.setPixelSize(grandezza)
    f.setWeight(peso)
    return f


class Testata(QWidget):
    """Fascia in alto con il logo, il nome e il riflesso."""

    def __init__(self, titolo, sotto):
        super().__init__()
        self.titolo, self.sotto = titolo, sotto
        self.logo = QPixmap(str(QUI / "logo.png"))
        self.setFixedHeight(100)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        l, a = self.width(), self.height() - 4
        g = QLinearGradient(0, 0, l, a)
        for posto, colore in ((0, "#1fa596"), (0.45, "#0c776d"), (1, "#06494a")):
            g.setColorAt(posto, QColor(colore))
        p.fillRect(QRectF(0, 0, l, a), g)
        curva = QPainterPath(QPointF(0, 0))
        curva.lineTo(l, 0)
        curva.lineTo(l, a * 0.18)
        curva.cubicTo(l * 0.62, a * 0.42, l * 0.35, a * 0.5, 0, a * 0.78)
        curva.closeSubpath()
        p.fillPath(curva, _sfuma(0, a * 0.8, (0, (255, 255, 255, 66)), (1, (255, 255, 255, 10))))
        p.fillRect(QRectF(0, a - 1, l, 1), QColor(255, 255, 255, 60))
        p.fillRect(QRectF(0, a, l, 4), _sfuma(a, a + 4, (0, (4, 50, 48, 70)), (1, (4, 50, 48, 0))))
        d = self.devicePixelRatioF()
        lato = a - 10
        logo = self.logo.scaled(round(lato * d), round(lato * d), Qt.AspectRatioMode.KeepAspectRatio,
                                Qt.TransformationMode.SmoothTransformation)
        logo.setDevicePixelRatio(d)
        p.drawPixmap(QPointF(18, 5), logo)
        f = _carattere(self, 25 if a > 70 else 22, QFont.Weight.Bold)
        for colore, giu in ((QColor(0, 45, 42, 110), 1), (QColor("white"), 0)):
            p.setPen(colore)
            p.setFont(f)
            p.drawText(QPointF(lato + 22, a * 0.42 + giu), self.titolo)
        # la frase va a capo se a destra ci sono i pulsanti
        limite = min((w.x() for w in self.findChildren(QAbstractButton) if w.isVisible()), default=l) - 14
        p.setPen(QColor("#e2fbf6"))
        p.setFont(_carattere(self, 14))
        p.drawText(QRectF(lato + 23, a * 0.42 + 6, limite - lato - 23, a * 0.58 - 6),
                   Qt.AlignmentFlag.AlignTop.value | Qt.TextFlag.TextWordWrap.value, self.sotto)


class Scheda(QFrame):
    """Riquadro bianco con ombra morbida."""
    def __init__(self, compatta=False):
        super().__init__()
        self.setObjectName("vuoto")
        self.setContentsMargins(8, 3 if compatta else 5, 8, 6 if compatta else 9)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.contentsRect())
        _ombra(p, r, 13)
        p.fillPath(_tondo(r, 13), _sfuma(r.top(), r.bottom(), (0, "#ffffff"), (1, "#f8fbfa")))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#d3dfdc"), 1))
        p.drawPath(_tondo(r.adjusted(0.5, 0.5, -0.5, -0.5), 13))


class Spia(QWidget):
    """Disegno del telefono con la spia: verde se collegato, grigia se no."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(46, 58)
        self.collegato = False

    def imposta(self, si):
        self.collegato = si
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(6, 3, 30, 52)
        _ombra(p, r, 7, 4, 30, 1)
        g = QLinearGradient(r.left(), 0, r.right(), 0)
        for posto, colore in ((0, "#7f8d92"), (0.12, "#f4f8f9"), (0.5, "#c9d3d6"), (0.88, "#f7fafb"), (1, "#74838a")):
            g.setColorAt(posto, QColor(colore))
        p.fillPath(_tondo(r, 7), g)
        p.fillPath(_tondo(r.adjusted(1.5, 1.5, -1.5, -1.5), 5.8), QColor("#0d1b1e"))
        s = r.adjusted(3, 3.5, -3, -3.5)
        colori = ((0, "#c9f7ec"), (1, "#25a394")) if self.collegato else ((0, "#e4eaec"), (1, "#a3b1b6"))
        p.fillPath(_tondo(s, 4), _sfuma(s.top(), s.bottom(), *colori))
        p.save()
        p.setClipPath(_tondo(s, 4))
        luce = QPainterPath(s.topLeft())
        luce.lineTo(s.right() - 3, s.top())
        luce.lineTo(s.left(), s.top() + 32)
        luce.closeSubpath()
        p.fillPath(luce, QColor(255, 255, 255, 105))
        p.restore()
        c = QRectF(27, 40, 16, 16)
        p.setPen(QPen(QColor("white"), 2))
        p.setBrush(_sfuma(c.top(), c.bottom(), *(((0, "#6fe08a"), (1, "#138a3d")) if self.collegato
                                                else ((0, "#c3ced2"), (1, "#7d8d93")))))
        p.drawEllipse(c)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 120))
        p.drawEllipse(QRectF(31, 42.5, 8, 4.5))


class _Animato(QAbstractButton):
    """Pulsante disegnato che si illumina gradualmente quando ci passi sopra."""

    def __init__(self, testo):
        super().__init__()
        self.luce = 0.0
        self.tastiera = False  # il contorno del fuoco serve solo a chi usa la tastiera
        self.anima = QVariantAnimation(self, duration=130)
        self.anima.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anima.valueChanged.connect(self._cambia)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setText(testo)

    def _cambia(self, v):
        self.luce = v
        self.update()

    def _verso(self, v):
        self.anima.stop()
        self.anima.setStartValue(self.luce)
        self.anima.setEndValue(v)
        self.anima.start()

    def enterEvent(self, e):
        self._verso(1.0)
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._verso(0.0)
        super().leaveEvent(e)

    def focusInEvent(self, e):
        self.tastiera = e.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason,
                                       Qt.FocusReason.ShortcutFocusReason)
        super().focusInEvent(e)

    def _fuoco(self, p, r, raggio):
        if self.tastiera and self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor("#f0a81c"), 2))
            p.drawPath(_tondo(r.adjusted(-2, -2, 2, 2), raggio + 2))


class Principale(_Animato):
    """Il pulsante grande: verde per avviare, grigio scuro per interrompere."""

    def __init__(self, testo):
        super().__init__(testo)
        self.ferma = False
        self.setFixedHeight(58)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def sizeHint(self):
        return QSize(300, 58)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(6, 3, -6, -8)
        if self.isDown():
            r.translate(0, 1)
        colori, bordo = ((0, "#2fbcab"), (0.5, "#118277"), (1, "#0a5f57")), "#074a44"
        if self.ferma:
            colori, bordo = ((0, "#6b7f88"), (0.5, "#43565f"), (1, "#2c3c44")), "#1f2d34"
        if not self.isEnabled():
            colori, bordo = ((0, "#bfd1cd"), (1, "#9fb6b1")), "#93aaa5"
        elif not self.isDown():
            _ombra(p, r, 12, 6, 34, 3)
        _lucido(p, r, 12, colori, bordo, 84 + int(40 * self.luce))
        self._fuoco(p, r, 12)
        p.setFont(_carattere(self, 17, QFont.Weight.Bold))
        # simbolo e scritta, centrati insieme
        largo = QFontMetricsF(p.font()).horizontalAdvance(self.text())
        x, c = r.center().x() - (largo + 26) / 2, r.center().y()
        for colore, giu in (((0, 40, 36, 120), 1), ((255, 255, 255, 255), 0)):
            q = QColor(*colore)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(q)
            if self.ferma:
                p.drawRoundedRect(QRectF(x, c - 6 + giu, 12, 12), 2, 2)
            else:
                f = QPainterPath(QPointF(x, c - 8 + giu))
                f.lineTo(x + 14, c + giu)
                f.lineTo(x, c + 8 + giu)
                f.closeSubpath()
                p.drawPath(f)
            p.setPen(q)
            p.drawText(QRectF(x + 26, r.top() + giu, largo + 4, r.height()), Qt.AlignmentFlag.AlignVCenter, self.text())


class Dono(_Animato):
    """Pulsante giallo con il cuore, per il caffè o la recensione."""

    def __init__(self, testo):
        super().__init__(testo)
        self.setFixedHeight(42)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def sizeHint(self):
        largo = QFontMetricsF(_carattere(self, 15, QFont.Weight.Bold)).horizontalAdvance(self.text())
        return QSize(round(largo) + 72, self.height())

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(4, 2, -4, -6)
        if self.isDown():
            r.translate(0, 1)
        else:
            _ombra(p, r, 11, 5, 44, 2)
        _lucido(p, r, 11, ((0, "#fff2c4"), (0.5, "#ffd25e"), (1, "#f0ad24")), "#a9740c", 150 + int(70 * self.luce))
        self._fuoco(p, r, 11)
        s = 21 * (1 + 0.14 * self.luce)  # il cuore si ingrandisce un po' quando ci passi sopra
        x, y = r.left() + 15 + (21 - s) / 2, r.center().y() - s / 2 + 0.5
        cuore = QPainterPath(QPointF(x + s / 2, y + s * 0.95))
        cuore.cubicTo(x - s * 0.18, y + s * 0.5, x + s * 0.1, y - s * 0.08, x + s / 2, y + s * 0.27)
        cuore.cubicTo(x + s * 0.9, y - s * 0.08, x + s * 1.18, y + s * 0.5, x + s / 2, y + s * 0.95)
        p.fillPath(cuore, _sfuma(y, y + s, (0, "#ff8795"), (0.5, "#e8324f"), (1, "#b00f2c")))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#8f0c25"), 1))
        p.drawPath(cuore)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 160))
        p.drawEllipse(QRectF(x + s * 0.2, y + s * 0.2, s * 0.22, s * 0.16))
        p.setPen(QColor("#3a2600"))
        p.setFont(_carattere(self, 15, QFont.Weight.Bold))
        p.drawText(QRectF(r.left() + 45, r.top(), r.width() - 50, r.height()), Qt.AlignmentFlag.AlignVCenter, self.text())


class Scelta(_Animato):
    """Riquadro da scegliere: simbolo, titolo e spiegazione (le due righe del testo)."""

    def __init__(self, testo, simbolo):
        super().__init__(testo)
        self.simbolo = simbolo
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setFixedHeight(80)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAccessibleName(testo.replace("\n", ". "))

    def sizeHint(self):
        return QSize(290, 80)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(0.9 if self.isChecked() else 0.45)
        r = QRectF(self.rect()).adjusted(4, 3, -4, -6)
        scelta = self.isChecked()
        _ombra(p, r, 12, 4, 30 if scelta else 16, 2)
        if scelta:
            _lucido(p, r, 12, ((0, "#23a798"), (0.5, "#0f7f74"), (1, "#0a625a")), "#074a44", 64 + int(24 * self.luce))
        else:
            _lucido(p, r, 12, ((0, "#ffffff"), (0.5, "#f7fbfa"), (1, "#e6efed")),
                    "#0f857a" if self.luce > 0.5 else "#b9cac6", 200)
        self._fuoco(p, r, 12)
        self._disegna(p, QRectF(r.left() + 14, r.center().y() - 19, 38, 38), scelta)
        titolo, _, sotto = self.text().partition("\n")
        area = QRectF(r.left() + 64, r.top(), r.width() - 64 - 30, r.height())
        p.setPen(QColor("white" if scelta else TESTO))
        p.setFont(_carattere(self, 16, QFont.Weight.Bold))
        p.drawText(area.adjusted(0, 0, 26, -area.height() / 2 - 1), Qt.AlignmentFlag.AlignBottom, titolo)
        p.setPen(QColor("#e4fbf7" if scelta else TENUE))
        f = _carattere(self, 13)
        while QFontMetricsF(f).horizontalAdvance(sotto) > area.width() + 26 and f.pixelSize() > 11:
            f.setPixelSize(f.pixelSize() - 1)
        p.setFont(f)
        p.drawText(area.adjusted(0, area.height() / 2 + 3, 28, 0), Qt.AlignmentFlag.AlignTop, sotto)
        if scelta:
            c = QRectF(r.right() - 26, r.top() + 8, 18, 18)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("white"))
            p.drawEllipse(c)
            p.setPen(QPen(QColor(VERDE), 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPolyline([QPointF(c.x() + x, c.y() + y) for x, y in ((5, 9.4), (8, 12.4), (13.2, 6.4))])

    def _disegna(self, p, r, scelta):
        """Simboli: un telefono nello scudo per il backup completo, due foto per le immagini."""
        x, y = r.left(), r.top()
        p.setPen(Qt.PenStyle.NoPen)
        if self.simbolo == "tutto":
            s = QPainterPath(QPointF(x + 19, y))
            s.cubicTo(x + 25, y + 4, x + 30, y + 5, x + 36, y + 5.5)
            s.cubicTo(x + 37, y + 22, x + 31, y + 32, x + 19, y + 38)
            s.cubicTo(x + 7, y + 32, x + 1, y + 22, x + 2, y + 5.5)
            s.cubicTo(x + 8, y + 5, x + 13, y + 4, x + 19, y)
            p.fillPath(s, _sfuma(y, y + 38, (0, "#ffe59a"), (0.5, "#fbbf3c"), (1, "#d08c17")))
            p.save()
            p.setClipPath(s)
            p.fillRect(QRectF(x, y, 19, 38), QColor(255, 255, 255, 62))
            p.restore()
            p.setPen(QPen(QColor("#a76d0c"), 1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(s)
            p.setPen(Qt.PenStyle.NoPen)
            p.fillPath(_tondo(QRectF(x + 13, y + 9, 12, 20), 2.6), QColor("#12343a"))
            p.fillPath(_tondo(QRectF(x + 14.5, y + 11, 9, 16), 1.4), _sfuma(y + 11, y + 27, (0, "#e7fff9"), (1, "#5cc9b9")))
            return
        for gradi, foto in ((-9, False), (5, True)):
            p.save()
            p.translate(x + 19, y + 20)
            p.rotate(gradi)
            q = QRectF(-17, -14, 34, 28)
            _ombra(p, q, 3, 2, 60, 1)
            p.fillPath(_tondo(q, 3), _sfuma(-14, 14, (0, "#ffffff"), (1, "#dfe8e6")))
            if foto:
                i = q.adjusted(2.5, 2.5, -2.5, -2.5)
                p.setClipPath(_tondo(i, 1.5))
                p.fillRect(i, _sfuma(i.top(), i.bottom(), (0, "#7fd0f2"), (1, "#dff5fb")))
                p.setBrush(QColor("#ffc94d"))
                p.drawEllipse(QRectF(5, -9, 7, 7))
                for punti, colore in ((((-16, 12), (-6, -4), (5, 12)), "#2b9c74"), (((-4, 12), (6, 1), (17, 12)), "#14715a")):
                    m = QPainterPath(QPointF(*punti[0]))
                    for a in punti[1:]:
                        m.lineTo(*a)
                    m.closeSubpath()
                    p.fillPath(m, QColor(colore))
                p.fillRect(QRectF(i.left(), i.top(), i.width(), i.height() * 0.4), QColor(255, 255, 255, 50))
            p.restore()


class Barra(QProgressBar):
    """Barra lucida; durante una copia un riflesso la percorre."""

    def __init__(self):
        super().__init__()
        self.setTextVisible(False)
        self.setFixedHeight(16)
        self.passo = 0.0
        self.orologio = QTimer(self, interval=40)
        self.orologio.timeout.connect(self._muovi)

    def attiva(self, si):
        self.orologio.start() if si else self.orologio.stop()
        self.update()

    def _muovi(self):
        self.passo = (self.passo + 0.016) % 1.5
        if self.value() > 0:
            self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(6.5, 1.5, -6.5, -1.5)
        raggio = r.height() / 2
        p.fillPath(_tondo(r, raggio), _sfuma(r.top(), r.bottom(), (0, "#b3c5c1"), (0.35, "#d3dfdc"), (1, "#e3ebe9")))
        p.setPen(QPen(QColor("#a3b8b3"), 1))
        p.drawPath(_tondo(r, raggio))
        parte = (self.value() - self.minimum()) / max(1, self.maximum() - self.minimum())
        if parte <= 0:
            return
        c = QRectF(r.left(), r.top(), max(r.height(), r.width() * parte), r.height())
        p.setPen(Qt.PenStyle.NoPen)
        _lucido(p, c, raggio, ((0, "#4fd3c2"), (0.5, "#149184"), (1, "#0b6c62")), "#0a5a52", 120)
        if self.orologio.isActive():
            p.setClipPath(_tondo(c, raggio))
            x = c.left() + c.width() * (self.passo - 0.25)
            g = QLinearGradient(x - 60, 0, x + 60, 0)
            for posto, alfa in ((0, 0), (0.5, 120), (1, 0)):
                g.setColorAt(posto, QColor(255, 255, 255, alfa))
            p.fillRect(c, g)
