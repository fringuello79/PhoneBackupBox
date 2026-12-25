# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Testi in italiano (nel codice) e in inglese (qui). Una prova automatica controlla che non ne manchi nessuno."""
attuale = "it"

EN = {
    "Anno e mese  (2026 / 2026-12)": "Year and month  (2026 / 2026-12)",
    "Anno, mese e giorno  (2026 / 2026-12 / 2026-12-25)": "Year, month and day  (2026 / 2026-12 / 2026-12-25)",
    "Solo anno  (2026)": "Year only  (2026)",
    "Foto, video e PNG separati, poi anno": "Photos, videos and PNGs apart, then year",
    "Come sull'iPhone  (100APPLE, 101APPLE...)": "As on the iPhone  (100APPLE, 101APPLE...)",
    "Ci sono più dispositivi Apple collegati: lasciane uno solo.": "More than one Apple device is connected: leave just one.",
    "Attivo la codifica: se l'iPhone lo chiede, inserisci il codice...": "Turning on encryption: enter your passcode on the iPhone if asked...",
    "La codifica non risulta attiva. Backup non avviato.": "Encryption is not on. The backup was not started.",
    "Backup in corso: se l'iPhone lo chiede, inserisci il codice...": "Backing up: enter your passcode on the iPhone if asked...",
    "Controllo il backup...": "Checking the backup...",
    "Backup incompleto: manca {}. Riprova.": "Incomplete backup: {} is missing. Try again.",
    "L'iPhone non ha segnato il backup come concluso. Riprova.": "The iPhone did not mark the backup as finished. Try again.",
    "Leggo l'elenco di foto e video...": "Reading the list of photos and videos...",
    "Spazio insufficiente sul disco: servono circa {:.1f} GB.": "Not enough space on the drive: about {:.1f} GB needed.",
    "Il disco è pieno.": "The drive is full.",
    "Manca il driver Apple oppure è fermo. Installa «Dispositivi Apple» dal Microsoft Store, aprilo una volta con l'iPhone collegato e riprova.":
        "The Apple driver is missing or not running. Install “Apple Devices” from the Microsoft Store, open it once with the iPhone connected and try again.",
    "Nessun iPhone trovato. Sbloccalo e prova un altro cavo (che trasmetta dati) o un'altra porta USB.":
        "No iPhone found. Unlock it and try another cable (one that carries data) or another USB port.",
    "L'iPhone è bloccato: sbloccalo e riprova.": "The iPhone is locked: unlock it and try again.",
    "Autorizzazione negata. Scollega, ricollega e tocca «Autorizza» sull'iPhone.":
        "Permission denied. Unplug, plug in again and tap “Trust” on the iPhone.",
    "Tocca «Autorizza» sull'iPhone, inserisci il codice e riprova.": "Tap “Trust” on the iPhone, enter the passcode and try again.",
    "Spazio insufficiente per completare il backup.": "Not enough space to complete the backup.",
    "Il backup già presente in questa cartella è rovinato o incompleto. Scegli una cartella nuova e vuota: quello vecchio non viene toccato.":
        "The backup already in this folder is damaged or incomplete. Choose a new, empty folder: the old one is left untouched.",
    "Connessione interrotta. Controlla cavo e disco, poi riprova.": "Connection lost. Check the cable and the drive, then try again.",
    "Password del backup": "Backup password",
    "Scrivila e conservala: senza, il backup codificato non si può ripristinare.\nResta impostata sull'iPhone e vale anche per i backup fatti con iTunes.":
        "Write it down and keep it: without it, the encrypted backup cannot be restored.\nIt stays set on the iPhone and also applies to backups made with iTunes.",
    "Password": "Password",
    "Ripetila": "Repeat it",
    "Imposta e continua": "Set and continue",
    "Annulla": "Cancel",
    "Scrivi una password.": "Enter a password.",
    "Le due password non coincidono.": "The two passwords do not match.",
    "Il tuo iPhone al sicuro, sul disco che scegli tu": "Your iPhone, safe on the drive you choose",
    "Collega l'iPhone": "Connect the iPhone",
    "Usa il cavo, sblocca il telefono e premi Cerca.": "Use the cable, unlock the phone and press Find.",
    "Scarica driver Apple": "Get Apple driver",
    "Cerca": "Find",
    "Cosa salvare": "What to save",
    "Backup completo\nDati, messaggi, app e foto, ripristinabile": "Full backup\nData, messages, apps, photos. Restorable",
    "Solo foto e video\nCopiati in cartelle ordinate": "Photos and videos only\nCopied into sorted folders",
    "Codifica con password (include password salvate, dati Salute e Wi-Fi)": "Encrypt with a password (adds saved passwords, Health data and Wi-Fi)",
    "Con Foto di iCloud attivo, le foto già su iCloud non entrano nel backup: salvale con «Solo foto e video».":
        "With iCloud Photos on, photos already in iCloud are not in the backup: save them with “Photos and videos only”.",
    "Ordina per": "Sort by",
    "Metti data e ora di scatto davanti al nome del file": "Put the date and time taken before the file name",
    "Copia i file originali presenti sul telefono. Quelli rimasti solo su iCloud non si possono copiare da qui.":
        "Copies the original files stored on the phone. Files kept only in iCloud cannot be copied from here.",
    "Dove salvare": "Where to save",
    "Scegli una cartella sul disco esterno": "Choose a folder on the external drive",
    "Scegli...": "Choose...",
    "Apri": "Open",
    "Pronto.": "Ready.",
    "Avvia": "Start",
    "Interrompi": "Stop",
    "☕ Offrimi un caffè": "☕ Buy me a coffee",
    "Donazione volontaria con PayPal. Il programma resta gratuito e completo.": "Voluntary donation with PayPal. The program stays free and complete.",
    "Informazioni": "About",
    "versione {}": "version {}",
    "Scegli la cartella": "Choose the folder",
    "Informazioni su PhoneBackupBox": "About PhoneBackupBox",
    "Software libero con licenza GPL-3.0 o successiva, senza alcuna garanzia.": "Free software under the GPL-3.0 or later, with no warranty.",
    "Codice sorgente e licenze": "Source code and licences",
    "Usa le librerie libere pymobiledevice3 (GPL-3.0) e Qt/PySide6 (LGPL-3.0).": "Uses the free libraries pymobiledevice3 (GPL-3.0) and Qt/PySide6 (LGPL-3.0).",
    "Progetto indipendente, non affiliato ad Apple Inc. né approvato da essa. iPhone, iPad, iCloud e iTunes sono marchi di Apple Inc.":
        "Independent project, not affiliated with or endorsed by Apple Inc. iPhone, iPad, iCloud and iTunes are trademarks of Apple Inc.",
    "Interrotto: la copia non è completa. Premi Avvia per riprendere.": "Stopped: the copy is not complete. Press Start to resume.",
    "iPhone non collegato": "iPhone not connected",
    "Non completato.": "Not completed.",
    "Cerco l'iPhone...": "Looking for the iPhone...",
    "Se il telefono lo chiede, tocca «Autorizza» e inserisci il codice.": "If the phone asks, tap “Trust” and enter the passcode.",
    "{:.0f} GB occupati": "{:.0f} GB used",
    "codifica già attiva: vale la password scelta in passato": "encryption already on: the password you chose before applies",
    "iPhone collegato.": "iPhone connected.",
    "File {} di {} · {:.1f} di {:.1f} GB": "File {} of {} · {:.1f} of {:.1f} GB",
    "circa {:.0f} min": "about {:.0f} min",
    "quasi finito": "almost done",
    "Interrompo la copia in corso?": "Stop the copy in progress?",
    "Interrompo...": "Stopping...",
    "Prima collega l'iPhone e premi Cerca.": "First connect the iPhone and press Find.",
    "Scegli una cartella su un disco collegato.": "Choose a folder on a connected drive.",
    "Il disco è in FAT32 e non accetta file oltre 4 GB, come i video lunghi. Usa un disco NTFS o exFAT.":
        "The drive is FAT32 and cannot hold files over 4 GB, such as long videos. Use an NTFS or exFAT drive.",
    "Liberi sul disco: {:.0f} GB. Occupati sull'iPhone: {:.0f} GB.\n\nIl backup potrebbe non starci, a meno che non sia l'aggiornamento di uno già fatto. Continuo?":
        "Free on the drive: {:.0f} GB. Used on the iPhone: {:.0f} GB.\n\nThe backup may not fit, unless it updates an existing one. Continue?",
    "Backup completato: {:.1f} GB in {}": "Backup completed: {:.1f} GB in {}",
    "Copiati {} file nuovi ({:.1f} GB). Già presenti: {}.": "{} new files copied ({:.1f} GB). Already there: {}.",
    "Non letti: {}.": "Unreadable: {}.",
    "Sul telefono non ci sono foto o video da copiare: gli originali potrebbero essere solo su iCloud.":
        "There are no photos or videos to copy on the phone: the originals may be only in iCloud.",
    "Cartella: {}": "Folder: {}",
    "Sì": "Yes",
    "No": "No",
}


def t(testo, *valori):
    testo = EN.get(testo, testo) if attuale == "en" else testo
    return testo.format(*valori) if valori else testo
