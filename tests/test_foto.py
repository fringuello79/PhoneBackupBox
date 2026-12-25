# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import asyncio
import io
import struct
from datetime import datetime

import pytest
from PIL import Image
from pymobiledevice3.exceptions import AfcException

from phonebackupbox import foto
from phonebackupbox.date import data_foto, data_video

RISERVA = datetime(2020, 2, 3, 4, 5, 6)


def jpeg(quando="2024:07:14 10:20:30"):
    im, b = Image.new("RGB", (8, 8)), io.BytesIO()
    e = Image.Exif()
    e.get_ifd(0x8769)[0x9003] = quando
    im.save(b, "JPEG", exif=e)
    return b.getvalue()


def heic(quando="2023:01:02 03:04:05"):
    """Contenitore finto: come negli HEIC veri, il blocco Exif è in mezzo al file."""
    d = jpeg(quando)
    return b"\0\0\0\x18ftypheic" + b"\1" * 5000 + d[d.index(b"Exif\0\0"):] + b"\2" * 900


def mov(iso=b"2022-08-09T21:30:00+0200"):
    utc = int((datetime(2021, 5, 6, 12) - datetime(1904, 1, 1)).total_seconds())
    moov = b"moov" + b"\0\0\0\x6cmvhd" + b"\0" * 4 + struct.pack(">I", utc) + b"\0" * 90
    if iso:
        moov += b"mdtacom.apple.quicktime.creationdate" + b"\0" * 20 + iso
    return b"\0\0\0\x14ftypqt  " + b"\3" * 3_000_000 + moov


class Afc:
    def __init__(self, file, rotti=()):
        self.file, self.rotti, self.aperti, self.corto = file, rotti, {}, None

    async def listdir(self, p):
        if p == "/DCIM":
            return [".MISC", "100APPLE", "101APPLE"]
        voci = {f[len(p) + 1:].split("/")[0] for f in self.file if f.startswith(p + "/")}
        if not voci:
            raise AfcException("non c'è", 8)
        return list(voci)

    async def isdir(self, p):
        return True

    async def stat(self, p):
        return {"st_size": len(self.file[p]), "st_mtime": RISERVA, "st_birthtime": RISERVA}

    async def fopen(self, p):
        if p in self.rotti:
            raise AfcException("illeggibile", 1)
        self.aperti[1] = io.BytesIO(self.file[p])
        return 1

    async def fread(self, h, n):
        return self.aperti[h].read(n if self.corto is None else self.corto)

    async def fclose(self, h):
        pass


FILE = {"/DCIM/100APPLE/IMG_0001.JPG": jpeg(), "/DCIM/100APPLE/IMG_0002.HEIC": heic(),
        "/DCIM/100APPLE/IMG_0003.MOV": mov(), "/DCIM/101APPLE/IMG_0001.JPG": jpeg("2024:07:20 01:01:01"),
        "/DCIM/101APPLE/IMG_0004.PNG": b"niente data", "/DCIM/101APPLE/IMG_0002.AAE": b"x"}


def copia(afc, dove, criterio="mese", nome=False, modificate=False):
    return asyncio.run(foto.copia(afc, "udid", dove, criterio, nome, modificate, lambda *a: None))


def nomi(e):
    return sorted(p.relative_to(e.cartella).as_posix() for p in e.cartella.rglob("*")
                  if p.is_file() and p.name != foto.INDICE)


def test_date(tmp_path):
    f = tmp_path / "f"
    f.write_bytes(jpeg())
    assert data_foto(f) == datetime(2024, 7, 14, 10, 20, 30)
    f.write_bytes(heic())
    assert data_foto(f) == datetime(2023, 1, 2, 3, 4, 5)
    f.write_bytes(mov())
    assert data_video(f) == datetime(2022, 8, 9, 21, 30)
    f.write_bytes(mov(None))
    assert data_video(f).date() == datetime(2021, 5, 6).date()
    f.write_bytes(b"Exif\0\0II*\0\xff\xff\xff\xff")
    assert data_foto(f) is None


