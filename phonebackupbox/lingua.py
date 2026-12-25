# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
"""Testi in italiano (nel codice) e in inglese (qui). Una prova automatica controlla che non ne manchi nessuno."""
attuale = "it"

EN = {
    "Anno e mese  (2026 / 2026-12)":
        "Year and month  (2026 / 2026-12)",
    "Anno, mese e giorno  (2026 / 2026-12 / 2026-12-25)":
        "Year, month and day  (2026 / 2026-12 / 2026-12-25)",
    "Solo anno  (2026)":
        "Year only  (2026)",
    "Foto, video e PNG separati, poi anno":
        "Photos, videos and PNGs apart, then year",
    "Come sull'iPhone  (100APPLE, 101APPLE...)":
        "As on the iPhone  (100APPLE, 101APPLE...)",
    "Ci sono più dispositivi Apple collegati: lasciane uno solo.":
        "More than one Apple device is connected: leave just one.",
    "Attivo la codifica: se l'iPhone lo chiede, inserisci il codice...":
        "Turning on encryption: enter your passcode on the iPhone if asked...",
    "La codifica non risulta attiva. Backup non avviato.":
        "Encryption is not on. The backup was not started.",
    "Backup in corso: se l'iPhone lo chiede, inserisci il codice...":
        "Backing up: enter your passcode on the iPhone if asked...",
    "Controllo il backup...":
        "Checking the backup...",
    "Backup incompleto: manca {}. Riprova.":
        "Incomplete backup: {} is missing. Try again.",
    "L'iPhone non ha segnato il backup come concluso. Riprova.":
        "The iPhone did not mark the backup as finished. Try again.",
    "Leggo l'elenco di foto e video...":
        "Reading the list of photos and videos...",
    "Spazio insufficiente sul disco: servono circa {:.1f} GB.":
        "Not enough space on the drive: about {:.1f} GB needed.",
    "Il disco è pieno.":
        "The drive is full.",
    "Manca il driver Apple oppure è fermo. Installa «Dispositivi Apple» dal Microsoft Store, aprilo una volta con l'iPhone collegato e riprova.":
        "The Apple driver is missing or not running. Install “Apple Devices” from the Microsoft Store, open it once with the iPhone connected and try again.",
    "Nessun iPhone trovato. Sbloccalo e prova un altro cavo (che trasmetta dati) o un'altra porta USB.":
        "No iPhone found. Unlock it and try another cable (one that carries data) or another USB port.",
    "L'iPhone è bloccato: sbloccalo e riprova.":
        "The iPhone is locked: unlock it and try again.",
    "Autorizzazione negata. Scollega, ricollega e tocca «Autorizza» sull'iPhone.":
        "Permission denied. Unplug, plug in again and tap “Trust” on the iPhone.",
    "Tocca «Autorizza» sull'iPhone, inserisci il codice e riprova.":
        "Tap “Trust” on the iPhone, enter the passcode and try again.",
    "Spazio insufficiente per completare il backup.":
        "Not enough space to complete the backup.",
    "Connessione interrotta. Controlla cavo e disco, poi riprova.":
        "Connection lost. Check the cable and the drive, then try again.",
    "Password del backup":
        "Backup password",
    "Password":
        "Password",
    "Ripetila":
        "Repeat it",
    "Annulla":
        "Cancel",
    "Scrivi una password.":
        "Enter a password.",
    "Le due password non coincidono.":
        "The two passwords do not match.",
    "Il tuo iPhone al sicuro, sul disco che scegli tu":
        "Your iPhone, safe on the drive you choose",
    "Collega l'iPhone":
        "Connect the iPhone",
    "Scarica driver Apple":
        "Get Apple driver",
    "Cerca":
        "Find",
    "Cosa salvare":
        "What to save",
    "Backup completo\nDati, messaggi, app e foto":
        "Full backup\nData, messages, apps and photos",
    "Solo foto e video\nCopiati in cartelle ordinate":
        "Photos and videos only\nCopied into sorted folders",
    "Con Foto di iCloud attivo, le foto già su iCloud non entrano nel backup: salvale con «Solo foto e video».":
        "With iCloud Photos on, photos already in iCloud are not in the backup: save them with “Photos and videos only”.",
    "Ordina per":
        "Sort by",
    "Metti data e ora di scatto davanti al nome del file":
        "Put the date and time taken before the file name",
    "Dove salvare":
        "Where to save",
    "Scegli una cartella sul disco esterno":
        "Choose a folder on the external drive",
    "Scegli...":
        "Choose...",
    "Apri":
        "Open",
    "Pronto.":
        "Ready.",
    "Avvia":
        "Start",
    "Interrompi":
        "Stop",
    "Informazioni":
        "About",
    "versione {}":
        "version {}",
    "Scegli la cartella":
        "Choose the folder",
    "Informazioni su PhoneBackupBox":
        "About PhoneBackupBox",
    "Software libero con licenza GPL-3.0 o successiva, senza alcuna garanzia.":
        "Free software under the GPL-3.0 or later, with no warranty.",
    "Codice sorgente e licenze":
        "Source code and licences",
    "Usa le librerie libere pymobiledevice3 (GPL-3.0) e Qt/PySide6 (LGPL-3.0).":
        "Uses the free libraries pymobiledevice3 (GPL-3.0) and Qt/PySide6 (LGPL-3.0).",
    "Progetto indipendente, non affiliato ad Apple Inc. né approvato da essa. iPhone, iPad, iCloud e iTunes sono marchi di Apple Inc.":
        "Independent project, not affiliated with or endorsed by Apple Inc. iPhone, iPad, iCloud and iTunes are trademarks of Apple Inc.",
    "Interrotto: la copia non è completa. Premi Avvia per riprendere.":
        "Stopped: the copy is not complete. Press Start to resume.",
    "iPhone non collegato":
        "iPhone not connected",
    "Non completato.":
        "Not completed.",
    "Cerco l'iPhone...":
        "Looking for the iPhone...",
    "Se il telefono lo chiede, tocca «Autorizza» e inserisci il codice.":
        "If the phone asks, tap “Trust” and enter the passcode.",
    "iPhone collegato.":
        "iPhone connected.",
    "File {} di {} · {:.1f} di {:.1f} GB":
        "File {} of {} · {:.1f} of {:.1f} GB",
    "circa {:.0f} min":
        "about {:.0f} min",
    "quasi finito":
        "almost done",
    "Interrompo la copia in corso?":
        "Stop the copy in progress?",
    "Interrompo...":
        "Stopping...",
    "Scegli una cartella su un disco collegato.":
        "Choose a folder on a connected drive.",
    "Il disco è in FAT32 e non accetta file oltre 4 GB, come i video lunghi. Usa un disco NTFS o exFAT.":
        "The drive is FAT32 and cannot hold files over 4 GB, such as long videos. Use an NTFS or exFAT drive.",
    "Liberi sul disco: {:.0f} GB. Occupati sull'iPhone: {:.0f} GB.\n\nIl backup potrebbe non starci, a meno che non sia l'aggiornamento di uno già fatto. Continuo?":
        "Free on the drive: {:.0f} GB. Used on the iPhone: {:.0f} GB.\n\nThe backup may not fit, unless it updates an existing one. Continue?",
    "Backup completato: {:.1f} GB in {}":
        "Backup completed: {:.1f} GB in {}",
    "Copiati {} file nuovi ({:.1f} GB). Già presenti: {}.":
        "{} new files copied ({:.1f} GB). Already there: {}.",
    "Non letti: {}.":
        "Unreadable: {}.",
    "Sì":
        "Yes",
    "No":
        "No",
    "Password attuale sbagliata, oppure richiesta annullata sull'iPhone.":
        "Wrong current password, or the request was cancelled on the iPhone.",
    "In «Dispositivi Apple» c'è già un backup di questo iPhone e non lo sostituisco. Se non ti serve, rinomina o sposta questa cartella e riprova:\n{}":
        "“Apple Devices” already has a backup of this iPhone and it will not be replaced. If you don't need it, rename or move this folder and try again:\n{}",
    "La password resta impostata sull'iPhone e vale anche per i backup futuri, compresi quelli fatti con iTunes. Scrivila e conservala: senza, il backup non si può ripristinare.":
        "The password stays set on the iPhone and also applies to future backups, including those made with iTunes. Write it down and keep it: without it, the backup cannot be restored.",
    "Password attuale":
        "Current password",
    "Nuova password":
        "New password",
    "Togli la password: i prossimi backup non saranno criptati":
        "Remove the password: future backups will not be encrypted",
    "Mostra quello che scrivo":
        "Show what I type",
    "Continua":
        "Continue",
    "Scrivi la password attuale.":
        "Enter the current password.",
    "Usa il cavo e sblocca il telefono: lo riconosco da solo.":
        "Use the cable and unlock the phone: it is detected automatically.",
    "Proteggi il backup con una password (lo cripta)":
        "Protect the backup with a password (encrypts it)",
    "Solo un backup criptato contiene anche password salvate, dati Salute e Wi-Fi.":
        "Only an encrypted backup also contains saved passwords, Health data and Wi-Fi.",
    "Cambia o togli...":
        "Change or remove...",
    "Come si ripristina...":
        "How to restore...",
    "Copia anche le versioni modificate nell'app Foto":
        "Also copy versions edited in the Photos app",
    "Dal telefono non viene cancellato nulla. I file rimasti solo su iCloud non si possono copiare da qui.":
        "Nothing is deleted from the phone. Files kept only in iCloud cannot be copied from here.",
    "Il ripristino si fa con l'app ufficiale «Dispositivi Apple» (o iTunes):\n\n1. Premi «Prepara»: copio il backup dove l'app lo trova. L'originale resta dov'è.\n2. Sull'iPhone disattiva «Dov'è» e controlla che iOS non sia più vecchio di quello del backup.\n3. Apri Dispositivi Apple, scegli l'iPhone e premi «Ripristina backup».\n\nAttenzione: il ripristino sostituisce quello che c'è sul telefono.":
        "Restoring is done with the official “Apple Devices” app (or iTunes):\n\n1. Press “Prepare”: the backup is copied where the app can find it. The original stays where it is.\n2. On the iPhone turn off “Find My” and check that iOS is not older than the backup's.\n3. Open Apple Devices, choose the iPhone and press “Restore Backup”.\n\nWarning: restoring replaces what is on the phone.",
    "Prepara":
        "Prepare",
    "Chiudi":
        "Close",
    "Scegli il backup (la cartella dal nome lungo)":
        "Choose the backup (the folder with the long name)",
    "In questa cartella non c'è un backup completo.":
        "There is no full backup in this folder.",
    "Preparo il backup per il ripristino...":
        "Preparing the backup for restoring...",
    "Backup pronto per il ripristino.":
        "Backup ready to restore.",
    "Se l'iPhone lo chiede, inserisci il codice...":
        "Enter your passcode on the iPhone if asked...",
    "Password cambiata. Vale dal prossimo backup: quelli già fatti conservano la vecchia.":
        "Password changed. It applies from the next backup: existing ones keep the old one.",
    "Password tolta. I backup già fatti conservano la loro.":
        "Password removed. Existing backups keep theirs.",
    "Ultima copia: {}":
        "Last copy: {}",
    "Nessuna copia fatta finora con PhoneBackupBox":
        "No copies made with PhoneBackupBox yet",
    "Backup criptato con la password già impostata sull'iPhone":
        "Encrypted with the password already set on the iPhone",
    "Apro la cartella?":
        "Open the folder?",
    "Prima collega l'iPhone e sbloccalo.":
        "First connect the iPhone and unlock it.",
    "Privacy":
        "Privacy",
    "Versioni nuove":
        "New versions",
    "Collegamento interrotto. Sblocca l'iPhone e lascialo collegato: riparto da solo...":
        "Connection lost. Unlock the iPhone and leave it connected: the copy will restart by itself...",
    "Interrotto: la copia non è completa. Premi Avvia per ripeterla.":
        "Stopped: the copy is not complete. Press Start to run it again.",
    "Aggiornamento non scaricato. Controlla la connessione e riprova.":
        "Update not downloaded. Check your connection and try again.",
    "Il file scaricato non è integro: non lo installo. Riprova più tardi.":
        "The downloaded file is damaged and will not be installed. Try again later.",
    "Aggiorna alla {}":
        "Update to {}",
    "Installo la versione {}? Il programma si chiude e si riapre da solo. I tuoi backup non vengono toccati.":
        "Install version {}? The program closes and reopens by itself. Your backups are not touched.",
    "Scarico l'aggiornamento...":
        "Downloading the update...",
    "Non riesco ad aprire l'aggiornamento. Riprova più tardi.":
        "The update could not be opened. Try again later.",
    "Per il ripristino serve l'app «Dispositivi Apple» del Microsoft Store: installala, aprila una volta con l'iPhone collegato e riprova.":
        "Restoring needs the “Apple Devices” app from the Microsoft Store: install it, open it once with the iPhone connected and try again.",
    "Non riesco a leggere i file dell'iPhone. Sbloccalo, lascialo collegato e riprova.":
        "The files on the iPhone cannot be read. Unlock it, leave it connected and try again.",
    "Non posso scrivere in questa cartella. Scegline un'altra e riprova.":
        "This folder cannot be written to. Choose another one and try again.",
    "L'iPhone ha rifiutato o interrotto l'operazione. Tienilo sbloccato e riprova.\n\nDettagli: {}":
        "The iPhone refused or stopped the operation. Keep it unlocked and try again.\n\nDetails: {}",
    "L'iPhone non accetta il backup presente in questa cartella. Riprova: di solito al secondo tentativo lo ricostruisce da solo. Se succede ancora, scegli una cartella nuova e vuota.":
        "The iPhone does not accept the backup in this folder. Try again: the second attempt usually rebuilds it. If it happens again, choose a new, empty folder.",
    "Interrotto: il backup non è stato preparato.":
        "Stopped: the backup was not prepared.",
    "Fatto: il backup è in\n{}\n\nOra apri Dispositivi Apple, scegli l'iPhone e premi «Ripristina backup».":
        "Done: the backup is in\n{}\n\nNow open Apple Devices, choose the iPhone and press “Restore Backup”.",
    "Backup in corso: {:.0f}%":
        "Backing up: {:.0f}%",
    "Preparo il backup per il ripristino: {:.0f}%":
        "Preparing the backup for restoring: {:.0f}%",
    "Scarico l'aggiornamento: {:.0f}%":
        "Downloading the update: {:.0f}%",
    "Errore imprevisto. Se si ripete, segnalalo:\n\n{}":
        "Unexpected error. If it happens again, please report it:\n\n{}",
    "L'iPhone non risponde. Scollegalo, ricollegalo, sbloccalo e riprova.":
        "The iPhone is not responding. Unplug it, plug it in again, unlock it and try again.",
    "Offrimi un caffè o una recensione":
        "Buy me a coffee or leave a review",
    "Offrimi un caffè con PayPal (donazione volontaria)":
        "Buy me a coffee with PayPal (voluntary donation)",
    "Lascia una recensione sul Microsoft Store":
        "Leave a review on the Microsoft Store",
    "Lascia una stella su GitHub":
        "Leave a star on GitHub",
    "Leggo l'elenco di foto e video: {}...":
        "Reading the list of photos and videos: {}...",
    "Info memoria":
        "Storage info",
    "Quanto spazio risulta occupato sul telefono, quante foto ci sono e perché.":
        "How much space is used on the phone, how many photos are there, and why.",
    "Come recuperarle":
        "How to get them",
    "Apri privacy.apple.com":
        "Open privacy.apple.com",
    "Analizzo la memoria del telefono...":
        "Analysing the phone's storage...",
    "Interrotto.":
        "Stopped.",
    "Memoria di «{}»":
        "Storage of “{}”",
    "Capienza del telefono: {:.0f} GB":
        "Phone capacity: {:.0f} GB",
    "scattati o salvati su questo telefono":
        "taken or saved on this phone",
    "{}: {} file, {:.1f} GB":
        "{}: {} files, {:.1f} GB",
    "Come recuperare le foto di iCloud":
        "How to get the iCloud photos",
    "Copia dettagli tecnici":
        "Copy technical details",
    "Dettagli copiati: puoi incollarli dove vuoi.":
        "Details copied: you can paste them anywhere.",
    "Sul telefono non ci sono foto o video da copiare: gli originali potrebbero essere solo su iCloud. Premi «Come recuperarle» per sapere come averli.":
        "There are no photos or videos to copy on the phone: the originals may be only in iCloud. Press “How to get them” to learn how.",
    "circa {:.0f} GB occupati su {:.0f}":
        "about {:.0f} GB used of {:.0f}",
    "Occupati: circa {:.0f} GB · Liberi: circa {:.0f} GB":
        "Used: about {:.0f} GB · Free: about {:.0f} GB",
    "Cosa occupa lo spazio lo vedi sull'iPhone: Impostazioni > Generali > Spazio iPhone.":
        "To see what takes up the space, look on the iPhone: Settings > General > iPhone Storage.",
    "Foto e video nella tua libreria: circa {}":
        "Photos and videos in your library: about {}",
    "Originali presenti nel telefono: {} file, {:.1f} GB":
        "Originals on the phone: {} files, {:.1f} GB",
    "scaricati da iCloud":
        "downloaded from iCloud",
    "versioni modificate, in più":
        "edited versions, in addition",
    "Su questo iPhone è attivo «Foto di iCloud». Gli originali di circa {} foto e video non sono nel telefono: stanno su iCloud, e nel telefono c'è solo una versione ridotta per guardarli. Dal cavo si possono copiare solo gli originali presenti.":
        "“iCloud Photos” is on for this iPhone. The originals of about {} photos and videos are not on the phone: they are in iCloud, and the phone holds only a reduced version for viewing. Only the originals on the phone can be copied over the cable.",
    "Su questo iPhone è attivo «Foto di iCloud», ma gli originali risultano quasi tutti nel telefono.":
        "“iCloud Photos” is on for this iPhone, but nearly all originals appear to be on the phone.",
    "«Foto di iCloud» non risulta attivo: le foto dovrebbero essere tutte nel telefono.":
        "“iCloud Photos” does not appear to be on: all photos should be on the phone.",
    "Nel telefono ci sono solo {} file originali ({:.1f} GB), e li copio tutti. Le altre foto e video, circa {}, non sono nel telefono: stanno su iCloud e dal cavo non si possono copiare.":
        "The phone holds only {} original files ({:.1f} GB), and all of them are copied. The other photos and videos, about {}, are not on the phone: they are in iCloud and cannot be copied over the cable.",
    "Nel telefono ci sono {} foto e video ({:.1f} GB): li copio tutti.":
        "The phone holds {} photos and videos ({:.1f} GB): all of them are copied.",
    "Come salvare anche le foto che stanno solo su iCloud\n\nCon «Foto di iCloud» l'iPhone tiene nel telefono solo una parte delle foto. Le altre le lascia su iCloud e nel telefono ne mostra solo la miniatura. Dal cavo si copia quello che c'è davvero nel telefono. Per avere tutto ci sono tre strade, tutte ufficiali di Apple:\n\n1. Farle scaricare al telefono. Sull'iPhone: Impostazioni > il tuo nome > iCloud > Foto > «Scarica e conserva originali». Serve tanto spazio libero quanto pesano le foto, e può volerci molto. Quando ha finito, premi di nuovo Avvia qui.\n\n2. Scaricarle sul computer con «iCloud per Windows», gratis sul Microsoft Store. Accedi, attiva Foto, poi tasto destro sulla cartella «Foto di iCloud» > «Mantieni sempre su questo dispositivo». Alla fine copia la cartella sul disco esterno.\n\n3. Chiedere ad Apple una copia completa. Sul sito privacy.apple.com scegli «Richiedi una copia dei tuoi dati» e poi «Foto di iCloud». In qualche giorno Apple prepara i file da scaricare.\n\nSe ti basta una qualità più bassa c'è anche una quarta strada, in prova: spunta «Copia anche le versioni ridotte delle foto rimaste su iCloud» e premi Avvia. Sono già nel telefono.\n\nPhoneBackupBox non entra nel tuo account iCloud e non ti chiede mai la password Apple.":
        "How to also save the photos that are only in iCloud\n\nWith “iCloud Photos” the iPhone keeps only part of your photos on the phone. The others stay in iCloud and the phone shows just a thumbnail. Only what is really on the phone can be copied over the cable. To get everything there are three ways, all official from Apple:\n\n1. Let the phone download them. On the iPhone: Settings > your name > iCloud > Photos > “Download and Keep Originals”. You need as much free space as the photos take, and it can take a long time. When it has finished, press Start here again.\n\n2. Download them to the computer with “iCloud for Windows”, free on the Microsoft Store. Sign in, turn on Photos, then right-click the “iCloud Photos” folder > “Always keep on this device”. Finally copy the folder to the external drive.\n\n3. Ask Apple for a full copy. On privacy.apple.com choose “Request a copy of your data” and then “iCloud Photos”. Within a few days Apple prepares the files to download.\n\nIf lower quality is enough there is also a fourth way, still being tested: tick “Also copy the reduced versions of photos left in iCloud” and press Start. They are already on the phone.\n\nPhoneBackupBox never signs in to your iCloud account and never asks for your Apple password.",
    "Copia anche le versioni ridotte delle foto rimaste su iCloud (in prova)":
        "Also copy the reduced versions of photos left in iCloud (being tested)",
    "Sono le copie più piccole che il telefono tiene per mostrarti le foto: qualità più bassa degli originali. Finiscono in una cartella a parte.":
        "These are the smaller copies the phone keeps to show you the photos: lower quality than the originals. They go into a separate folder.",
    "Di questi, {} sono versioni ridotte di foto rimaste su iCloud: le trovi nella cartella «{}».":
        "Of these, {} are reduced versions of photos left in iCloud: you will find them in the “{}” folder.",
}


def t(testo, *valori):
    testo = EN.get(testo, testo) if attuale == "en" else testo
    return testo.format(*valori) if valori else testo
