# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Disegna l'icona e tutte le immagini del programma e dello Store. Disegno originale: un telefono generico
(nessun marchio né forma di un modello reale) che entra in una scatola, con la freccia del backup."""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF, QRadialGradient)

BASE = Path(__file__).resolve().parents[1]
app = QGuiApplication(["x", "-platform", "offscreen"])


def strato(lato, disegno):
    """Esegue `disegno(p)` su un foglio trasparente con coordinate 0-512."""
    im = QImage(lato, lato, QImage.Format.Format_ARGB32)
    im.fill(Qt.GlobalColor.transparent)
    p = QPainter(im)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(lato / 512, lato / 512)
    p.setPen(Qt.PenStyle.NoPen)
    disegno(p)
    p.end()
    im = im.convertToFormat(QImage.Format.Format_RGBA8888)
    return Image.frombytes("RGBA", (lato, lato), bytes(im.constBits()), "raw", "RGBA", im.bytesPerLine())


def ombra(forma, sfoca, giu, forza):
    """Ombra morbida di una forma."""
    lato = forma.width
    alfa = forma.getchannel("A").filter(ImageFilter.GaussianBlur(sfoca * lato / 512)).point(lambda v: int(v * forza))
    im = Image.new("RGBA", forma.size, (0, 0, 0, 0))
    im.paste(Image.merge("RGBA", [Image.new("L", forma.size, c) for c in (2, 28, 30)] + [alfa]),
             (0, round(giu * lato / 512)))
    return im


def sfuma(x1, y1, x2, y2, *colori):
    g = QLinearGradient(x1, y1, x2, y2)
    for posto, colore in colori:
        g.setColorAt(posto, QColor(colore) if isinstance(colore, str) else QColor(*colore))
    return g


def tondo(x, y, w, h, r):
    f = QPainterPath()
    f.addRoundedRect(QRectF(x, y, w, h), r, r)
    return f


def poligono(*punti):
    f = QPainterPath()
    f.addPolygon(QPolygonF([QPointF(*q) for q in punti]))
    f.closeSubpath()
    return f


def disegna(lato, sfondo=True, piccola=False):
    """L'icona come immagine PIL. `piccola` toglie i dettagli che sotto i 48 punti diventano confusi."""
    foglio = Image.new("RGBA", (lato, lato), (0, 0, 0, 0))
    quadro = tondo(8, 8, 496, 496, 112)

    def metti(disegno, ombre=()):
        livello = strato(lato, disegno)
        for o in ombre:
            foglio.alpha_composite(ombra(livello, *o))
        foglio.alpha_composite(livello)

    def base(p):
        p.fillPath(quadro, sfuma(60, 0, 450, 512, (0, "#25b3a2"), (0.5, "#0d7a70"), (1, "#053f3c")))
        p.setClipPath(quadro)
        luce = QRadialGradient(QPointF(170, 90), 380)
        luce.setColorAt(0, QColor(190, 255, 240, 150))
        luce.setColorAt(1, QColor(190, 255, 240, 0))
        p.fillPath(quadro, luce)

    if sfondo:
        metti(base)

    # scatola: interno e fianchi, dietro al telefono
    def interno(p):
        p.fillPath(poligono((112, 288), (400, 288), (452, 336), (60, 336)),
                   sfuma(0, 288, 0, 336, (0, "#4a2c06"), (1, "#8a5a12")))
        p.fillPath(poligono((112, 288), (400, 288), (404, 294), (108, 294)), QColor("#d99a2b"))

    metti(interno, () if piccola else ((16, 10, 0.55),))

    # telefono: cornice di metallo, vetro e schermo
    def telefono(p):
        if not piccola:
            p.translate(256, 300)
            p.rotate(-6)
            p.translate(-256, -300)
            for y, h in ((120, 26), (160, 46)):  # tasti laterali
                p.fillPath(tondo(147, y, 9, h, 4), sfuma(147, 0, 156, 0, (0, "#5d6b70"), (1, "#dfe7ea")))
        x, y, w, h = (150, 34, 212, 380) if not piccola else (138, 30, 236, 390)
        p.fillPath(tondo(x, y, w, h, 40), sfuma(x, 0, x + w, 0, (0, "#8d9a9f"), (0.05, "#f7fbfc"), (0.12, "#aab6ba"),
                                                (0.5, "#dde5e8"), (0.88, "#97a4a9"), (0.95, "#ffffff"), (1, "#6f7d82")))
        p.fillPath(tondo(x + 7, y + 7, w - 14, h - 14, 34), QColor("#0a1719"))
        schermo = tondo(x + 16, y + 16, w - 32, h - 32, 26)
        p.fillPath(schermo, sfuma(x, y, x + w, y + h, (0, "#eafff9"), (0.45, "#a5eadb"), (1, "#35b5a3")))
        p.save()
        p.setClipPath(schermo)
        if not piccola:
            for cx, cy, r, forza in ((x + 40, y + 300, 120, 70), (x + 190, y + 120, 90, 60)):
                g = QRadialGradient(QPointF(cx, cy), r)
                g.setColorAt(0, QColor(255, 255, 255, forza))
                g.setColorAt(1, QColor(255, 255, 255, 0))
                p.fillPath(schermo, g)
        p.restore()

    metti(telefono, () if piccola else ((14, 12, 0.6), (4, 3, 0.35)))

    # freccia del backup, in rilievo
    def freccia(p):
        if not piccola:
            p.translate(256, 300)
            p.rotate(-6)
            p.translate(-256, -300)
        largo, alto, ala = (38, 90, 56) if not piccola else (58, 84, 72)
        f = QPainterPath(QPointF(256, alto + largo / 2))
        f.lineTo(256, 262)
        f.moveTo(256 - ala, 268 - ala)
        f.lineTo(256, 268)
        f.lineTo(256 + ala, 268 - ala)
        penna = QPen(QBrush(sfuma(0, alto, 0, 290, (0, "#17a493"), (1, "#065a53"))), largo, Qt.PenStyle.SolidLine,
                     Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        p.strokePath(f, penna)
        if not piccola:
            p.translate(-7, -5)
            luce = QPainterPath(QPointF(256, alto + largo / 2))
            luce.lineTo(256, 226)
            p.strokePath(luce, QPen(QColor(255, 255, 255, 85), 7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))

    metti(freccia, () if piccola else ((5, 5, 0.45),))

    # riflesso del vetro
    def vetro(p):
        p.translate(256, 300)
        p.rotate(-6)
        p.translate(-256, -300)
        p.setClipPath(tondo(166, 50, 180, 348, 26))
        p.fillPath(poligono((166, 50), (300, 50), (166, 300)),
                   sfuma(166, 50, 250, 210, (0, (255, 255, 255, 190)), (1, (255, 255, 255, 25))))
        p.fillPath(poligono((322, 50), (346, 50), (346, 76), (196, 398), (166, 398), (166, 385)),
                   QColor(255, 255, 255, 34))

    if not piccola:
        metti(vetro)

    # davanti della scatola
    def davanti(p):
        viso = QPainterPath(QPointF(60, 334))
        viso.lineTo(452, 334)
        viso.lineTo(438, 446)
        viso.quadTo(435, 466, 414, 466)
        viso.lineTo(98, 466)
        viso.quadTo(77, 466, 74, 446)
        viso.closeSubpath()
        p.fillPath(viso, sfuma(0, 334, 0, 466, (0, "#ffd873"), (0.45, "#f8b936"), (1, "#c97c10")))
        p.save()
        p.setClipPath(viso)
        if not piccola:
            p.fillPath(viso, sfuma(60, 0, 452, 0, (0, (110, 60, 0, 90)), (0.12, (110, 60, 0, 0)),
                                   (0.88, (110, 60, 0, 0)), (1, (110, 60, 0, 110))))
            riflesso = QPainterPath(QPointF(60, 334))
            riflesso.lineTo(452, 334)
            riflesso.lineTo(452, 372)
            riflesso.cubicTo(330, 400, 190, 404, 60, 392)
            riflesso.closeSubpath()
            p.fillPath(riflesso, sfuma(0, 334, 0, 402, (0, (255, 255, 255, 120)), (1, (255, 255, 255, 20))))
        p.restore()
        # bordo
        p.fillPath(tondo(50, 322, 412, 30, 13), sfuma(0, 322, 0, 352, (0, "#fff1c4"), (0.35, "#ffd467"), (1, "#d18a1a")))
        # maniglia incassata
        if piccola:
            p.fillPath(tondo(192, 390, 128, 34, 17), QColor("#7c4a06"))
        else:
            p.fillPath(tondo(196, 392, 120, 34, 17), QColor(255, 236, 180, 170))
            p.fillPath(tondo(196, 389, 120, 34, 17), sfuma(0, 389, 0, 423, (0, "#3f2503"), (1, "#a76a12")))

    metti(davanti, () if piccola else ((12, 10, 0.55), (4, -4, 0.35)))

    if sfondo:
        def bordo(p):  # filo di luce sul contorno e riflesso in alto
            p.setClipPath(quadro)
            if not piccola:
                alto = QPainterPath(QPointF(0, 0))
                alto.lineTo(512, 0)
                alto.lineTo(512, 120)
                alto.cubicTo(360, 190, 150, 190, 0, 250)
                alto.closeSubpath()
                p.fillPath(alto, sfuma(0, 0, 0, 230, (0, (255, 255, 255, 62)), (1, (255, 255, 255, 6))))
            p.strokePath(quadro, QPen(QBrush(sfuma(0, 0, 0, 512, (0, (255, 255, 255, 170)), (0.4, (255, 255, 255, 20)),
                                                   (1, (0, 0, 0, 70)))), 7))
        metti(bordo)
        # niente fuori dagli angoli arrotondati
        maschera = strato(lato, lambda p: p.fillPath(quadro, QColor("white"))).getchannel("A")
        foglio.putalpha(ImageChops.multiply(foglio.getchannel("A"), maschera))
    return foglio


def pil(lato, sfondo=True):
    grande = max(1024, lato)
    return disegna(grande, sfondo, lato <= 40).resize((lato, lato), Image.Resampling.LANCZOS)


def programma():
    pil(512).save(BASE / "phonebackupbox" / "icona.png")
    pil(512, False).crop((40, 20, 472, 500)).save(BASE / "phonebackupbox" / "logo.png")
    spunta = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
    ImageDraw.Draw(spunta).line([(34, 74), (62, 102), (110, 44)], fill="white", width=20, joint="curve")
    spunta.resize((36, 36), Image.Resampling.LANCZOS).save(BASE / "phonebackupbox" / "spunta.png")
    misure = [pil(n) for n in (256, 128, 64, 48, 32, 24, 16)]
    misure[0].save(BASE / "build" / "icona.ico", sizes=[i.size for i in misure], append_images=misure[1:])
    freccia = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
    ImageDraw.Draw(freccia).line([(12, 12), (48, 50), (84, 12)], fill="#55676f", width=14, joint="curve")
    freccia.resize((24, 16), Image.Resampling.LANCZOS).save(BASE / "phonebackupbox" / "freccia.png")


def pacchetto(dove):
    """Immagini del pacchetto MSIX, alle varie scale di Windows."""
    dove.mkdir(parents=True, exist_ok=True)
    for scala in (100, 125, 150, 200, 400):
        def px(n):
            return round(n * scala / 100)
        for nome, n in (("StoreLogo", 50), ("Square44x44Logo", 44), ("Square150x150Logo", 150)):
            pil(px(n)).save(dove / f"{nome}.scale-{scala}.png")
        largo = Image.new("RGBA", (px(310), px(150)), (0, 0, 0, 0))
        icona = pil(px(130))
        largo.paste(icona, ((largo.width - icona.width) // 2, px(10)), icona)
        largo.save(dove / f"Wide310x150Logo.scale-{scala}.png")
    for n in (16, 24, 32, 48, 256):
        for forma in ("", "_altform-unplated", "_altform-lightunplated"):
            pil(n).save(dove / f"Square44x44Logo.targetsize-{n}{forma}.png")


if __name__ == "__main__":
    pacchetto(Path(sys.argv[1])) if len(sys.argv) > 1 else programma()
