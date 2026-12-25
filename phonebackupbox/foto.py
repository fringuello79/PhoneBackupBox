# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Copia di foto e video dal rullino al disco, in ordine. Sull'iPhone legge soltanto: non cancella e non modifica."""
import json
import os
import posixpath
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from pymobiledevice3.exceptions import AfcException

from .date import FOTO, VIDEO, data_scatto

CRITERI = {
    "mese": "Anno e mese  (2026 / 2026-12)",
    "giorno": "Anno, mese e giorno  (2026 / 2026-12 / 2026-12-25)",
    "anno": "Solo anno  (2026)",
    "tipo": "Foto, video e PNG separati, poi anno",
    "telefono": "Come sull'iPhone  (100APPLE, 101APPLE...)",
}
CARTELLA = "PhoneBackupBox Media"  # nomi uguali in ogni lingua, così la copia riprende sempre
INDICE = ".phonebackupbox.json"
BLOCCO = 4 << 20


class SpazioInsufficiente(Exception):
    pass


@dataclass
class Esito:
    copiati: int = 0
    gia_presenti: int = 0
    byte: int = 0
    errori: list = field(default_factory=list)
    cartella: Path = None


def nome_sicuro(nome):
    """Il nome arriva dal telefono: niente caratteri che per Windows sono cartelle o comandi."""
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nome).rstrip(". ") or "_"


def sottocartella(criterio, d, estensione, album):
    if criterio == "telefono":
        return Path(nome_sicuro(album))
    if criterio == "anno":
        return Path(f"{d:%Y}")
    if criterio == "giorno":
        return Path(f"{d:%Y}", f"{d:%Y-%m}", f"{d:%Y-%m-%d}")
    if criterio == "tipo":
        tipo = "Video" if estensione in VIDEO else "PNG" if estensione == ".png" else "Foto"
        return Path(tipo, f"{d:%Y}")
    return Path(f"{d:%Y}", f"{d:%Y-%m}")


def nome_libero(percorso):
    prova, n = percorso, 2
    while prova.exists():
        prova = percorso.with_name(f"{percorso.stem} ({n}){percorso.suffix}")
        n += 1
    return prova


def _leggi_indice(file):
    try:
        dati = json.loads(file.read_text("utf-8"))
        return dati if isinstance(dati, dict) else {}
    except (OSError, ValueError):
        return {}


def _scrivi_indice(file, dati):
    provvisorio = file.with_name(file.name + ".nuovo")
    provvisorio.write_text(json.dumps(dati, ensure_ascii=False), "utf-8")
    os.replace(provvisorio, file)


async def _voci(afc, cartella):
    """Contenuto di una cartella del telefono, vuoto se non c'è."""
    try:
        return sorted(n for n in await afc.listdir(cartella) if not n.startswith("."))
    except AfcException:
        return []


async def elenca(afc, modificate=False):
    """(percorso sul telefono, dati, nome da dare, album) di ogni foto e video del rullino."""
    trovati = []
    for cartella in sorted(await afc.listdir("/DCIM")):
        percorso = posixpath.join("/DCIM", cartella)
        if cartella.startswith(".") or not await afc.isdir(percorso):
            continue
        for nome in sorted(await afc.listdir(percorso)):
            if posixpath.splitext(nome)[1].lower() in FOTO | VIDEO:
                file = posixpath.join(percorso, nome)
                trovati.append((file, await afc.stat(file), nome, cartella))
        if modificate:
            # le modifiche fatte nell'app Foto stanno a parte: .../IMG_0001/Adjustments/FullSizeRender.heic
            base = posixpath.join("/PhotoData/Mutations/DCIM", cartella)
            for foto in await _voci(afc, base):
                dentro = posixpath.join(base, foto, "Adjustments")
                for nome in await _voci(afc, dentro):
                    radice, est = posixpath.splitext(nome)
                    if radice == "FullSizeRender" and est.lower() in FOTO | VIDEO:
                        file = posixpath.join(dentro, nome)
                        trovati.append((file, await afc.stat(file), f"{foto}_edit{est}", cartella))
    return trovati


async def _scarica(afc, origine, dimensione, destinazione, letto):
    maniglia = await afc.fopen(origine)
    try:
        with open(destinazione, "wb") as f:
            restano = dimensione
            while restano:
                pezzo = await afc.fread(maniglia, min(BLOCCO, restano))
                if not pezzo:
                    break
                f.write(pezzo)
                restano -= len(pezzo)
                letto(len(pezzo))
    finally:
        await afc.fclose(maniglia)
    if destinazione.stat().st_size != dimensione:
        raise OSError(f"copia incompleta di {origine}")


async def copia(afc, udid, base, criterio, data_nel_nome, modificate, avanzamento):
    """Copia i file nuovi. `avanzamento(byte_fatti, byte_totali, n, totale)`."""
    radice = Path(base) / CARTELLA
    radice.mkdir(parents=True, exist_ok=True)
    file_indice = radice / INDICE
    indice = _leggi_indice(file_indice)
    noti = indice.setdefault(udid, {})
    esito = Esito(cartella=radice)

    da_fare = []
    for origine, st, nome, album in await elenca(afc, modificate):
        impronta = [st["st_size"], int(st["st_mtime"].timestamp())]
        noto = noti.get(origine)
        if noto and noto[:2] == impronta:
            copia_fatta = radice / noto[2]
            if copia_fatta.is_file() and copia_fatta.stat().st_size == impronta[0]:
                esito.gia_presenti += 1
                continue
        da_fare.append((origine, st, impronta, nome, album))

    totale = sum(voce[2][0] for voce in da_fare)
    if shutil.disk_usage(radice).free < totale + (50 << 20):
        raise SpazioInsufficiente(totale)

    fatti = 0
    parziale = radice / ".phonebackupbox-in-corso"
    try:
        for n, (origine, st, impronta, nome, album) in enumerate(da_fare, 1):
            inizio = fatti

            def letto(quanti):
                nonlocal fatti
                fatti += quanti
                avanzamento(fatti, totale, n, len(da_fare))

            avanzamento(fatti, totale, n, len(da_fare))
            try:
                await _scarica(afc, origine, impronta[0], parziale, letto)
            except AfcException as e:  # un file illeggibile non ferma gli altri
                esito.errori.append(f"{origine}: {e}")
                fatti = inizio + impronta[0]
                continue
            nome = nome_sicuro(nome)
            estensione = posixpath.splitext(nome)[1].lower()
            d = data_scatto(parziale, estensione, min(st["st_mtime"], st["st_birthtime"]))
            if data_nel_nome:
                nome = f"{d:%Y-%m-%d_%H.%M.%S}_{nome}"
            cartella = radice / sottocartella(criterio, d, estensione, album)
            cartella.mkdir(parents=True, exist_ok=True)
            finale = nome_libero(cartella / nome)
            os.replace(parziale, finale)
            os.utime(finale, (d.timestamp(), d.timestamp()))
            noti[origine] = [*impronta, finale.relative_to(radice).as_posix()]
            esito.copiati += 1
            esito.byte += impronta[0]
            if n % 25 == 0:
                _scrivi_indice(file_indice, indice)
    finally:
        parziale.unlink(missing_ok=True)
        _scrivi_indice(file_indice, indice)
    return esito
