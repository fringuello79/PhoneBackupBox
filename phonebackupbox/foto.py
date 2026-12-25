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

_EXIF_DATA = re.compile(rb"\d{4}:\d\d:\d\d \d\d:\d\d:\d\d")  # una data scritta dentro il file

CRITERI = {
    "mese": "Anno e mese  (2026 / 2026-12)",
    "giorno": "Anno, mese e giorno  (2026 / 2026-12 / 2026-12-25)",
    "anno": "Solo anno  (2026)",
    "tipo": "Foto, video e PNG separati, poi anno",
    "telefono": "Come sull'iPhone  (100APPLE, 101APPLE...)",
}
CARTELLA = "PhoneBackupBox Media"  # nomi uguali in ogni lingua, così la copia riprende sempre
INDICE = ".phonebackupbox.json"
RULLINO, ICLOUD = "/DCIM", "/PhotoData/CPLAssets"  # scattate qui; originali scaricati da iCloud
RIDOTTE = "/PhotoData/Metadata"  # versioni ridotte che il telefono tiene per guardare le foto rimaste su iCloud
CARTELLA_RIDOTTE = "Versioni ridotte (iCloud)"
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
    ridotte: int = 0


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


async def libreria(afc):
    """(quante foto e video ha circa la libreria, True se Foto di iCloud risulta attivo). Il telefono tiene una
    miniatura per ogni elemento della libreria, anche di quelli il cui originale è rimasto solo su iCloud."""
    quante = 0
    for base in ("/PhotoData/Thumbnails/V2/DCIM", "/PhotoData/Thumbnails/V2/PhotoData/CPLAssets"):
        for gruppo in await _voci(afc, base):
            quante += len(await _voci(afc, posixpath.join(base, gruppo)))
    return quante, "cpl_enabled_marker" in await _voci(afc, "/PhotoData")


def solo_su_icloud(quante_libreria, file_presenti, attivo):
    """Quante foto e video stanno circa solo su iCloud, o 0 se non risulta. I file presenti sono più degli elementi
    (una Live Photo sono due file), quindi il conto è prudente."""
    mancano = quante_libreria - file_presenti
    return mancano if attivo and mancano > max(20, quante_libreria // 50) else 0


async def elenca(afc, modificate=False, conta=None):
    """(percorso sul telefono, dati, nome da dare, album) di ogni foto e video presente nel telefono: il rullino e
    gli originali che il telefono ha scaricato da iCloud. `conta(n)` viene chiamata ogni tanto, per mostrare che lavora."""
    trovati = []

    async def aggiungi(file, nome, album):
        try:
            trovati.append((file, await afc.stat(file), nome, album))
        except AfcException:
            return  # sparito nel frattempo
        if conta and len(trovati) % 200 == 0:
            conta(len(trovati))

    for radice, album_fisso in ((RULLINO, None), (ICLOUD, "iCloud")):
        for cartella in await _voci(afc, radice):
            percorso = posixpath.join(radice, cartella)
            for nome in await _voci(afc, percorso):
                if posixpath.splitext(nome)[1].lower() in FOTO | VIDEO:
                    await aggiungi(posixpath.join(percorso, nome), nome, album_fisso or cartella)
            if modificate:
                # le modifiche fatte nell'app Foto stanno a parte: .../IMG_0001/Adjustments/FullSizeRender.heic
                base = posixpath.join("/PhotoData/Mutations", percorso.lstrip("/"))
                for foto in await _voci(afc, base):
                    dentro = posixpath.join(base, foto, "Adjustments")
                    for nome in await _voci(afc, dentro):
                        radice_nome, est = posixpath.splitext(nome)
                        if radice_nome == "FullSizeRender" and est.lower() in FOTO | VIDEO:
                            await aggiungi(posixpath.join(dentro, nome), f"{foto}_edit{est}", album_fisso or cartella)
    return trovati


async def elenca_ridotte(afc, presenti, conta=None):
    """Versioni ridotte delle foto e dei video il cui originale non è nel telefono, nello stesso formato di `elenca`.
    Di ogni elemento il telefono può tenerne più d'una: prende la foto più pesante e il video più pesante."""
    originali = {(posixpath.dirname(file).lstrip("/"), posixpath.basename(file).split(".")[0])
                 for file, *_ in presenti if "/Mutations/" not in file}
    trovati, visti = [], 0
    for radice, album_fisso in ((RULLINO, None), (ICLOUD, "iCloud")):
        for cartella in await _voci(afc, RIDOTTE + radice):
            percorso, migliori = posixpath.join(RIDOTTE + radice, cartella), {}
            for nome in await _voci(afc, percorso):
                codice, est = nome.split(".")[0], posixpath.splitext(nome)[1].lower()
                if est not in FOTO | VIDEO or (posixpath.join(radice, cartella).lstrip("/"), codice) in originali:
                    continue
                file = posixpath.join(percorso, nome)
                try:
                    st = await afc.stat(file)
                except AfcException:
                    continue
                chiave = (codice, est in VIDEO)
                if chiave not in migliori or st["st_size"] > migliori[chiave][1]["st_size"]:
                    migliori[chiave] = (file, st, codice + posixpath.splitext(nome)[1], album_fisso or cartella)
                visti += 1
                if conta and visti % 200 == 0:
                    conta(len(presenti) + visti)
            trovati += migliori.values()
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


async def copia(afc, udid, base, criterio, data_nel_nome, modificate, avanzamento, esito=None, conta=None,
                nota=None, ridotte=False):
    """Copia i file nuovi. `avanzamento(byte_fatti, byte_totali, n, totale)`.
    `esito`: quello di un tentativo interrotto, per continuare il conto dopo una ripresa.
    `nota(file, byte)`: chiamata finita l'analisi, con quanto c'è in tutto nel telefono.
    `ridotte`: copia anche, in una cartella a parte, le versioni ridotte delle foto rimaste solo su iCloud."""
    radice = Path(base) / CARTELLA
    radice.mkdir(parents=True, exist_ok=True)
    file_indice = radice / INDICE
    indice = _leggi_indice(file_indice)
    noti = indice.setdefault(udid, {})
    esito = esito or Esito()
    esito.cartella, esito.errori, prima = radice, [], esito.copiati

    da_fare, gia = [], 0
    presenti = await elenca(afc, modificate, conta)
    if nota:
        nota(len(presenti), sum(st["st_size"] for _, st, _, _ in presenti))
    if ridotte:
        presenti = presenti + await elenca_ridotte(afc, presenti, conta)
    for origine, st, nome, album in presenti:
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
            if "/CPLAssets/" in origine:  # su iCloud i nomi sono codici: al loro posto la data, più l'inizio del codice
                codice, fine = posixpath.splitext(nome)
                nome = f"{d:%Y-%m-%d_%H.%M.%S}_{codice[:8]}{codice[36:]}{fine}"
            elif data_nel_nome:
                nome = f"{d:%Y-%m-%d_%H.%M.%S}_{nome}"
            ridotta = origine.startswith(RIDOTTE + "/")
            cartella = (radice / CARTELLA_RIDOTTE if ridotta else radice) / sottocartella(criterio, d, estensione, album)
            cartella.mkdir(parents=True, exist_ok=True)
            finale = nome_libero(cartella / nome, parziale)
            os.replace(parziale, finale)
            try:
                os.utime(finale, (d.timestamp(), d.timestamp()))
            except (OSError, ValueError, OverflowError):
                pass  # la data sul file è una comodità: la copia è buona lo stesso
            noti[origine] = [*impronta, finale.relative_to(radice).as_posix()]
            esito.copiati += 1
            esito.ridotte += ridotta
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
