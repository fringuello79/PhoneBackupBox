# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Disegna l'icona originale del programma: uno scrigno con un telefono che spunta."""
import sys
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath

app = QGuiApplication(["x", "-platform", "offscreen"])
im = QImage(512, 512, QImage.Format.Format_ARGB32)
im.fill(Qt.GlobalColor.transparent)
p = QPainter(im)
p.setRenderHint(QPainter.RenderHint.Antialiasing)
p.setPen(Qt.PenStyle.NoPen)


def r(x, y, w, h, raggio, colore):
    p.setBrush(QColor(colore))
    p.drawRoundedRect(QRectF(x, y, w, h), raggio, raggio)


r(0, 0, 512, 512, 112, "#0f766c")
r(166, 62, 180, 300, 30, "#f4fbf9")          # telefono
r(184, 84, 144, 256, 14, "#9fdcd2")
for i, c in enumerate(("#0f766c", "#ffffff", "#ffffff", "#0f766c")):
    r(202 + (i % 2) * 58, 104 + (i // 2) * 58, 48, 48, 12, c)
r(76, 250, 360, 188, 28, "#ffcf5c")          # scrigno
r(76, 250, 360, 44, 22, "#e6ac2f")
r(76, 274, 360, 20, 0, "#e6ac2f")
r(120, 250, 26, 188, 0, "#c98d17")
r(366, 250, 26, 188, 0, "#c98d17")
r(218, 268, 76, 88, 18, "#7a4f09")           # serratura
r(242, 288, 28, 28, 14, "#ffcf5c")
r(250, 306, 12, 30, 5, "#ffcf5c")
p.end()
base = Path(__file__).resolve().parents[1]
png = base / "phonebackupbox" / "icona.png"
im.save(str(png))
Image.open(png).save(base / "build" / "icona.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])

from PIL import ImageDraw  # noqa: E402
freccia = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
ImageDraw.Draw(freccia).line([(12, 12), (48, 50), (84, 12)], fill="#55676f", width=14, joint="curve")
freccia.resize((24, 16), Image.Resampling.LANCZOS).save(base / "phonebackupbox" / "freccia.png")
