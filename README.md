<p align="center"><img src="phonebackupbox/icona.png" width="110" alt=""></p>
<h1 align="center">PhoneBackupBox</h1>
<p align="center">Il backup dell'iPhone sul disco che scegli tu. Gratuito e libero, per Windows.<br>
<i>Back up your iPhone to the drive you choose. Free and open source, for Windows.</i></p>
<p align="center"><a href="https://github.com/fringuello79/PhoneBackupBox/releases/latest/download/PhoneBackupBox-Setup.exe"><b>⬇ Scarica / Download</b></a> · <a href="https://paypal.me/alessandrofelli">☕ Offrimi un caffè / Buy me a coffee</a></p>
<p align="center"><b>Italiano</b> · <a href="#english">English</a></p>
<p align="center"><img src="docs/finestra.png" width="560" alt="La finestra di PhoneBackupBox"></p>

## Cosa fa

- **Backup completo** nella cartella che vuoi, anche su disco esterno, nel formato usato da iTunes e Dispositivi Apple. Dopo il primo copia solo le novità.
- **Solo foto e video**, in cartelle ordinate per data di scatto (mese, giorno o anno), per tipo o come sul telefono. Se si interrompe, riprende; se lo rilanci, copia solo i file nuovi.
- In italiano e in inglese. Niente account, niente pubblicità: i tuoi dati restano sul tuo computer.

## Installazione

1. Scarica `PhoneBackupBox-Setup.exe` e aprilo. Non servono Python né permessi di amministratore.
2. Installa [Dispositivi Apple](https://apps.microsoft.com/detail/9NP83LWLPZ9K) dal Microsoft Store, se non hai già iTunes: contiene il driver.
3. Collega l'iPhone con il cavo, sbloccalo e tocca «Autorizza».

L'installatore non ha una firma digitale, quindi Windows può mostrare «PC protetto da Windows»: premi *Ulteriori informazioni*, poi *Esegui comunque*. Puoi confrontare il file con l'impronta in `SHA256SUMS.txt`.

## Da sapere

- **Foto di iCloud:** si copia solo ciò che è sul telefono. Con «Ottimizza spazio iPhone» gli originali possono essere solo su iCloud.
- **Foto modificate:** vengono copiati gli originali, senza le modifiche fatte nell'app Foto.
- **Password:** la codifica resta impostata sull'iPhone. Se perdi la password, il backup non si può ripristinare.
- **Ripristino:** PhoneBackupBox non ripristina. Copia la cartella dal nome lungo in `%USERPROFILE%\Apple\MobileSync\Backup` (o `%APPDATA%\Apple Computer\MobileSync\Backup`) e usa Dispositivi Apple o iTunes.
- **Disco:** NTFS o exFAT. FAT32 non accetta file oltre 4 GB.
- Prima di cancellare qualcosa dal telefono, controlla sempre che la copia si apra.

---

## English

**What it does**

- **Full backup** to any folder, including external drives, in the format used by iTunes and Apple Devices. After the first one, only changes are copied.
- **Photos and videos only**, into folders sorted by date taken (month, day or year), by type, or as on the phone. It resumes if interrupted and copies only new files next time.
- Italian and English. No account, no ads: your data stays on your computer.

**Install**

1. Download `PhoneBackupBox-Setup.exe` and open it. No Python or administrator rights needed.
2. Install [Apple Devices](https://apps.microsoft.com/detail/9NP83LWLPZ9K) from the Microsoft Store unless you already have iTunes: it contains the driver.
3. Connect the iPhone by cable, unlock it and tap “Trust”.

The installer is not digitally signed, so Windows may show “Windows protected your PC”: choose *More info*, then *Run anyway*. You can check the file against `SHA256SUMS.txt`.

**Good to know**

- **iCloud Photos:** only what is on the phone is copied. With “Optimize iPhone Storage” the originals may be only in iCloud.
- **Edited photos:** originals are copied, without edits made in the Photos app.
- **Password:** encryption stays set on the iPhone. If you lose the password, the backup cannot be restored.
- **Restoring:** PhoneBackupBox does not restore. Copy the long-named folder into `%USERPROFILE%\Apple\MobileSync\Backup` (or `%APPDATA%\Apple Computer\MobileSync\Backup`) and use Apple Devices or iTunes.
- **Drive:** NTFS or exFAT. FAT32 cannot hold files over 4 GB.
- Always check that the copy opens before deleting anything from the phone.

---

## Dai sorgenti / From source

```
pip install -r requirements.txt
python -m phonebackupbox
```

## Licenza / License

© 2026 fringuello79. [GPL-3.0-or-later](LICENSE), senza alcuna garanzia / with no warranty. Usa / Uses [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) (GPL-3.0), [Qt/PySide6](https://doc.qt.io/qtforpython-6/) (LGPL-3.0). Tutte le licenze sono nella cartella `licenze` del programma installato / all licences are in the installed program's `licenze` folder.

Progetto indipendente, non affiliato ad Apple Inc. né approvato da essa. iPhone, iPad, iCloud e iTunes sono marchi di Apple Inc. / Independent project, not affiliated with or endorsed by Apple Inc. iPhone, iPad, iCloud and iTunes are trademarks of Apple Inc.