def test_ordine_doppioni_e_ripresa(tmp_path):
    e = copia(Afc(FILE), tmp_path)
    assert e.copiati == 5 and not e.errori
    assert nomi(e) == ["2020/2020-02/IMG_0004.PNG", "2022/2022-08/IMG_0003.MOV",
                       "2023/2023-01/IMG_0002.HEIC", "2024/2024-07/IMG_0001 (2).JPG",
                       "2024/2024-07/IMG_0001.JPG"]
    assert (e.cartella / "2023/2023-01/IMG_0002.HEIC").read_bytes() == heic()
    e = copia(Afc(FILE), tmp_path)
    assert (e.copiati, e.gia_presenti) == (0, 5)
    (e.cartella / "2022/2022-08/IMG_0003.MOV").unlink()
    e = copia(Afc(FILE), tmp_path)
    assert (e.copiati, e.gia_presenti) == (1, 4)


@pytest.mark.parametrize("criterio,atteso", [
    ("anno", "2024/IMG_0001.JPG"), ("giorno", "2024/2024-07/2024-07-14/IMG_0001.JPG"),
    ("tipo", "Video/2022/IMG_0003.MOV"), ("telefono", "101APPLE/IMG_0001.JPG")])
def test_criteri(tmp_path, criterio, atteso):
    assert atteso in nomi(copia(Afc(FILE), tmp_path, criterio))


def test_data_nel_nome(tmp_path):
    assert "2024/2024-07-14_10.20.30_IMG_0001.JPG" in nomi(copia(Afc(FILE), tmp_path, "anno", True))


def test_file_illeggibile_non_ferma(tmp_path):
    e = copia(Afc(FILE, ["/DCIM/100APPLE/IMG_0002.HEIC"]), tmp_path)
    assert e.copiati == 4 and len(e.errori) == 1


def test_versioni_modificate(tmp_path):
    file = {**FILE, "/PhotoData/Mutations/DCIM/100APPLE/IMG_0001/Adjustments/FullSizeRender.jpg": jpeg(),
            "/PhotoData/Mutations/DCIM/100APPLE/IMG_0001/Adjustments/Adjustments.plist": b"x"}
    assert copia(Afc(file), tmp_path).copiati == 5
    e = copia(Afc(file), tmp_path, modificate=True)
    assert (e.copiati, e.gia_presenti) == (1, 5) and "2024/2024-07/IMG_0001_edit.jpg" in nomi(e)


def test_nomi_pericolosi():
    assert foto.nome_sicuro("..\\..\\x:y.jpg") == ".._.._x_y.jpg"
    assert foto.nome_sicuro("..") == "_"
    assert foto.nome_sicuro("con.jpg") == "_con.jpg"


def test_rullino_vuoto(tmp_path):
    e = copia(Afc({}), tmp_path)
    assert (e.copiati, e.gia_presenti, e.errori) == (0, 0, [])


def test_file_troncato_segnalato(tmp_path):
    afc = Afc({"/DCIM/100APPLE/IMG_0009.JPG": jpeg()})
    afc.corto = 0
    e = copia(afc, tmp_path)
    assert e.copiati == 0 and len(e.errori) == 1 and nomi(e) == []


def test_copia_rimasta_fuori_dall_elenco(tmp_path):
    """Programma chiuso di colpo: il file c'è ma l'elenco no. Non deve nascere un doppione."""
    e = copia(Afc(FILE), tmp_path)
    (e.cartella / foto.INDICE).unlink()
    e = copia(Afc(FILE), tmp_path)
    assert e.copiati == 5 and len(nomi(e)) == 5


def test_elenco_rovinato(tmp_path):
    e = copia(Afc(FILE), tmp_path)
    (e.cartella / foto.INDICE).write_text('{"udid": {"/DCIM/100APPLE/IMG_0001.JPG": 7}, "x": []}', "utf-8")
    assert copia(Afc(FILE), tmp_path).copiati == 5


def test_conto_dopo_una_ripresa(tmp_path):
    """Dopo un'interruzione i file già copiati in questo giro restano contati come nuovi."""
    meta = dict(list(FILE.items())[:2])
    conto = asyncio.run(foto.copia(Afc(meta), "udid", tmp_path, "mese", False, False, lambda *a: None))
    conto = asyncio.run(foto.copia(Afc(FILE), "udid", tmp_path, "mese", False, False, lambda *a: None, conto))
    assert (conto.copiati, conto.gia_presenti) == (5, 0)


