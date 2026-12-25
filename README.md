<p align="center"><img src="phonebackupbox/icona.png" width="110" alt=""></p>
<h1 align="center">PhoneBackupBox</h1>
<p align="center">Il backup dell'iPhone sul disco che scegli tu. Gratuito e libero, per Windows.<br>
<i>Back up your iPhone to the drive you choose. Free and open source, for Windows.</i></p>
<p align="center"><a href="https://fringuello79.github.io/PhoneBackupBox/it/"><b>🌐 Sito</b></a> / <a href="https://fringuello79.github.io/PhoneBackupBox/"><b>Website</b></a> · <a href="https://github.com/fringuello79/PhoneBackupBox/releases/latest"><b>⬇ Scarica / Download</b></a> · <a href="https://paypal.me/alessandrofelli">☕ Offrimi un caffè / Buy me a coffee</a></p>
<p align="center"><b>Italiano</b> · <a href="#english">English</a></p>
<p align="center"><img src="docs/finestra.png" width="560" alt="La finestra di PhoneBackupBox"></p>

## Cosa fa

- **Backup completo** nella cartella che vuoi, anche su disco esterno, nel formato usato da iTunes e Dispositivi Apple. Dopo il primo copia solo le novità.
- **Password facoltativa** per criptare il backup completo; si può cambiare o togliere.
- **Solo foto e video**, in cartelle ordinate per data di scatto (mese, giorno o anno), per tipo o come sul telefono. Copia anche le versioni modificate nell'app Foto. Se si interrompe, riprende; se lo rilanci, copia solo i file nuovi.
- **Ripristino guidato:** prepara il backup per Dispositivi Apple o iTunes, senza sostituire quelli già presenti.
- **Aggiornamenti con un clic** quando esce una versione nuova.
- In italiano e in inglese. Niente account, niente pubblicità: i tuoi dati restano sul tuo computer.

## Installazione

1. Scarica `PhoneBackupBox-Setup.exe` e aprilo. Non servono Python né permessi di amministratore.
2. Installa [Dispositivi Apple](https://apps.microsoft.com/detail/9NP83LWLPZ9K) dal Microsoft Store, se non hai già iTunes: contiene il driver.
3. Collega l'iPhone con il cavo, sbloccalo e tocca «Autorizza».

L'installatore non ha una firma digitale, quindi Windows può mostrare «PC protetto da Windows»: premi *Ulteriori informazioni*, poi *Esegui comunque*. Puoi confrontare il file con l'impronta in `SHA256SUMS.txt`.

## Da sapere

- **Foto di iCloud:** si copia solo ciò che è sul telefono. Con «Ottimizza spazio iPhone» gli originali possono essere solo su iCloud: il programma lo spiega e indica come recuperarli con gli strumenti di Apple.
- **Sole foto e video:** questa copia non è criptata. Per proteggerla usa un disco criptato, per esempio con BitLocker.
- **Password:** la codifica resta impostata sull'iPhone. Se perdi la password, il backup non si può ripristinare.
- **Ripristino:** premi «Come si ripristina...». L'ultimo passaggio si fa con Dispositivi Apple o iTunes e sostituisce ciò che è sul telefono.
- **Standby:** durante la copia il computer non si sospende da solo. Se lo sospendi o chiudi il coperchio, al risveglio la copia riparte: foto e video da dove erano, il backup completo dall'inizio. L'iPhone può richiedere il codice.
- **Disco:** NTFS o exFAT. FAT32 non accetta file oltre 4 GB.
- Prima di cancellare qualcosa dal telefono, controlla sempre che la copia si apra.

---

## English

**What it does**

- **Full backup** to any folder, including external drives, in the format used by iTunes and Apple Devices. After the first one, only changes are copied.
- **Optional password** to encrypt the full backup; you can change or remove it.
- **Photos and videos only**, into folders sorted by date taken (month, day or year), by type, or as on the phone. It also copies versions edited in the Photos app, resumes if interrupted and copies only new files next time.
- **Guided restore:** prepares the backup for Apple Devices or iTunes without replacing existing ones.
- **One-click updates** when a new version is out.
- Italian and English. No account, no ads: your data stays on your computer.

**Install**

1. Download `PhoneBackupBox-Setup.exe` and open it. No Python or administrator rights needed.
2. Install [Apple Devices](https://apps.microsoft.com/detail/9NP83LWLPZ9K) from the Microsoft Store unless you already have iTunes: it contains the driver.
3. Connect the iPhone by cable, unlock it and tap “Trust”.

The installer is not digitally signed, so Windows may show “Windows protected your PC”: choose *More info*, then *Run anyway*. You can check the file against `SHA256SUMS.txt`.

**Good to know**

- **iCloud Photos:** only what is on the phone is copied. With “Optimize iPhone Storage” the originals may be only in iCloud: the program explains this and shows how to get them with Apple's own tools.
- **Photos and videos only:** this copy is not encrypted. To protect it, use an encrypted drive, for example with BitLocker.
- **Password:** encryption stays set on the iPhone. If you lose the password, the backup cannot be restored.
- **Restoring:** press “How to restore...”. The last step is done with Apple Devices or iTunes and replaces what is on the phone.
- **Sleep:** the computer does not go to sleep by itself during a copy. If you suspend it or close the lid, the copy restarts on wake: photos and videos from where they were, the full backup from the beginning. The iPhone may ask for the passcode.
- **Drive:** NTFS or exFAT. FAT32 cannot hold files over 4 GB.
- Always check that the copy opens before deleting anything from the phone.

---

## Dai sorgenti / From source

```
pip install -r requirements.txt
python -m phonebackupbox
```

[Privacy](docs/PRIVACY.md) · [Novità / Changelog](CHANGELOG.md)

## Licenza / License

© 2026 fringuello79. [GPL-3.0-or-later](LICENSE), senza alcuna garanzia / with no warranty. Usa / Uses [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) (GPL-3.0), [Qt/PySide6](https://doc.qt.io/qtforpython-6/) (LGPL-3.0). Tutte le licenze sono nella cartella `licenze` del programma installato / all licences are in the installed program's `licenze` folder.

Progetto indipendente, non affiliato ad Apple Inc. né approvato da essa. iPhone, iPad, iCloud e iTunes sono marchi di Apple Inc. / Independent project, not affiliated with or endorsed by Apple Inc. iPhone, iPad, iCloud and iTunes are trademarks of Apple Inc.
