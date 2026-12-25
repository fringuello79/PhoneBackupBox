# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Disegna l'icona e tutte le immagini del programma e dello Store. Disegno originale: un telefono generico
(nessun marchio né forma di un modello reale) che entra in una scatola, con la freccia del backup."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF)

BASE = Path(__file__).resolve().parents[1]
app = QGuiApplication(["x", "-platform", "offscreen"])


def disegna(lato, sfondo=True):
    im = QImage(lato, lato, QImage.Format.Format_ARGB32)
    im.fill(Qt.GlobalColor.transparent)
    p = QPainter(im)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(lato / 512, lato / 512)
    p.setPen(Qt.PenStyle.NoPen)

    def rett(x, y, w, h, raggio, colore):
        p.setBrush(QColor(colore) if isinstance(colore, str) else colore)
        p.drawRoundedRect(QRectF(x, y, w, h), raggio, raggio)

    if sfondo:
        g = QLinearGradient(0, 0, 0, 512)
        g.setColorAt(0, QColor("#14968a"))
        g.setColorAt(1, QColor("#0a564f"))
        rett(0, 0, 512, 512, 108, g)
    # interno della scatola, dietro al telefono
    p.setBrush(QColor("#a86f10"))
    p.drawPolygon(QPolygonF([QPointF(*q) for q in ((116, 280), (396, 280), (440, 330), (72, 330))]))
    # telefono
    rett(154, 40, 204, 360, 34, "#12343a")
    rett(170, 58, 172, 330, 20, "#e9fbf7")
    # freccia del backup
    p.setPen(QPen(QColor("#0f857a"), 38, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)
    f = QPainterPath(QPointF(256, 106))
    f.lineTo(256, 262)
    f.moveTo(200, 210)
    f.lineTo(256, 266)
    f.lineTo(312, 210)
    p.drawPath(f)
    p.setPen(Qt.PenStyle.NoPen)
    # davanti della scatola
    p.setBrush(QColor("#ffc94d"))
    p.drawPolygon(QPolygonF([QPointF(*q) for q in ((72, 326), (440, 326), (440, 330), (72, 330))]))
    rett(72, 322, 368, 138, 22, "#ffc94d")
    rett(72, 322, 368, 34, 17, "#ffdd8a")
    rett(204, 384, 104, 26, 13, "#a86f10")
    p.end()
    return im


def pil(lato, sfondo=True):
    im = disegna(lato * 4 if lato < 300 else lato, sfondo).convertToFormat(QImage.Format.Format_RGBA8888)
    out = Image.frombytes("RGBA", (im.width(), im.height()), bytes(im.constBits()), "raw", "RGBA", im.bytesPerLine())
    return out.resize((lato, lato), Image.Resampling.LANCZOS)


def programma():
    pil(512).save(BASE / "phonebackupbox" / "icona.png")
    pil(256).save(BASE / "build" / "icona.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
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
