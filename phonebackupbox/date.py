# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Data di scatto di foto e video, letta dal file stesso (senza librerie esterne)."""
import re
import struct
from datetime import datetime, timedelta, timezone

VIDEO = {".mov", ".mp4", ".m4v", ".3gp", ".avi"}
FOTO = {".heic", ".heif", ".jpg", ".jpeg", ".png", ".gif", ".dng", ".tif", ".tiff", ".webp", ".bmp", ".avif"}
_EXIF = re.compile(rb"(?:Exif\0\0|eXIf)(?=II\*\0|MM\0\*)")
_ISO = re.compile(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?=[+-]\d\d:?\d\d|Z)")


def _valida(d):
    return d if d and 1990 <= d.year <= datetime.now().year + 1 else None


def _da_tiff(dati, base):
    """DateTimeOriginal (0x9003) da un blocco TIFF/EXIF che comincia in `base`."""
    o = "<" if dati[base:base + 2] == b"II" else ">"

    def voci(inizio):
        n, = struct.unpack_from(o + "H", dati, base + inizio)
        for i in range(n):
            tag, _tipo, quanti, valore = struct.unpack_from(o + "HHII", dati, base + inizio + 2 + i * 12)
            yield tag, quanti, valore

    try:
        prima, = struct.unpack_from(o + "I", dati, base + 4)
        exif = next((v for t, _, v in voci(prima) if t == 0x8769), None)
        if exif is None:
            return None
        trovate = {t: v for t, q, v in voci(exif) if t in (0x9003, 0x9004) and q >= 19}
        dove = trovate.get(0x9003, trovate.get(0x9004))
        if dove is None:
            return None
        testo = dati[base + dove:base + dove + 19].decode("ascii")
        return _valida(datetime.strptime(testo, "%Y:%m:%d %H:%M:%S"))
    except (struct.error, ValueError):
        return None


def data_foto(percorso):
    dati = percorso.read_bytes()
    if dati[:4] in (b"II*\0", b"MM\0*"):
        return _da_tiff(dati, 0)
    for m in _EXIF.finditer(dati):
        d = _da_tiff(dati, m.end())
        if d:
            return d
    return None


def data_video(percorso):
    """Ora locale scritta dalla fotocamera; se manca, la data UTC del contenitore."""
    with open(percorso, "rb") as f:
        testa = f.read(2 << 20)
        dimensione = f.seek(0, 2)
        f.seek(max(len(testa), dimensione - (16 << 20)))
        coda = f.read()
    for pezzo in (coda, testa):
        if b"com.apple.quicktime.creationdate" in pezzo:
            m = _ISO.search(pezzo, pezzo.index(b"com.apple.quicktime.creationdate"))
            if m:
                try:
                    d = _valida(datetime.fromisoformat(m.group().decode()))
                except ValueError:
                    d = None
                if d:
                    return d
    for pezzo in (testa, coda):
        i = pezzo.find(b"mvhd")
        if i < 0:
            continue
        try:
            secondi, = struct.unpack_from(">Q" if pezzo[i + 4] == 1 else ">I", pezzo, i + 8)
            d = datetime(1904, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=secondi)
            d = _valida(d)
            if d:
                return d.astimezone().replace(tzinfo=None)
        except (struct.error, IndexError, OverflowError):
            continue
    return None


def data_scatto(percorso, estensione, riserva):
    """Data di scatto, oppure `riserva` (quella del file sull'iPhone) se il file non la contiene."""
    leggi = data_video if estensione.lower() in VIDEO else data_foto
    return leggi(percorso) or riserva
