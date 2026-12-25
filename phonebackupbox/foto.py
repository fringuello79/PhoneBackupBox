# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Copia di foto e video dal rullino al disco, in ordine. Sull'iPhone legge soltanto: non cancella e non modifica."""
import filecmp
import json
import os
import posixpath
import re
import shutil
import time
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


RISERVATI = {"CON", "PRN", "AUX", "NUL", *(f"{p}{n}" for p in ("COM", "LPT") for n in range(1, 10))}


class SpazioInsufficiente(Exception):
    pass


class Incompleto(Exception):
    """Il telefono ha dato meno dati del previsto per un file."""


@dataclass
class Esito:
    copiati: int = 0
    gia_presenti: int = 0
    byte: int = 0
    errori: list = field(default_factory=list)
    cartella: Path = None


def nome_sicuro(nome):
    """Il nome arriva dal telefono: niente caratteri che per Windows sono cartelle o comandi."""
    nome = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nome).rstrip(". ") or "_"
    return "_" + nome if nome.split(".")[0].upper() in RISERVATI else nome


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


def nome_libero(percorso, nuovo=None):
    """Primo nome non usato. Se c'è già lo stesso identico file (copia rimasta fuori dall'elenco), usa quello."""
    prova, n = percorso, 2
    while prova.exists():
        if nuovo and prova.is_file() and filecmp.cmp(prova, nuovo, shallow=False):
            return prova
        prova = percorso.with_name(f"{percorso.stem} ({n}){percorso.suffix}")
        n += 1
    return prova


def _leggi_indice(file):
    """Elenco dei file già copiati: {telefono: {percorso: [byte, data, dove]}}. Scarta le voci malformate."""
    try:
        dati = json.loads(file.read_text("utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(dati, dict):
        return {}
    return {udid: {p: v for p, v in noti.items() if isinstance(v, list) and len(v) == 3 and isinstance(v[2], str)}
            for udid, noti in dati.items() if isinstance(noti, dict)}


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

    async def aggiungi(file, nome, album):
        try:
            trovati.append((file, await afc.stat(file), nome, album))
        except AfcException:
            pass  # sparito nel frattempo

    for cartella in await _voci(afc, "/DCIM"):
        percorso = posixpath.join("/DCIM", cartella)
        for nome in await _voci(afc, percorso):
            if posixpath.splitext(nome)[1].lower() in FOTO | VIDEO:
                await aggiungi(posixpath.join(percorso, nome), nome, cartella)
        if modificate:
            # le modifiche fatte nell'app Foto stanno a parte: .../IMG_0001/Adjustments/FullSizeRender.heic
            base = posixpath.join("/PhotoData/Mutations/DCIM", cartella)
            for foto in await _voci(afc, base):
                dentro = posixpath.join(base, foto, "Adjustments")
                for nome in await _voci(afc, dentro):
                    radice, est = posixpath.splitext(nome)
                    if radice == "FullSizeRender" and est.lower() in FOTO | VIDEO:
                        await aggiungi(posixpath.join(dentro, nome), f"{foto}_edit{est}", cartella)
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
        raise Incompleto("copia incompleta")


async def copia(afc, udid, base, criterio, data_nel_nome, modificate, avanzamento, esito=None):
    """Copia i file nuovi. `avanzamento(byte_fatti, byte_totali, n, totale)`.
    `esito`: quello di un tentativo interrotto, per continuare il conto dopo una ripresa."""
    radice = Path(base) / CARTELLA
    radice.mkdir(parents=True, exist_ok=True)
    file_indice = radice / INDICE
    indice = _leggi_indice(file_indice)
    noti = indice.setdefault(udid, {})
    esito = esito or Esito()
    esito.cartella, esito.errori, prima = radice, [], esito.copiati

    da_fare, gia = [], 0
    for origine, st, nome, album in await elenca(afc, modificate):
        impronta = [st["st_size"], int(st["st_mtime"].timestamp())]
        noto = noti.get(origine)
        if noto and noto[:2] == impronta:
            copia_fatta = radice / noto[2]
            if copia_fatta.is_file() and copia_fatta.stat().st_size == impronta[0]:
                gia += 1
                continue
        da_fare.append((origine, st, impronta, nome, album))

    esito.gia_presenti = max(0, gia - prima)  # quelli copiati prima di un'interruzione non erano "già presenti"
    totale = sum(voce[2][0] for voce in da_fare)
    if shutil.disk_usage(radice).free < totale + (50 << 20):
        raise SpazioInsufficiente(totale)

    fatti, salvato = 0, time.monotonic()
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
            except (AfcException, Incompleto) as e:  # un file illeggibile non ferma gli altri
                esito.errori.append(f"{origine}: {e}")
                fatti = inizio + impronta[0]
                continue
            nome = nome_sicuro(nome)
            estensione = posixpath.splitext(nome)[1].lower()
            del_file = [x for x in (st["st_mtime"], st["st_birthtime"]) if x.year >= 1990]
            d = data_scatto(parziale, estensione, min(del_file, default=st["st_mtime"]))
            if data_nel_nome:
                nome = f"{d:%Y-%m-%d_%H.%M.%S}_{nome}"
            cartella = radice / sottocartella(criterio, d, estensione, album)
            cartella.mkdir(parents=True, exist_ok=True)
            finale = nome_libero(cartella / nome, parziale)
            os.replace(parziale, finale)
            try:
                os.utime(finale, (d.timestamp(), d.timestamp()))
            except (OSError, ValueError, OverflowError):
                pass  # la data sul file è una comodità: la copia è buona lo stesso
            noti[origine] = [*impronta, finale.relative_to(radice).as_posix()]
            esito.copiati += 1
            esito.byte += impronta[0]
            if time.monotonic() - salvato > 20:
                _scrivi_indice(file_indice, indice)
                salvato = time.monotonic()
    finally:
        try:  # se il disco è sparito non deve nascondere l'errore vero
            parziale.unlink(missing_ok=True)
            _scrivi_indice(file_indice, indice)
        except OSError:
            pass
    return esito