def test_originali_scaricati_da_icloud(tmp_path):
    """Gli originali che il telefono ha scaricato da iCloud hanno un codice per nome: prendono la data."""
    codice = "0A1B2C3D-1111-2222-3333-444455556666"
    file = {**FILE, f"/PhotoData/CPLAssets/group12/{codice}.JPG": jpeg("2019:03:04 05:06:07"),
            f"/PhotoData/Mutations/PhotoData/CPLAssets/group12/{codice}/Adjustments/FullSizeRender.jpg": jpeg(
                "2019:03:04 05:06:07")}
    note = []
    e = asyncio.run(foto.copia(Afc(file), "udid", tmp_path, "mese", False, True, lambda *a: None,
                               nota=lambda *a: note.append(a)))
    assert e.copiati == 7 and note == [(7, sum(len(v) for k, v in file.items() if not k.endswith(".AAE")))]
    assert {"2019/2019-03/2019-03-04_05.06.07_0A1B2C3D.JPG", "2019/2019-03/2019-03-04_05.06.07_0A1B2C3D_edit.jpg"} <= set(
        nomi(e))
    assert "iCloud/2019-03-04_05.06.07_0A1B2C3D.JPG" in nomi(copia(Afc(file), tmp_path / "b", "telefono"))


def test_libreria_e_foto_solo_su_icloud():
    mini = {f"/PhotoData/Thumbnails/V2/DCIM/100APPLE/IMG_{n:04}.HEIC/5005.JPG": b"x" for n in range(40)}
    mini |= {f"/PhotoData/Thumbnails/V2/PhotoData/CPLAssets/group{g}/{n}.HEIC/5005.JPG": b"x"
             for g in range(3) for n in range(20)}
    afc = Afc({**mini, "/PhotoData/cpl_enabled_marker/x": b""})
    assert asyncio.run(foto.libreria(afc)) == (100, True)
    assert asyncio.run(foto.libreria(Afc(mini))) == (100, False) and asyncio.run(foto.libreria(Afc({}))) == (0, False)
    assert foto.solo_su_icloud(99926, 209, True) == 99717
    assert foto.solo_su_icloud(99926, 209, False) == 0 and foto.solo_su_icloud(1000, 1100, True) == 0


def test_versioni_ridotte_solo_di_cio_che_manca(tmp_path):
    """Delle foto rimaste su iCloud copia la versione ridotta più pesante, a parte; non di quelle già presenti."""
    codice = "0A1B2C3D-1111-2222-3333-444455556666"
    grande = jpeg("2018:02:03 04:05:06") + b"x" * 500
    file = {**FILE,
            "/PhotoData/Metadata/DCIM/100APPLE/IMG_0001.medium.JPG": jpeg(),       # l'originale c'è: non serve
            "/PhotoData/Metadata/DCIM/100APPLE/IMG_0777.THM": b"piccola",
            "/PhotoData/Metadata/DCIM/100APPLE/IMG_0777.thumb.JPG": jpeg("2018:02:03 04:05:06"),
            "/PhotoData/Metadata/DCIM/100APPLE/IMG_0777.medium.JPG": grande,
            "/PhotoData/Metadata/DCIM/100APPLE/IMG_0777.medium.MP4": mov(None),
            f"/PhotoData/Metadata/PhotoData/CPLAssets/group7/{codice}.JPG": jpeg("2017:01:02 03:04:05")}
    assert copia(Afc(file), tmp_path / "senza").copiati == 5
    e = asyncio.run(foto.copia(Afc(file), "udid", tmp_path, "anno", False, False, lambda *a: None, ridotte=True))
    r = foto.CARTELLA_RIDOTTE
    assert (e.copiati, e.ridotte) == (8, 3)
    assert {f"{r}/2018/IMG_0777.JPG", f"{r}/2021/IMG_0777.MP4", f"{r}/2017/2017-01-02_03.04.05_0A1B2C3D.JPG"} <= set(nomi(e))
    assert (e.cartella / r / "2018" / "IMG_0777.JPG").read_bytes() == grande
    e = asyncio.run(foto.copia(Afc(file), "udid", tmp_path, "anno", False, False, lambda *a: None, ridotte=True))
    assert (e.copiati, e.gia_presenti) == (0, 8)


def test_spazio(tmp_path, monkeypatch):
    monkeypatch.setattr(foto.shutil, "disk_usage", lambda p: type("D", (), {"free": 10}))
    with pytest.raises(foto.SpazioInsufficiente):
        copia(Afc(FILE), tmp_path)
